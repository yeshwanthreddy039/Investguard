"""Rules 1.4: KYC and account-block phishing, OTP requests and remote-access apps sent as messages.
Genuine bank alerts ("never share your OTP") must not count as requests."""
import pytest

from app.analyzer import AnalysisInput, analyze
from app.rules import RULES_VERSION, run_call_rules, run_rules


def codes_of(text):
    return {h.code for h in run_rules(text)}


@pytest.mark.parametrize("text,code", [
    ("Dear customer, your SBI account will be blocked today. Update KYC immediately", "ACCOUNT_BLOCK"),
    ("Your WhatsApp has been suspended. Verify now", "ACCOUNT_BLOCK"),
    ("KYC expired. Update your PAN to avoid suspension", "ACCOUNT_BLOCK"),
    ("Your electricity connection will be disconnected tonight at 9.30 pm", "ACCOUNT_BLOCK"),
    ("आपका खाता ब्लॉक हो जाएगा, तुरंत केवाईसी अपडेट करें", "ACCOUNT_BLOCK"),
    ("మీ అకౌంట్ బ్లాక్ అవుతుంది, కేవైసీ అప్‌డేట్ చేయండి", "ACCOUNT_BLOCK"),
    ("Share the OTP you received to complete your refund", "OTP_REQUEST"),
    ("Please send me the verification code sent to your phone", "OTP_REQUEST"),
    ("ओटीपी बताएं, रिफंड तुरंत मिलेगा", "OTP_REQUEST"),
    ("ఓటీపీ చెప్పండి, రిఫండ్ వెంటనే వస్తుంది", "OTP_REQUEST"),
    ("Download AnyDesk so our executive can fix your account", "REMOTE_ACCESS"),
])
def test_kyc_phishing_signs(text, code):
    assert code in codes_of(text), (text, codes_of(text))


@pytest.mark.parametrize("text", [
    "Your OTP is 482913. Never share your OTP with anyone. -HDFC Bank",
    "482913 is your verification code. Do not share it with anyone.",
    "Don't share your UPI PIN with anyone, even bank staff.",
    "ओटीपी किसी को न बताएं",
    "ఓటీపీ ఎవరికీ చెప్పకండి",
    "Power supply will be interrupted from 10 AM to 2 PM for maintenance",
    "I could click delete right now if I wanted",
])
def test_genuine_alerts_are_not_requests(text):
    assert not (codes_of(text) & {"OTP_REQUEST", "ACCOUNT_BLOCK", "REMOTE_ACCESS"}), (text, codes_of(text))


def test_kyc_message_is_named_kyc_phishing_and_gets_bank_advice():
    r = analyze(AnalysisInput(text="Dear customer, your SBI account will be blocked. Update KYC immediately at sbi-kyc-update.xyz"))
    assert r["category"] == "caution" and r["threat"]["primary"] == "kyc_phishing"
    assert any(s["code"] == "KYC_OFFICIAL_ONLY" for s in r["next_steps"])
    assert RULES_VERSION == "rules-1.4"


def test_same_words_on_a_call_stay_an_impersonation_call_without_double_counting():
    hits = run_call_rules("Your account will be blocked, share the OTP")
    assert [h.code for h in hits].count("OTP_REQUEST") == 1 and [h.code for h in hits].count("ACCOUNT_BLOCK") == 1
    r = analyze(AnalysisInput(call_text="Your account will be blocked, share the OTP"))
    assert r["threat"]["primary"] == "impersonation_call"
