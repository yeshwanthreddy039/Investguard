"""Unknown-caller check: coarse number origin, 1600 rule, CNAP name mismatch, call-script rules."""
from fastapi.testclient import TestClient

from app.analyzer import AnalysisInput, analyze
from app.main import app
from app.phone import analyze_number, looks_like_person


def codes(r):
    return {e["code"] for e in r["evidence"]}


def test_number_origin_kinds():
    assert analyze_number("+91 98765 43210")["kind"] == "indian_mobile"
    assert analyze_number("98765 43210")["kind"] == "indian_mobile"
    land = analyze_number("040-2345 6789")
    assert land["kind"] == "indian_landline" and land["region"] == "Hyderabad"
    assert analyze_number("0870 2345678")["region"] == "Warangal"
    assert analyze_number("1600123456")["kind"] == "bfsi_service"
    assert analyze_number("1800 425 1234")["kind"] == "toll_free"
    kh = analyze_number("+855 12 345 678")
    assert kh["kind"] == "international" and kh["country"] == "Cambodia"
    assert analyze_number("+971 50 123 4567")["country"] == "United Arab Emirates"
    assert analyze_number("+852 5123 4567")["country"] == "Hong Kong"
    assert analyze_number("12")["kind"] == "invalid"


def test_origin_never_returns_owner_name():
    r = analyze(AnalysisInput(phone_number="+91 98765 43210"))
    assert "NAME_NOT_LOOKED_UP" in codes(r)
    assert set(r["phone_origin"]) <= {"kind", "country", "country_code", "region", "national"}


def test_cnap_person_name_vs_claimed_bank():
    assert looks_like_person("Ramesh Kumar") and not looks_like_person("HDFC Bank Ltd")
    r = analyze(AnalysisInput(phone_number="9876543210", claimed_identity="bank", cnap_name="Ramesh Kumar"))
    assert {"CNAP_PERSON_NAME", "BFSI_NOT_1600"} <= codes(r)
    assert r["module_totals"]["call"] == 35
    te = [e for e in r["evidence"] if e["code"] == "CNAP_PERSON_NAME"][0]["label"]["te"]
    assert "బ్యాంక్" in te and "Ramesh Kumar" in te


def test_1600_bank_call_is_not_penalised():
    r = analyze(AnalysisInput(phone_number="1600123456", claimed_identity="bank", cnap_name="State Bank of India"))
    assert "BFSI_USES_1600" in codes(r) and r["score"] == 0


def test_digital_arrest_call_from_abroad():
    said = "This is CBI. Drugs found in your parcel. You will be arrested. Stay on video call, don't tell anyone. Install AnyDesk."
    r = analyze(AnalysisInput(phone_number="+855 12 345 678", claimed_identity="police", call_text=said))
    assert {"DIGITAL_ARREST", "REMOTE_ACCESS", "INTL_CLAIMS_INDIAN_ORG", "OFFICIAL_CLAIM_VERIFY"} <= codes(r)
    assert r["score"] == 50 and r["category"] == "high"  # call module capped at 50
    assert any(s["code"] == "HANG_UP_CALL_BACK" for s in r["next_steps"])


def test_telugu_call_script():
    r = analyze(AnalysisInput(call_text="మీ ఓటీపీ చెప్పండి, లేకపోతే అకౌంట్ బ్లాక్ అవుతుంది"))
    assert {"OTP_REQUEST"} <= codes(r)


def test_nse_caution_phone_sets_floor():
    r = analyze(AnalysisInput(phone_number="+91 70800 07189", call_text="Stock tips with assured returns, share login ID and password"))
    assert "OFFICIAL_NSE_CAUTION" in codes(r) and r["score"] >= 75


def test_api_call_fields():
    c = TestClient(app)
    res = c.post("/analyze", json={"phone_number": "9876543210", "claimed_identity": "broker", "call_text": "share your OTP"})
    assert res.status_code == 200 and res.json()["phone_origin"]["kind"] == "indian_mobile"
    assert c.post("/analyze", json={"claimed_identity": "alien"}).status_code == 422


def test_intl_claim_label_has_no_placeholders():
    r = analyze(AnalysisInput(phone_number="+92 300 1234567", claimed_identity="bank"))
    for e in r["evidence"]:
        for text in e["label"].values():
            assert "{" not in text, (e["code"], text)


def test_known_person_new_number():
    said = "Hi, it's me, Ravi. This is my new number. I'm in hospital, please send money urgently."
    r = analyze(AnalysisInput(phone_number="+91 87654 32109", claimed_identity="known", saved_number="98480 12345", call_text=said))
    assert "KNOWN_CONTACT_MISMATCH" in codes(r) and r["module_totals"]["call"] >= 30
    assert any(s["code"] == "CALL_KNOWN_BACK" for s in r["next_steps"])


def test_known_person_same_number_still_says_call_back():
    r = analyze(AnalysisInput(phone_number="+91 98480 12345", claimed_identity="known", saved_number="098480 12345"))
    assert "KNOWN_CONTACT_MATCH" in codes(r) and "KNOWN_CONTACT_MISMATCH" not in codes(r)
    assert analyze(AnalysisInput(phone_number="9848012345", claimed_identity="known"))["evidence"][-1]["code"] in {"KNOWN_CALL_BACK", "NCRP_PENDING"}


def test_api_known_claim():
    res = TestClient(app).post("/analyze", json={"phone_number": "8765432109", "claimed_identity": "known", "saved_number": "9848012345"})
    assert res.status_code == 200 and any(e["code"] == "KNOWN_CONTACT_MISMATCH" for e in res.json()["evidence"])
