"""Rules 1.3: task scams, advance fees, sideloaded trading apps, stock-tip groups, digital arrest,
secrecy and pay-to-receive traps; UPI payment links; and the threat profile for the expert panel.
Each new sign is tested in English, Hindi and Telugu, with genuine messages that must stay quiet."""
import pytest

from app.analyzer import AnalysisInput, analyze
from app.extract import extract
from app.rules import RULES_VERSION, run_call_rules, run_rules
from app.threat import defang
from app.upi import parse_upi_link


def codes_of(text):
    return {h.code for h in run_rules(text)}


def evidence(r):
    return {e["code"] for e in r["evidence"]}


@pytest.mark.parametrize("code,texts", [
    ("TASK_SCAM", [
        "Part-time job! Like YouTube videos and earn Rs 3000 per day",
        "Rate hotels and get paid. Simple online tasks and earn ₹500 per task",
        "घर बैठे कमाएं, पार्ट टाइम जॉब, रोज़ ₹2000",
        "పార్ట్ టైమ్ జాబ్, ఇంటి నుండే సంపాదించండి",
    ]),
    ("ADVANCE_FEE", [
        "Pay 20% tax to withdraw your profit today",
        "Recharge Rs 1000 to unlock the merchant level",
        "पैसे निकालने के लिए 15% टैक्स जमा करें",
        "డబ్బు విత్‌డ్రా చేయడానికి ముందు 10% ఫీజు కట్టండి",
    ]),
    ("SIDELOAD", [
        "Download our trading app from this link. It is not on Play Store, so allow unknown sources",
        "यह ऐप प्ले स्टोर पर नहीं है, लिंक से ट्रेडिंग ऐप डाउनलोड करें",
        "ఈ యాప్ ప్లే స్టోర్‌లో లేదు, లింక్ నుంచి యాప్ డౌన్‌లోడ్ చేయండి",
    ]),
    ("STOCK_TIP", [
        "Sure-shot multibagger calls daily, IPO allotment guaranteed for VIP members",
        "Open an institutional account and get special block deal shares",
        "आईपीओ अलॉटमेंट पक्का, इनसाइडर टिप रोज़",
        "ఐపీఓ అలాట్‌మెంట్ గ్యారంటీ, ఇన్‌సైడర్ టిప్స్ రోజూ",
    ]),
    ("DIGITAL_ARREST", [
        "CBI case registered against you. Drugs found in your parcel",
        "Your Aadhaar is linked to a money laundering case. Transfer your savings to the RBI verification account",
        "आपके खिलाफ सीबीआई केस दर्ज है, डिजिटल अरेस्ट",
        "మీ మీద సీబీఐ కేసు ఉంది, డిజిటల్ అరెస్ట్ చేస్తాం",
    ]),
    ("SECRECY", [
        "Stay on video call and do not tell anyone",
        "किसी को भी न बताएं, वीडियो कॉल पर बने रहें",
        "ఎవరికీ చెప్పకండి, వీడియో కాల్‌లోనే ఉండండి",
    ]),
    ("RECEIVE_TRAP", [
        "Scan the QR to receive your refund of Rs 5000",
        "Enter your UPI PIN to receive the cashback",
        "Scan to receive your refund",
        "पैसे पाने के लिए अपना यूपीआई पिन डालें",
        "డబ్బు పొందడానికి మీ UPI పిన్ ఎంటర్ చేయండి",
    ]),
])
def test_new_signs_in_three_languages(code, texts):
    for t in texts:
        assert code in codes_of(t), t


@pytest.mark.parametrize("text", [
    "Your IPO allotment status: 50 shares allotted. Refund for unallotted bids will be credited by Friday.",
    "Hi, I got a part time job at the bakery near college",
    "Anti-money laundering rules require you to update KYC at the branch. Never share your PIN.",
    "Download the Zerodha Kite app from Google Play Store",
    "The app is also available on Play Store and App Store",
    "Rs 5000 received from RAHUL via UPI. Ref 334455",
    "Please don't tell anyone about the surprise party!",
    "Central Bank of India: your account statement is ready",
])
def test_genuine_messages_stay_quiet(text):
    new = {"TASK_SCAM", "ADVANCE_FEE", "SIDELOAD", "STOCK_TIP", "DIGITAL_ARREST", "RECEIVE_TRAP"}
    assert not (codes_of(text) & new), (text, codes_of(text))


def test_secrecy_alone_is_not_a_high_score():
    r = analyze(AnalysisInput(text="Please don't tell anyone about the surprise party!"))
    assert r["category"] == "low"


def test_rules_version_and_call_dedupe():
    assert RULES_VERSION.startswith("rules-1.")
    hits = run_call_rules("This is CBI. Drugs found in your parcel. You will be arrested.")
    assert [h.code for h in hits].count("DIGITAL_ARREST") == 1


