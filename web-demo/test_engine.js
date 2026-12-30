// Same golden cases as the Python tests; the browser engine must agree exactly.
const assert = require("assert");
const E = require("./engine.js")(require("./config.json"));
const codes = (r) => new Set(r.evidence.map((e) => e.code));
const SCAM = "SEBI registered advisor! Guaranteed 5% daily returns. Send the amount to rajesh.k@okaxis and join our VIP group.";
const GEN = "Your contract note for 12 Dec is ready. Pay margin only to abc.brk@validhdfc. Investments are subject to market risk.";
let r = E.analyze({ text: SCAM }); assert.strictEqual(r.score, 65); assert.strictEqual(r.category, "high");
r = E.analyze({ text: SCAM, url: "https://www.nordfx.com/register" }); assert.strictEqual(r.score, 75); assert(codes(r).has("OFFICIAL_RBI_ALERT"));
r = E.analyze({ text: GEN }); assert.strictEqual(r.category, "low"); assert(codes(r).has("VALID_HANDLE_FORMAT"));
r = E.analyze({ text: SCAM, user_checks: [{ portal: "ncrp", result: "found" }] }); assert.strictEqual(r.score, 70);
r = E.analyze({ text: "మీ లాగిన్ ఐడి పంపండి, మేమే ట్రేడ్ చేస్తాం. గ్యారంటీ లాభం" }); assert.strictEqual(r.score, 50); assert.strictEqual(r.detected_language, "te");
r = E.analyze({ text: "Install from link zerodha-pro.apk", app_name: "Zerodha Pro", app_publisher: "Fast Profit Labs" }); assert.strictEqual(r.module_totals.app, 25);
assert.strictEqual(E.checkDomain("zer0dha.com").lookalike_of, "zerodha.com");
assert.strictEqual(E.checkDomain("groww-invest-support.in").lookalike_of, "groww.in");
assert.strictEqual(E.checkDomain("sebi-help-desk.com").lookalike_of, "sebi.gov.in");
assert.strictEqual(E.checkDomain("dhanlaxmibank.co.in").lookalike_of, undefined);
assert(E.checkDomain("kite.zerodha.com").is_genuine);
assert.strictEqual(E.brandIn("License Manager"), null);
assert.strictEqual(E.brandIn("NSE Profit Daily"), "nse");
const hi = new Set(E.runRules("गारंटीड रिटर्न, जल्दी करें, पासवर्ड भेजें").map((h) => h.code));
["GUARANTEED_RETURNS", "URGENCY", "ACCOUNT_HANDLING"].forEach((c) => assert(hi.has(c), c));
// reversed word order and "join now" score the same in all three languages; denials are not warnings
for (const t of ["Guaranteed 5% daily returns, join now", "रोज़ 5% मुनाफ़ा गारंटी, अभी जुड़ें", "రోజుకు 5% లాభం గ్యారంటీ, ఇప్పుడే చేరండి"]) {
  const x = E.analyze({ text: t }); assert.strictEqual(x.score, 50, t); ["GUARANTEED_RETURNS", "RETURN_PROMISE", "URGENCY"].forEach((k) => assert(codes(x).has(k), t + " " + k));
}
for (const t of ["The fund's past performance does not guarantee future returns.", "We cannot guarantee returns", "Returns are not guaranteed", "निवेश में लाभ की गारंटी नहीं है", "స్టాక్ మార్కెట్‌లో లాభం గ్యారంటీ లేదు"])
  assert(!E.runRules(t).some((h) => h.code === "GUARANTEED_RETURNS"), t);
console.log("all browser-engine golden cases match the Python service");
// unknown-caller check, same cases as tests/test_calls.py
let c = E.analyze({ phone_number: "9876543210", claimed_identity: "bank", cnap_name: "Ramesh Kumar" });
assert.strictEqual(c.module_totals.call, 35); assert(codes(c).has("CNAP_PERSON_NAME"));
c = E.analyze({ phone_number: "1600123456", claimed_identity: "bank", cnap_name: "State Bank of India" }); assert.strictEqual(c.score, 0);
c = E.analyze({ phone_number: "+855 12 345 678", claimed_identity: "police", call_text: "This is CBI. Drugs found in your parcel. You will be arrested. Stay on video call, don't tell anyone. Install AnyDesk." });
assert.strictEqual(c.score, 50); assert(codes(c).has("INTL_CLAIMS_INDIAN_ORG")); assert(codes(c).has("REMOTE_ACCESS"));
c = E.analyze({ phone_number: "+91 70800 07189", call_text: "Stock tips with assured returns" }); assert(c.score >= 75);
assert.strictEqual(E.analyzeNumber("0870 2345678").region, "Warangal");
assert.strictEqual(E.analyzeNumber("+971 50 123 4567").country, "United Arab Emirates");
c = E.analyze({ phone_number: "+92 300 1234567", claimed_identity: "bank" });
c.evidence.forEach((e) => Object.values(e.label).forEach((t) => assert(!t.includes("{"), e.code + ": " + t)));
console.log("unknown-caller cases match too");

// someone you know, calling from a new number
c = E.analyze({ phone_number: "+91 87654 32109", claimed_identity: "known", saved_number: "98480 12345", call_text: "Hi, it's me, Ravi. This is my new number. I'm in hospital, please send money urgently." });
assert(codes(c).has("KNOWN_CONTACT_MISMATCH")); assert(c.module_totals.call >= 30); assert(c.next_steps.some((s) => s.code === "CALL_KNOWN_BACK"));
c = E.analyze({ phone_number: "+91 98480 12345", claimed_identity: "known", saved_number: "098480 12345" });
assert(codes(c).has("KNOWN_CONTACT_MATCH")); assert(!codes(c).has("KNOWN_CONTACT_MISMATCH"));
console.log("known-person cases match too");
