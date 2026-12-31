"""Threat profile for the expert panel: which kind of scam the evidence points to, how it reached
the user (attack vector), which social-engineering tactics it uses, and the indicators that can be
copied into a complaint. Built only from evidence and entities the checks produced, so the panel
never claims more than the report does.
"""
from __future__ import annotations

import re

# Most specific first: on a tie the earlier type wins.
THREAT_ORDER = (
    "digital_arrest", "payment_trap", "kyc_phishing", "task_scam", "fake_trading_app", "stock_tip_group",
    "phishing_link", "impersonation_call", "investment_fraud",
)

THREAT_OF = {
    "GUARANTEED_RETURNS": "investment_fraud", "RETURN_PROMISE": "investment_fraud", "ACCOUNT_HANDLING": "investment_fraud",
    "NON_VALID_UPI_WITH_CLAIM": "investment_fraud", "SEBI_CHECK_NOT_FOUND": "investment_fraud", "OFFICIAL_RBI_ALERT": "investment_fraud",
    "OFFICIAL_NSE_CAUTION": "investment_fraud", "MODEL_HIGH": "investment_fraud", "NCRP_MATCH": "investment_fraud",
    "SEBI_REG_NO_NOT_FOUND": "investment_fraud", "SEBI_REG_NO_NAME_MISMATCH": "investment_fraud",
    "TASK_SCAM": "task_scam", "ADVANCE_FEE": "task_scam",
    "SIDELOAD": "fake_trading_app", "APK_LINK": "fake_trading_app", "APP_IMPERSONATION": "fake_trading_app",
    "STOCK_TIP": "stock_tip_group", "GROUP_INVITE": "stock_tip_group",
    "DIGITAL_ARREST": "digital_arrest", "SECRECY": "digital_arrest",
    "RECEIVE_TRAP": "payment_trap", "UPI_LINK_RECEIVE_TRAP": "payment_trap", "UPI_LINK_NAME_MISMATCH": "payment_trap",
    "LOOKALIKE_DOMAIN": "phishing_link", "NEW_DOMAIN": "phishing_link", "PHISHING_FEED_MATCH": "phishing_link",
    "SAFE_BROWSING_HIT": "phishing_link", "CROSS_REDIRECT": "phishing_link", "NO_HTTPS": "phishing_link",
    "OTP_REQUEST": "impersonation_call", "REMOTE_ACCESS": "impersonation_call", "ACCOUNT_BLOCK": "impersonation_call",
    "BFSI_NOT_1600": "impersonation_call", "CNAP_PERSON_NAME": "impersonation_call", "INTL_CLAIMS_INDIAN_ORG": "impersonation_call",
    "KNOWN_CONTACT_MISMATCH": "impersonation_call",
}

# The same sign names a different threat when it arrives as a message: "your account will be blocked" by SMS is
# KYC phishing, the same words on a call are an impersonation call.
THREAT_OF_MESSAGE = {"ACCOUNT_BLOCK": "kyc_phishing", "OTP_REQUEST": "kyc_phishing", "REMOTE_ACCESS": "kyc_phishing"}

TACTIC_ORDER = (
    "unrealistic_returns", "urgency", "authority", "isolation", "credential_theft", "remote_access",
    "advance_fee", "payment_reversal", "sideloading", "social_proof", "domain_deception",
)

TACTICS_OF = {
    "GUARANTEED_RETURNS": ("unrealistic_returns",), "RETURN_PROMISE": ("unrealistic_returns",), "TASK_SCAM": ("unrealistic_returns",),
    "STOCK_TIP": ("unrealistic_returns", "social_proof"), "GROUP_INVITE": ("social_proof",),
    "URGENCY": ("urgency",),
    "DIGITAL_ARREST": ("authority",), "OFFICIAL_CLAIM_VERIFY": ("authority",), "NON_VALID_UPI_WITH_CLAIM": ("authority",),
    "BFSI_NOT_1600": ("authority",), "CNAP_PERSON_NAME": ("authority",), "INTL_CLAIMS_INDIAN_ORG": ("authority",),
    "UPI_LINK_NAME_MISMATCH": ("authority",), "SEBI_REG_NO_NOT_FOUND": ("authority",), "SEBI_REG_NO_NAME_MISMATCH": ("authority",), "APP_IMPERSONATION": ("authority",), "ACCOUNT_BLOCK": ("urgency", "authority"),
    "SECRECY": ("isolation",),
    "ACCOUNT_HANDLING": ("credential_theft",), "OTP_REQUEST": ("credential_theft",),
    "REMOTE_ACCESS": ("remote_access",),
    "ADVANCE_FEE": ("advance_fee",),
    "RECEIVE_TRAP": ("payment_reversal",), "UPI_LINK_RECEIVE_TRAP": ("payment_reversal",),
    "SIDELOAD": ("sideloading",), "APK_LINK": ("sideloading",),
    "LOOKALIKE_DOMAIN": ("domain_deception",), "NEW_DOMAIN": ("domain_deception",), "CROSS_REDIRECT": ("domain_deception",),
    "URL_SHORTENER": ("domain_deception",), "PHISHING_FEED_MATCH": ("domain_deception",), "SAFE_BROWSING_HIT": ("domain_deception",),
}

