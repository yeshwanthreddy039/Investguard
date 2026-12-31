"""Run the same inputs through the Python service and the browser engine and compare everything the
report shows: score, category, evidence codes and labels, next steps and the threat profile.
Usage: python3 parity_check.py   (needs node). Exits 1 on any difference."""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "ai-service"))
from app.analyzer import AnalysisInput, UserCheck, analyze  # noqa: E402

LINK = "upi://pay?pa=sebi.refund%40ybl&pn=SEBI%20Refund%20Desk&am=4999.00&tn=Refund&cu=INR"
FACTS = {"https": True, "age_days": 12, "final_domain": "evil.example.net", "redirects": ["https://evil.example.net/login"],
         "feed_matches": [{"feed": "OpenPhish", "match": "url", "source": "https://openphish.com/feed.txt"}],
         "page_signs": ["GUARANTEED_RETURNS"], "status": {"fetch": "ok", "rdap": "ok"}}
CASES = [
    {"text": "SEBI registered advisor! Guaranteed 5% daily returns. Send the amount to rajesh.k@okaxis and join our VIP group."},
    {"text": "Your contract note for 12 Dec is ready. Pay margin only to abc.brk@validhdfc. Investments are subject to market risk."},
    {"text": "Part-time job! Like YouTube videos and earn Rs 3000 per day. Pay Rs 1000 to unlock prepaid tasks. Join t.me/earnfast"},
    {"text": "CBI case filed. Drugs found in your parcel. Stay on video call and do not tell anyone. Transfer your savings to the RBI verification account"},
    {"text": "Sure-shot multibagger tips. Guaranteed 5% daily returns. Join our VIP group now"},
    {"text": "Download our trading app from this link, not on Play Store: https://quick-trade.example.com/app.apk allow unknown sources"},
    {"text": "Scan the QR to receive your refund " + LINK},
    {"text": LINK, "source": "qr"},
    {"text": "upi://pay?pa=ramesh.kirana@okaxis&pn=Ramesh%20Kirana%20Store&mc=5411&am=240", "source": "qr"},
    {"text": "upi://pay?pa=zerodha.brk@validhdfc&pn=Zerodha%20Broking&am=1000", "source": "qr"},
    {"text": "Update your KYC: bit.ly/x9k", "website_facts": FACTS},
    {"text": "Visit https://quick-profit.example.com/join for assured returns", "website_facts": {"https": False, "age_days": None, "status": {"fetch": "failed"}}},
    {"text": "SEBI registered INA000012345. Guaranteed 5% daily. Pay ₹25,000 to rajesh.k@okaxis or call 9876543210. Visit zerodha-kite.in"},
    {"text": "घर बैठे कमाएं, पार्ट टाइम जॉब, रोज़ ₹2000. पैसे निकालने के लिए 15% टैक्स जमा करें"},
    {"text": "మీ మీద సీబీఐ కేసు ఉంది, డిజిటల్ అరెస్ట్ చేస్తాం. ఎవరికీ చెప్పకండి"},
    {"text": "ఐపీఓ అలాట్‌మెంట్ గ్యారంటీ, ఇన్‌సైడర్ టిప్స్ రోజూ. డబ్బు పొందడానికి మీ UPI పిన్ ఎంటర్ చేయండి"},
    {"text": "Rs 5000 received from RAHUL via UPI. Ref 334455"},
    {"phone_number": "+855 12 345 678", "claimed_identity": "police", "call_text": "This is CBI. Drugs found in your parcel. You will be arrested. Stay on video call, don't tell anyone. Install AnyDesk."},
    {"text": "Guaranteed returns", "user_checks": [{"portal": "ncrp", "result": "found"}], "upi_id": "x.y@ybl"},
    {"text": "Pay to unlock: phonepe://pay?pa=task.desk@ibl&pn=Task%20Desk&am=1500.50"},
    {"text": "Scan to receive your refund\n" + LINK, "source": "qr"},
    {"text": "రిఫండ్ కోసం స్కాన్ చేయండి " + LINK, "source": "qr"},
    {"text": "Dear customer, your SBI account will be blocked. Update KYC immediately at sbi-kyc-update.xyz"},
    {"text": "Your OTP is 482913. Never share your OTP with anyone. -HDFC Bank"},
    {"text": "आपका खाता ब्लॉक हो जाएगा, तुरंत केवाईसी अपडेट करें। ओटीपी बताएं"},
    {"text": "Download AnyDesk so our executive can fix your account", "call_text": "Your account will be blocked, share the OTP"},
]


