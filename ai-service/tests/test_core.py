"""Unit and golden-case tests for the AI service core. Messages are synthetic samples."""
from fastapi.testclient import TestClient

from app.analyzer import AnalysisInput, UserCheck, analyze
from app.explain import LABELS, NEXT_STEPS, SUMMARY
from app.extract import extract
from app.lookalike import brand_in, check_domain
from app.main import app
from app.risk import Evidence, score
from app.rules import detect_script, run_rules
from app.upi import check_upi

SCAM_EN = "SEBI registered advisor! Guaranteed 5% daily returns. Send the amount to rajesh.k@okaxis and join our VIP group."
GENUINE_EN = "Your contract note for 12 Dec is ready. Pay margin only to abc.brk@validhdfc. Investments are subject to market risk."


def codes(report):
    return {e["code"] for e in report["evidence"]}


# --- extraction -------------------------------------------------------------
def test_extract_upi_not_email():
    e = extract("Pay rajesh.k@okaxis or mail me at rajesh@gmail.com")
    assert [s.text for s in e.upi_ids] == ["rajesh.k@okaxis"]


def test_extract_valid_handle_not_url():
    e = extract("Pay to abc.brk@validhdfc only")
    assert e.upi_ids[0].text == "abc.brk@validhdfc"
    assert e.urls == []


def test_extract_phone_reg_no_apk_claim():
    e = extract("Call +91 98765 43210, SEBI Regd INA000012345, download apk from trade-x.top/app.apk")
    assert e.phones and e.sebi_reg_nos[0]["reg_no"] == "INA000012345"
    assert e.sebi_reg_nos[0]["type"] == "investment_adviser"
    assert e.apk_links and e.sebi_claims


# --- rules ------------------------------------------------------------------
def test_rules_english():
    hit_codes = {h.code for h in run_rules(SCAM_EN)}
    assert {"GUARANTEED_RETURNS", "RETURN_PROMISE", "GROUP_INVITE"} <= hit_codes
    assert "URGENCY" in {h.code for h in run_rules("Limited slots, pay now")}


def test_rules_telugu_and_hindi():
    te = "రోజుకు 3% లాభం, రిస్క్ లేదు. మీ లాగిన్ ఐడి పంపండి"
    hi = "गारंटीड रिटर्न, जल्दी करें, पासवर्ड भेजें"
    assert {"RETURN_PROMISE", "GUARANTEED_RETURNS", "ACCOUNT_HANDLING"} <= {h.code for h in run_rules(te)}
    assert {"GUARANTEED_RETURNS", "URGENCY", "ACCOUNT_HANDLING"} <= {h.code for h in run_rules(hi)}
    assert detect_script(te) == "te" and detect_script(hi) == "hi" and detect_script("hello") == "en"


def test_assured_with_number_between():
    assert "GUARANTEED_RETURNS" in {h.code for h in run_rules("Assured 10% weekly profit")}


def test_rules_spans_point_at_text():
    for h in run_rules(SCAM_EN):
        assert SCAM_EN[h.start:h.end] == h.text


def test_genuine_message_has_no_scored_rules():
    assert [h for h in run_rules(GENUINE_EN) if h.weight > 0] == []


# --- UPI --------------------------------------------------------------------
def test_upi_rules():
    assert check_upi("abc.brk@validhdfc").is_valid_handle
    assert check_upi("xyz.mf@validicici").category == "mutual fund"
    r = check_upi("rajesh.k@okaxis")
    assert r.format_valid and not r.is_valid_handle
    assert not check_upi("not a upi").format_valid


# --- lookalikes -------------------------------------------------------------
def test_lookalike_domains():
    assert check_domain("zerodha.com").is_genuine
    assert check_domain("kite.zerodha.com").is_genuine
    assert check_domain("zer0dha.com").lookalike_of == "zerodha.com"
    assert check_domain("groww-invest-support.in").lookalike_of == "groww.in"
    assert check_domain("sebi-help-desk.com").lookalike_of == "sebi.gov.in"
    assert check_domain("dhanlaxmibank.co.in").lookalike_of is None
    assert check_domain("example.org").lookalike_of is None


def test_brand_in():
    assert brand_in("Zerodha Kite Pro") == "zerodha"
    assert brand_in("NSE Profit Daily") == "nse"
    assert brand_in("License Manager") is None


# --- risk engine ------------------------------------------------------------
def test_caps_and_floor():
    items = [Evidence("A", "message", "warning", 40), Evidence("B", "message", "warning", 30)]
    r = score(items, {"message"}, {"message"})
    assert r["score"] == 50 and r["category"] == "high"
    items.append(Evidence("RBI", "registry", "official_match", 99))
    assert score(items, {"message"}, {"message"})["score"] == 75


def test_positive_cannot_cancel_other_modules():
    items = [Evidence("A", "message", "warning", 25), Evidence("OK", "payment", "positive", -20)]
    assert score(items, {"message", "payment"}, {"message", "payment"})["score"] == 25


