"""Orchestrates one analysis: extract, run the five checks, build the evidence
ledger, score it, and write the explanation in the chosen language.

Network-dependent facts (domain age, Safe Browsing, redirects) are passed in
through `website_facts`, so the core stays deterministic and testable.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone

from . import explain, lists, threat
from .extract import domain_of, extract
from .lookalike import brand_in, check_domain
from .risk import Evidence, score
from .phone import analyze_number, looks_like_person
from .rules import RULES_VERSION, detect_script, run_call_rules, run_rules
from .upi import RECEIVE_WORDS, check_upi, parse_upi_link

MODEL_HIGH_THRESHOLD = 0.8
# A confident classifier adds 10, which on its own stays below the caution band (25): it can only strengthen
# warning signs the rules found. ml/reports/benchmark.md shows why it is not raised: on public UK/US data a weight
# of 25 would catch far more spam, but the same model flags genuine-looking Indian bank and broker messages.
MODEL_HIGH_WEIGHT = 10
NEW_DOMAIN_DAYS = 90
SEBI_LIST_URL = "https://www.sebi.gov.in/sebiweb/other/OtherAction.do?doRecognised=yes"
# Link shorteners hide where a link really goes; the live check follows the redirect to find out.
SHORTENERS = frozenset({
    "bit.ly", "tinyurl.com", "cutt.ly", "is.gd", "t.ly", "rb.gy", "shorturl.at", "tiny.cc", "ow.ly", "goo.gl",
    "rebrand.ly", "s.id", "v.gd", "shorte.st", "bitly.com", "t.co", "lnkd.in", "surl.li", "u.to", "clck.ru",
})


@dataclass
class UserCheck:
    portal: str          # "sebi_check" or "ncrp"
    result: str          # "found", "not_found" or "unsure"
    checked_at: str | None = None


@dataclass
class AnalysisInput:
    text: str = ""
    upi_id: str | None = None
    url: str | None = None
    app_name: str | None = None
    app_publisher: str | None = None
    advisor_name: str | None = None
    language: str = "en"
    model_probability: float | None = None
    website_facts: dict | None = None
    user_checks: list[UserCheck] = field(default_factory=list)
    phone_number: str | None = None
    call_text: str = ""
    claimed_identity: str | None = None   # bank, regulator, police, broker, company, known, unknown
    saved_number: str | None = None       # the number the user saved for the person the caller claims to be
    cnap_name: str | None = None          # the name the user's own phone showed, if any
    source: str | None = None             # how the text arrived: "qr", "image", "share" or None (typed/pasted)


ORG_CLAIMS = {"bank", "regulator", "police", "broker", "company"}
INDIAN_ORG_CLAIMS = {"bank", "regulator", "police", "broker"}
ORIGIN_CODES = {
    "international": "ORIGIN_INTERNATIONAL", "indian_mobile": "ORIGIN_INDIAN_MOBILE", "indian_landline": "ORIGIN_LANDLINE",
    "bfsi_service": "ORIGIN_1600", "toll_free": "ORIGIN_TOLL_FREE", "indian_other": "ORIGIN_OTHER", "invalid": "ORIGIN_INVALID",
}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def analyze(inp: AnalysisInput) -> dict:
    items: list[Evidence] = []
    applicable: set[str] = set()
    completed: set[str] = set()
    text = (inp.text or "")[:5000]
    ents = extract(text)

    # 1. Message
    if text.strip():
        applicable.add("message")
        completed.add("message")
        for hit in run_rules(text):
            kind = "warning" if hit.weight else "context"
            items.append(Evidence(hit.code, "message", kind, hit.weight, span={"text": hit.text, "start": hit.start, "end": hit.end}))
        if inp.model_probability is not None and inp.model_probability >= MODEL_HIGH_THRESHOLD:
            items.append(Evidence("MODEL_HIGH", "message", "warning", MODEL_HIGH_WEIGHT, facts={"probability": round(inp.model_probability, 2)}))

    claims_sebi = bool(ents.sebi_claims or ents.sebi_reg_nos)

    # 2. Payment
    link = next((p for p in (parse_upi_link(s.text) for s in ents.upi_links) if p), None)
    upi = inp.upi_id or (ents.upi_ids[0].text if ents.upi_ids else None) or (link["payee"] if link else None)
    upi_result = None
    if link:
        applicable.add("payment")
        items.append(Evidence("UPI_LINK", "payment", "context", facts={"payee": link["payee"], "name": link["name"] or "-", "amount": ("₹" + link["amount"]) if link["amount"] else "-"}))
        said = " ".join(x for x in (link["note"], link["name"]) if x)
        if any(i.code == "RECEIVE_TRAP" for i in items) or RECEIVE_WORDS.search(said):
            items.append(Evidence("UPI_LINK_RECEIVE_TRAP", "payment", "warning", 25, facts={"payee": link["payee"]}))
        claimed = link["name"] and (brand_in(link["name"]) or any(t in link["name"].lower().split() for t in ("sebi", "rbi", "nse", "bse", "npci", "government", "police")))
        if claimed and not check_upi(link["payee"]).is_valid_handle:
            items.append(Evidence("UPI_LINK_NAME_MISMATCH", "payment", "warning", 15, facts={"name": link["name"], "payee": link["payee"]}))
    if upi:
        applicable.update({"payment", "sebi_check", "ncrp"})
        upi_result = check_upi(upi)
        if upi_result.format_valid:
            completed.add("payment")
            if upi_result.is_valid_handle:
                items.append(Evidence("VALID_HANDLE_FORMAT", "payment", "context", facts={"upi_id": upi}))
            elif claims_sebi:
                items.append(Evidence("NON_VALID_UPI_WITH_CLAIM", "payment", "warning", 25, facts={"upi_id": upi}))
    if ents.phones:
        applicable.add("ncrp")

    checks = {c.portal: c for c in inp.user_checks}
    sc = checks.get("sebi_check")
    if "sebi_check" in applicable:
        if sc and sc.result == "found":
            completed.add("sebi_check")
            items.append(Evidence("SEBI_CHECK_CONFIRMED", "payment", "positive", -20, source="SEBI Check (user-checked)", checked_at=sc.checked_at))
        elif sc and sc.result == "not_found":
            completed.add("sebi_check")
            weight = 20 if claims_sebi else 0
            items.append(Evidence("SEBI_CHECK_NOT_FOUND", "payment", "warning" if weight else "context", weight, source="SEBI Check (user-checked)", checked_at=sc.checked_at))
        else:
            items.append(Evidence("SEBI_CHECK_PENDING", "payment", "unknown"))
    nc = checks.get("ncrp")
    if "ncrp" in applicable:
        if nc and nc.result == "found":
            completed.add("ncrp")
            items.append(Evidence("NCRP_MATCH", "payment", "warning", 20, source="NCRP suspect search (user-checked)", checked_at=nc.checked_at))
        elif nc and nc.result == "not_found":
            completed.add("ncrp")
            items.append(Evidence("NCRP_NO_MATCH", "payment", "context", source="NCRP suspect search (user-checked)", checked_at=nc.checked_at))
        else:
            items.append(Evidence("NCRP_PENDING", "payment", "unknown"))

    # 3. Registry (official lists)
    url = inp.url or (ents.urls[0].text if ents.urls else None)
    names = [n for n in (inp.advisor_name, inp.app_name) if n]
    sites = [u.text for u in ents.urls] + ([inp.url] if inp.url else [])
    reg_nos = [r["reg_no"] for r in ents.sebi_reg_nos]
    if names or sites or reg_nos:
        applicable.add("registry")
        completed.add("registry")
        for src, code in (("rbi", "OFFICIAL_RBI_ALERT"), ("nse", "OFFICIAL_NSE_CAUTION")):
            for m in lists.match(names, sites, [], src):
                items.append(Evidence(code, "registry", "official_match", facts={"name": m.name, "as_of": m.as_of, "match_type": m.match_type}, source=m.source_url, checked_at=_now()))
        if names or reg_nos:
            sebi = lists.load("sebi")
            if not sebi.rows:
                items.append(Evidence("SEBI_LIST_NOT_LOADED", "registry", "unknown"))
                completed.discard("registry")
            else:
                found = lists.match(names, [], reg_nos, "sebi")
                by_reg = {m.reg_no: m for m in found if m.match_type == "registration_number"}
                for r in reg_nos:
                    # A quoted number that is not on SEBI's register is a strong sign: real advisers' numbers are listed.
                    if r not in by_reg and lists.sebi_covers(r):
                        items.append(Evidence("SEBI_REG_NO_NOT_FOUND", "registry", "warning", 25, facts={"reg_no": r, "as_of": sebi.as_of}, source=SEBI_LIST_URL))
                for m in by_reg.values():
                    # Scammers often quote a real adviser's number under another name.
                    if inp.advisor_name and not lists.same_entity(inp.advisor_name, m.name):
                        items.append(Evidence("SEBI_REG_NO_NAME_MISMATCH", "registry", "warning", 25, facts={"reg_no": m.reg_no, "registered": m.name, "claimed": inp.advisor_name, "as_of": m.as_of}, source=m.source_url))
                for m in found:
                    items.append(Evidence("SEBI_REGISTERED_MATCH", "registry", "context", facts={"name": m.name, "reg_no": m.reg_no or "-", "kind": (m.kind or "intermediaries").replace("_", " "), "as_of": m.as_of}, source=m.source_url))
                if not found:
                    for n in names:
                        items.append(Evidence("SEBI_NOT_FOUND", "registry", "context", facts={"name": n, "as_of": sebi.as_of}))

    # 4. Website
    if url:
        applicable.add("website")
        domain = domain_of(url)
        look = check_domain(domain)
        if look.is_genuine:
            items.append(Evidence("GENUINE_DOMAIN", "website", "context", facts={"target": domain}))
        elif look.lookalike_of:
            items.append(Evidence("LOOKALIKE_DOMAIN", "website", "warning", 20, facts={"target": look.lookalike_of, "reason": look.reason}))
        if domain in SHORTENERS:
            items.append(Evidence("URL_SHORTENER", "website", "context", facts={"domain": domain}))
        facts = inp.website_facts or {}
        status = facts.get("status")
        if facts:
            if not status or "ok" in status.values():
                completed.add("website")
            if facts.get("page_signs"):
                items.append(Evidence("PAGE_WARNING_SIGNS", "website", "context", facts={"count": len(facts["page_signs"]), "signs": facts["page_signs"]}))
            if facts.get("https") is False:
                items.append(Evidence("NO_HTTPS", "website", "warning", 5))
            age = facts.get("age_days")
            if age is None:
                items.append(Evidence("DOMAIN_AGE_UNKNOWN", "website", "unknown"))
            elif age < NEW_DOMAIN_DAYS and not look.is_genuine:
                items.append(Evidence("NEW_DOMAIN", "website", "warning", 10, facts={"days": age}, source="RDAP"))
            final = facts.get("final_domain")
            if final and final != domain and not final.endswith("." + domain):
                items.append(Evidence("CROSS_REDIRECT", "website", "warning", 5, facts={"to": final}))
            if facts.get("safe_browsing_threat"):
                items.append(Evidence("SAFE_BROWSING_HIT", "website", "official_match", facts={"threat": facts["safe_browsing_threat"]}, source="Google Safe Browsing"))
            for m in (facts.get("feed_matches") or [])[:3]:
                items.append(Evidence("PHISHING_FEED_MATCH", "website", "official_match", facts={"feed": m.get("feed", "?")}, source=m.get("source"), checked_at=_now()))
        else:
            if url.lower().startswith("http://"):
                items.append(Evidence("NO_HTTPS", "website", "warning", 5))
            items.append(Evidence("DOMAIN_AGE_UNKNOWN", "website", "unknown"))

    # 5. App
    app_name = inp.app_name or (ents.app_names[0].text if ents.app_names else None)
    if app_name or ents.apk_links:
        applicable.add("app")
        completed.add("app")
        if ents.apk_links:
            items.append(Evidence("APK_LINK", "app", "warning", 15, span={"text": ents.apk_links[0].text, "start": ents.apk_links[0].start, "end": ents.apk_links[0].end}))
        if app_name:
            brand = brand_in(app_name)
            if brand and inp.app_publisher:
                if brand_in(inp.app_publisher) is None:
                    items.append(Evidence("APP_IMPERSONATION", "app", "warning", 20, facts={"brand": brand, "publisher": inp.app_publisher}))
            elif brand:
                items.append(Evidence("APP_BRAND_UNVERIFIED", "app", "context", facts={"brand": brand}))

    # 6. Unknown call
    origin = None
    if inp.phone_number or (inp.call_text or "").strip():
        applicable.add("call")
        completed.add("call")
        claimed = inp.claimed_identity or "unknown"
        if inp.phone_number:
            applicable.add("ncrp")
            origin = analyze_number(inp.phone_number)
            items.append(Evidence(ORIGIN_CODES[origin["kind"]], "call", "context", facts={"country": origin.get("country"), "cc": origin.get("country_code"), "region": origin.get("region")}))
            items.append(Evidence("NAME_NOT_LOOKED_UP", "call", "context"))
            if origin["kind"] == "international" and claimed in INDIAN_ORG_CLAIMS:
                items.append(Evidence("INTL_CLAIMS_INDIAN_ORG", "call", "warning", 20, facts={"country": origin.get("country"), "claimed": claimed}))
            if claimed in ("bank", "broker"):
                if origin["kind"] == "bfsi_service":
                    items.append(Evidence("BFSI_USES_1600", "call", "context"))
                elif origin["kind"] != "invalid":
                    items.append(Evidence("BFSI_NOT_1600", "call", "warning", 15, source="TRAI Direction, 19 Nov 2025"))
            for m in lists.match([], [], [], "nse", phones=[inp.phone_number]):
                items.append(Evidence("OFFICIAL_NSE_CAUTION", "registry", "official_match", facts={"name": m.name, "as_of": m.as_of, "match_type": "phone"}, source=m.source_url, checked_at=_now()))
                applicable.add("registry")
                completed.add("registry")
        if inp.cnap_name:
            if claimed in ORG_CLAIMS and looks_like_person(inp.cnap_name):
                items.append(Evidence("CNAP_PERSON_NAME", "call", "warning", 20, facts={"name": inp.cnap_name, "claimed": claimed}))
            else:
                items.append(Evidence("CNAP_SHOWN", "call", "context", facts={"name": inp.cnap_name}))
        if claimed in ("police", "regulator"):
            items.append(Evidence("OFFICIAL_CLAIM_VERIFY", "call", "context"))
        if claimed == "known":
            # Compares two numbers the user typed; nothing is looked up.
            saved, now = lists.last10(inp.saved_number or ""), lists.last10(inp.phone_number or "")
            if saved and now and saved != now:
                items.append(Evidence("KNOWN_CONTACT_MISMATCH", "call", "warning", 30))
            elif saved and now:
                items.append(Evidence("KNOWN_CONTACT_MATCH", "call", "context"))
            else:
                items.append(Evidence("KNOWN_CALL_BACK", "call", "context"))
        for hit in run_call_rules(inp.call_text or ""):
            kind = "warning" if hit.weight else "context"
            items.append(Evidence(hit.code, "call", kind, hit.weight, facts={"from": "call"}, span={"text": hit.text, "start": hit.start, "end": hit.end, "field": "call_text"}))
        if "ncrp" in applicable and not any(i.code.startswith("NCRP") for i in items):
            nc = checks.get("ncrp")
            if nc and nc.result == "found":
                completed.add("ncrp")
                items.append(Evidence("NCRP_MATCH", "payment", "warning", 20, source="NCRP suspect search (user-checked)", checked_at=nc.checked_at))
            elif nc and nc.result == "not_found":
                completed.add("ncrp")
                items.append(Evidence("NCRP_NO_MATCH", "payment", "context", source="NCRP suspect search (user-checked)", checked_at=nc.checked_at))
            else:
                items.append(Evidence("NCRP_PENDING", "payment", "unknown"))

    result = score(items, applicable, completed)
    report = _report(inp, ents, upi_result, items, result, text)
    report["phone_origin"] = origin
    website = None
    if inp.website_facts:
        f = inp.website_facts
        website = {k: f.get(k) for k in ("age_days", "age_domain", "final_domain", "https", "redirects", "feed_matches", "safe_browsing_threat", "status")}
    report["website"] = website
    report["threat"] = threat.profile(report["evidence"], report["entities"], {
        "text": text, "url": inp.url, "upi_id": inp.upi_id, "app_name": inp.app_name, "phone_number": inp.phone_number,
        "call_text": inp.call_text, "source": inp.source}, website, link)
    return report


def _next_steps(category: str, items: list[Evidence]) -> list[str]:
    codes = {i.code for i in items}
    steps = []
    if category in ("high", "very_high"):
        steps.append("CALL_1930")
    if "SEBI_CHECK_PENDING" in codes:
        steps.append("DO_SEBI_CHECK")
    if "NCRP_PENDING" in codes:
        steps.append("DO_NCRP_CHECK")
    if "ACCOUNT_HANDLING" in codes:
        steps.append("NEVER_SHARE_LOGIN")
    if codes & {"OTP_REQUEST", "REMOTE_ACCESS"}:
        steps.append("NEVER_SHARE_OTP")
    if codes & {"BFSI_NOT_1600", "CNAP_PERSON_NAME", "INTL_CLAIMS_INDIAN_ORG", "OFFICIAL_CLAIM_VERIFY", "DIGITAL_ARREST"}:
        steps.append("HANG_UP_CALL_BACK")
    if codes & {"KNOWN_CONTACT_MISMATCH", "KNOWN_CONTACT_MATCH", "KNOWN_CALL_BACK"}:
        steps.append("CALL_KNOWN_BACK")
    if codes & {"DIGITAL_ARREST", "SECRECY"}:
        steps.append("NO_VIDEO_CALL_ARREST")
    if codes & {"RECEIVE_TRAP", "UPI_LINK_RECEIVE_TRAP"}:
        steps.append("PIN_ONLY_TO_PAY")
    if codes & {"TASK_SCAM", "ADVANCE_FEE"}:
        steps.append("NEVER_PAY_TO_EARN")
    if codes & {"SIDELOAD", "APK_LINK", "APP_IMPERSONATION"}:
        steps.append("PLAY_STORE_ONLY")
    if "STOCK_TIP" in codes:
        steps.append("VERIFY_ADVISER")
    if "ACCOUNT_BLOCK" in codes:
        steps.append("KYC_OFFICIAL_ONLY")
    if category != "low":
        steps.append("REPORT_CHAKSHU")
    return steps


def _report(inp, ents, upi_result, items, result, text) -> dict:
    langs = explain.LANGS
    ledger = []
    for it in items:
        d = it.to_dict()
        d["label"] = {lg: explain.label(it.code, lg, **it.facts) for lg in langs}
        ledger.append(d)
    steps = _next_steps(result["category"], items)
    return {
        **result,
        "detected_language": detect_script(text) if text else None,
        "rules_version": RULES_VERSION,
        "entities": ents.to_dict(),
        "upi": upi_result.to_dict() if upi_result else None,
        "evidence": ledger,
        "summary": explain.SUMMARY[result["category"]],
        "next_steps": [{"code": s, "text": explain.NEXT_STEPS[s]} for s in steps],
        "disclaimer": explain.DISCLAIMER,
        "snapshots": {s: {"as_of": lists.load(s).as_of, "partial": lists.load(s).partial, "rows": len(lists.load(s).rows)} for s in ("rbi", "nse", "sebi")},
        "website_status": (inp.website_facts or {}).get("status"),
        "analyzed_at": _now(),
    }