def py(case):
    c = dict(case)
    c["user_checks"] = [UserCheck(**u) for u in c.get("user_checks", [])]
    return analyze(AnalysisInput(**c))


def view(r):
    return {
        "score": r["score"], "category": r["category"], "confidence": float(r["confidence"]),
        "evidence": [(e["code"], e["module"], e["kind"], e["weight"], e["label"]["en"], e["label"]["hi"], e["label"]["te"]) for e in r["evidence"]],
        "steps": [s["code"] for s in r["next_steps"]],
        "threat": {k: r["threat"][k] for k in ("primary", "types", "tactics", "vectors", "indicators", "upi_link")},
        "website": r.get("website"),
    }


SEBI_SRC = "https://www.sebi.gov.in/sebiweb/other/OtherAction.do?doRecognisedFpi=yes&intmId=13"
SEBI_ROWS = [{"name": "1 FINANCE PRIVATE LIMITED", "reg_no": "INA000017523", "type": "investment_adviser", "website": "", "as_of": "2026-12-30", "source": SEBI_SRC},
             {"name": "29K INVESTMENT ADVISERS PRIVATE LTD", "reg_no": "INA200000365", "type": "investment_adviser", "website": "", "as_of": "2026-12-30", "source": SEBI_SRC}]
SEBI_CASES = [
    {"text": "SEBI registered adviser INA000099999. Guaranteed 5% daily returns."},
    {"text": "Our SEBI number is INA000017523, pay the fee now", "advisor_name": "Rajesh Stock Tips"},
    {"text": "Advice from INA000017523", "advisor_name": "1 Finance Pvt Ltd"},
    {"text": "Research analyst INH000012345 shares sure-shot tips"},
    {"text": "Join 29K Investment Advisers", "advisor_name": "29K Investment Advisors Pvt"},
    {"text": "Hello", "advisor_name": "Totally Unknown Capital"},
]


def run_js(cases, sebi_rows=None):
    js = subprocess.run(["node", "-e", """
const C = require('./config.json');
const inp = JSON.parse(require('fs').readFileSync(0, 'utf8'));
if (inp.sebi) C.lists.sebi = inp.sebi;
const E = require('./engine.js')(C);
process.stdout.write(JSON.stringify(inp.cases.map((c) => E.analyze(c))));
"""], input=json.dumps({"cases": cases, "sebi": sebi_rows}), capture_output=True, text=True, cwd=HERE, check=True)
    return json.loads(js.stdout)


def compare(cases, js_results):
    bad = 0
    for case, jr in zip(cases, js_results):
        a, b = view(py(case)), view(jr)
        for k in a:
            if json.dumps(a[k], ensure_ascii=False, sort_keys=True) != json.dumps(b[k], ensure_ascii=False, sort_keys=True):
                bad += 1
                print("DIFF", k, (case.get("text") or case.get("call_text"))[:60])
                print("  py:", json.dumps(a[k], ensure_ascii=False)[:400])
                print("  js:", json.dumps(b[k], ensure_ascii=False)[:400])
    return bad


def main():
    import csv, shutil, tempfile
    from app import lists
    bad = compare(CASES, run_js(CASES))
    with tempfile.TemporaryDirectory() as tmp:          # the same checks with a SEBI list loaded on both sides
        for f in ("rbi_alert_list.csv", "nse_cautions.csv"):
            shutil.copy(lists.SNAPSHOT_DIR / f, Path(tmp) / f)
        with open(Path(tmp) / "sebi_registered.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(SEBI_ROWS[0])); w.writeheader(); w.writerows(SEBI_ROWS)
        old = lists.SNAPSHOT_DIR
        lists.SNAPSHOT_DIR = Path(tmp); lists.reload()
        try:
            bad += compare(SEBI_CASES, run_js(SEBI_CASES, SEBI_ROWS))
        finally:
            lists.SNAPSHOT_DIR = old; lists.reload()
    total = len(CASES) + len(SEBI_CASES)
    print(f"{total} cases ({len(SEBI_CASES)} with a SEBI list loaded), {bad} differences")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