def test_missing_data_lowers_confidence_not_score():
    items = [Evidence("A", "message", "warning", 25), Evidence("U", "website", "unknown")]
    r = score(items, {"message", "website"}, {"message"})
    assert r["score"] == 25 and r["confidence"] == 0.5 and r["confidence_label"] == "medium"


# --- golden cases (Phase 2 design examples) ---------------------------------
def test_golden_design_example_scores_65():
    # "guaranteed" +25, "5% daily" +15, non-@valid UPI with a SEBI claim +25 = 65
    r = analyze(AnalysisInput(text=SCAM_EN))
    assert r["score"] == 65 and r["category"] == "high"
    assert {"GUARANTEED_RETURNS", "RETURN_PROMISE", "NON_VALID_UPI_WITH_CLAIM"} <= codes(r)


def test_golden_rbi_alert_list_floor():
    r = analyze(AnalysisInput(text=SCAM_EN, url="https://www.nordfx.com/register"))
    assert "OFFICIAL_RBI_ALERT" in codes(r)
    assert r["score"] == 75 and r["category"] == "very_high"


def test_golden_genuine_broker_message_low():
    r = analyze(AnalysisInput(text=GENUINE_EN))
    assert r["category"] == "low" and "VALID_HANDLE_FORMAT" in codes(r)


def test_user_checks_rescore():
    base = analyze(AnalysisInput(text=SCAM_EN))
    found = analyze(AnalysisInput(text=SCAM_EN, user_checks=[UserCheck("ncrp", "found")]))
    assert found["score"] == min(100, base["score"] + 5)  # payment module capped at 30
    assert "NCRP_MATCH" in codes(found)
    assert "ncrp" in found["checks_completed"]


def test_account_handling_telugu_report_language():
    r = analyze(AnalysisInput(text="మీ లాగిన్ ఐడి పంపండి, మేమే ట్రేడ్ చేస్తాం. గ్యారంటీ లాభం", language="te"))
    assert r["detected_language"] == "te"
    # 30 + 25 = 55, but the message module is capped at 50
    assert r["score"] == 50 and r["category"] == "high"
    assert any(s["code"] == "NEVER_SHARE_LOGIN" for s in r["next_steps"])


def test_website_facts_and_lookalike():
    r = analyze(AnalysisInput(url="https://zer0dha-kite.top", website_facts={"https": True, "age_days": 12, "final_domain": "pay-now.xyz"}))
    assert {"LOOKALIKE_DOMAIN", "NEW_DOMAIN", "CROSS_REDIRECT"} <= codes(r)
    assert r["module_totals"]["website"] == 30  # 20 + 10 + 5, capped at 30


def test_app_impersonation_and_apk():
    r = analyze(AnalysisInput(text="Install from link zerodha-pro.apk", app_name="Zerodha Pro", app_publisher="Fast Profit Labs"))
    assert {"APK_LINK", "APP_IMPERSONATION"} <= codes(r)
    assert r["module_totals"]["app"] == 25


def test_sebi_list_not_loaded_is_unknown_not_risk():
    r = analyze(AnalysisInput(advisor_name="Some Advisory Pvt Ltd"))
    assert "SEBI_LIST_NOT_LOADED" in codes(r) and r["score"] == 0


def test_every_code_has_three_languages():
    for code, langs in LABELS.items():
        assert set(langs) == {"en", "hi", "te"}, code
    for table in (SUMMARY, NEXT_STEPS):
        for code, langs in table.items():
            assert set(langs) == {"en", "hi", "te"}, code


# --- API --------------------------------------------------------------------
def test_api_analyze_and_validation():
    client = TestClient(app)
    assert client.get("/health").json()["status"] == "ok"
    ok = client.post("/analyze", json={"text": SCAM_EN, "language": "hi"})
    assert ok.status_code == 200 and ok.json()["score"] == 65
    assert client.post("/analyze", json={}).status_code == 422
    assert client.post("/analyze", json={"text": "x" * 5001}).status_code == 422


def test_reversed_word_order_and_join_now_in_hindi_and_telugu():
    # "profit guaranteed, join now" scores the same in all three languages
    for text in ("Guaranteed 5% daily returns, join now", "रोज़ 5% मुनाफ़ा गारंटी, अभी जुड़ें", "రోజుకు 5% లాభం గ్యారంటీ, ఇప్పుడే చేరండి"):
        r = analyze(AnalysisInput(text=text))
        assert {"GUARANTEED_RETURNS", "RETURN_PROMISE", "URGENCY"} <= codes(r) and r["score"] == 50, text
    assert "GUARANTEED_RETURNS" in {h.code for h in run_rules("मुनाफे की गारंटी")}
    assert "GUARANTEED_RETURNS" in {h.code for h in run_rules("Returns are 100% guaranteed")}


def test_denied_guarantees_are_not_warnings():
    for text in ("The fund's past performance does not guarantee future returns.", "We cannot guarantee returns",
                 "Returns are not guaranteed", "निवेश में लाभ की गारंटी नहीं है", "స్టాక్ మార్కెట్‌లో లాభం గ్యారంటీ లేదు"):
        assert "GUARANTEED_RETURNS" not in {h.code for h in run_rules(text)}, text