SPECIFIC = frozenset({"digital_arrest", "payment_trap", "kyc_phishing", "task_scam", "fake_trading_app", "stock_tip_group"})
OFFICIAL_WEIGHT = 30  # an official or public-list match counts like a strong warning when picking the threat type
MIN_PRIMARY = 15      # below this the evidence does not point to any one kind of scam


def defang(s: str) -> str:
    """hxxps://example[.]com: the usual way to share a dangerous link so nobody opens it by accident."""
    out = s.replace("https://", "hxxps://").replace("http://", "hxxp://")
    host_end = out.find("/", out.find("://") + 3) if "://" in out else out.find("/")
    head, tail = (out, "") if host_end < 0 else (out[:host_end], out[host_end:])
    return head.replace(".", "[.]") + tail


def profile(evidence: list[dict], entities: dict, inp: dict, website: dict | None, upi_link: dict | None) -> dict:
    weights: dict[str, int] = {}
    tactics: list[str] = []
    for e in evidence:
        code, kind = e["code"], e["kind"]
        w = OFFICIAL_WEIGHT if kind == "official_match" else (e["weight"] if kind == "warning" else 0)
        t = THREAT_OF_MESSAGE.get(code) if e.get("module") == "message" and code in THREAT_OF_MESSAGE else THREAT_OF.get(code)
        if t and w > 0:
            weights[t] = weights.get(t, 0) + w
        if kind in ("warning", "official_match"):
            for tac in TACTICS_OF.get(code, ()):
                if tac not in tactics:
                    tactics.append(tac)
    ranked = sorted(weights.items(), key=lambda kv: (-kv[1], THREAT_ORDER.index(kv[0])))
    # A specific scheme (task scam, stock-tip group...) names the threat better than the generic kinds,
    # so it wins whenever it has enough evidence of its own.
    strong = [t for t, w in ranked if w >= MIN_PRIMARY]
    primary = next((t for t in strong if t in SPECIFIC), strong[0] if strong else None)

    vectors = []
    src = inp.get("source")
    if src == "qr":
        vectors.append("qr")
    elif src == "image":
        vectors.append("image")
    text = inp.get("text") or ""
    rest = text
    for s in entities.get("upi_links", []):
        rest = rest.replace(s["text"], " ")
    # A scanned QR code is not a text message, unless words came with it (a shared message plus its QR picture).
    if (src != "qr" and text.strip()) or (src == "qr" and re.search(r"[^\W\d_]", rest)):
        vectors.append("text")
    if entities.get("upi_links"):
        vectors.append("upi_link")
    if entities.get("urls") or inp.get("url"):
        vectors.append("link")
    if entities.get("apk_links") or inp.get("app_name"):
        vectors.append("app")
    if inp.get("phone_number") or (inp.get("call_text") or "").strip():
        vectors.append("call")

    urls = [u["text"] for u in entities.get("urls", [])] + ([inp["url"]] if inp.get("url") else [])
    seen, ind = set(), []

    def add(kind: str, value: str, note: str = "") -> None:
        key = (kind, value.lower())
        if value and key not in seen:
            seen.add(key)
            ind.append({"type": kind, "value": value, "defanged": defang(value) if kind in ("url", "domain") else value, "note": note})

    from .extract import domain_of  # local import keeps this module free of import cycles
    for u in urls:
        add("url", u)
    for u in urls:
        add("domain", domain_of(u))
    if website:
        if website.get("final_domain"):
            add("domain", website["final_domain"], "redirect target")
        for r in website.get("redirects") or []:
            add("url", r, "redirect")
    if upi_link:
        add("upi_id", upi_link["payee"], "from payment link")
    for s in entities.get("upi_ids", []):
        add("upi_id", s["text"])
    if inp.get("upi_id"):
        add("upi_id", inp["upi_id"])
    for s in entities.get("phones", []):
        add("phone", s["text"])
    if inp.get("phone_number"):
        add("phone", inp["phone_number"], "caller")
    for s in entities.get("apk_links", []):
        if "." in s["text"]:
            add("apk", s["text"])
    for s in entities.get("amounts", []):
        add("amount", "₹" + s["text"])
    if upi_link and upi_link.get("amount"):
        add("amount", "₹" + upi_link["amount"], "in payment link")
    for r in entities.get("sebi_reg_nos", []):
        add("sebi_reg_no", r["reg_no"], "claimed")
    for s in entities.get("app_names", []):
        add("app", s["text"])
    if inp.get("app_name"):
        add("app", inp["app_name"])
    return {
        "primary": primary,
        "types": [{"type": t, "weight": w} for t, w in ranked],
        "tactics": sorted(tactics, key=TACTIC_ORDER.index),
        "vectors": vectors,
        "indicators": ind[:30],
        "upi_link": upi_link,
    }