def test_scores_for_each_new_scam_type():
    cases = {
        "Part-time job! Like YouTube videos and earn Rs 3000 per day. Pay Rs 1000 to unlock prepaid tasks.": ("task_scam", 45),
        "CBI case filed. Drugs found in your parcel. Stay on video call and do not tell anyone.": ("digital_arrest", 50),
        "Sure-shot multibagger tips. Guaranteed 5% daily returns. Join our VIP group now": ("stock_tip_group", 50),
        "Download our trading app from this link, not on Play Store: https://quick-trade.example.com/app.apk": ("fake_trading_app", 35),
    }
    for text, (primary, minimum) in cases.items():
        r = analyze(AnalysisInput(text=text))
        assert r["threat"]["primary"] == primary, (text, r["threat"])
        assert r["score"] >= minimum, (text, r["score"])


# --- UPI payment links -------------------------------------------------------
LINK = "upi://pay?pa=sebi.refund%40ybl&pn=SEBI%20Refund%20Desk&am=4999.00&tn=Refund&cu=INR"


def test_parse_upi_link():
    p = parse_upi_link(LINK)
    assert p["payee"] == "sebi.refund@ybl" and p["name"] == "SEBI Refund Desk" and p["amount"] == "4,999" and p["note"] == "Refund"
    assert parse_upi_link("upi://pay?pn=NoPayee") is None and parse_upi_link("not a link") is None
    assert parse_upi_link("phonepe://pay?pa=shop.owner@ybl&am=10")["payee"] == "shop.owner@ybl"


def test_upi_link_is_extracted_without_leaking_into_urls():
    e = extract("Pay here " + LINK + " now")
    assert len(e.upi_links) == 1 and e.urls == []


def test_qr_refund_trap_with_brand_name():
    r = analyze(AnalysisInput(text=LINK, source="qr"))
    assert {"UPI_LINK", "UPI_LINK_RECEIVE_TRAP", "UPI_LINK_NAME_MISMATCH"} <= evidence(r)
    assert r["module_totals"]["payment"] == 30 and r["category"] == "caution"
    assert r["threat"]["primary"] == "payment_trap" and r["threat"]["vectors"] == ["qr", "upi_link"]
    shared = analyze(AnalysisInput(text="Scan to receive your refund\n" + LINK, source="qr"))
    assert shared["threat"]["vectors"] == ["qr", "text", "upi_link"] and shared["score"] == 55
    with_msg = analyze(AnalysisInput(text="Scan the QR to receive your refund " + LINK))
    assert with_msg["score"] == 55 and with_msg["category"] == "high"
    assert any(s["code"] == "PIN_ONLY_TO_PAY" for s in with_msg["next_steps"])


def test_ordinary_shop_qr_is_context_only():
    r = analyze(AnalysisInput(text="upi://pay?pa=ramesh.kirana@okaxis&pn=Ramesh%20Kirana%20Store&mc=5411&am=240", source="qr"))
    assert "UPI_LINK" in evidence(r) and not ({"UPI_LINK_RECEIVE_TRAP", "UPI_LINK_NAME_MISMATCH"} & evidence(r))
    assert r["category"] == "low"


def test_verified_valid_handle_with_brand_name_is_not_a_mismatch():
    r = analyze(AnalysisInput(text="upi://pay?pa=zerodha.brk@validhdfc&pn=Zerodha%20Broking&am=1000", source="qr"))
    assert "UPI_LINK_NAME_MISMATCH" not in evidence(r)


# --- threat profile ------------------------------------------------------------
def test_defang():
    assert defang("https://evil.example.com/a.b") == "hxxps://evil[.]example[.]com/a.b"
    assert defang("zerodha-kite.in/login") == "zerodha-kite[.]in/login"


def test_profile_indicators_and_vectors():
    r = analyze(AnalysisInput(text="SEBI registered INA000012345. Guaranteed 5% daily. Pay ₹25,000 to rajesh.k@okaxis or call 9876543210. Visit zerodha-kite.in"))
    t = r["threat"]
    assert t["primary"] == "investment_fraud"
    kinds = {(i["type"], i["value"]) for i in t["indicators"]}
    assert {("upi_id", "rajesh.k@okaxis"), ("phone", "9876543210"), ("amount", "₹25,000"), ("sebi_reg_no", "INA000012345"), ("domain", "zerodha-kite.in")} <= kinds
    assert t["vectors"] == ["text", "link"] and {"unrealistic_returns", "domain_deception"} <= set(t["tactics"])


def test_no_primary_threat_for_genuine_message():
    r = analyze(AnalysisInput(text="Your contract note for 12 Dec is ready. Pay margin only to abc.brk@validhdfc."))
    assert r["threat"]["primary"] is None and r["threat"]["tactics"] == []


def test_service_route_returns_threat_profile_and_source():
    from fastapi.testclient import TestClient
    from app.main import app
    body = {"text": LINK, "source": "qr", "run_network_checks": False}
    r = TestClient(app).post("/analyze", json=body).json()
    assert r["threat"]["primary"] == "payment_trap" and r["threat"]["vectors"][0] == "qr" and r["rules_version"].startswith("rules-1.")
    assert TestClient(app).post("/analyze", json={**body, "source": "carrier-pigeon"}).status_code == 422
