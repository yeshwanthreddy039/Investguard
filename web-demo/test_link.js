// Tests for the live link check (api/link.js). No real network: fetch and DNS are replaced with fakes.
const assert = require("assert");
const dns = require("dns").promises;
const RESOLVE = { "evil.example.net": ["93.184.216.34"], "bit.ly": ["67.199.248.10"], "rebind.example.com": ["10.0.0.7"], "kite.zerodha.com": ["104.18.1.1"], "slow.example.org": ["93.184.216.35"] };
dns.lookup = async (host) => { if (!RESOLVE[host]) throw new Error("ENOTFOUND"); return RESOLVE[host].map((address) => ({ address, family: 4 })); };

const calls = [];
const json = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: { "content-type": "application/json" } });
const text = (t, ctype = "text/plain", status = 200, headers = {}) => new Response(t, { status, headers: { "content-type": ctype, ...headers } });
let feedsDown = false;
globalThis.fetch = async (u, opt = {}) => {
  const url = String(u); calls.push(url);
  if (url.startsWith("https://data.iana.org/")) return json({ services: [[["net", "org", "ly", "com"], ["https://rdap.test/"]]] });
  if (url.startsWith("https://rdap.test/domain/example.net")) return json({ events: [{ eventAction: "registration", eventDate: new Date(Date.now() - 12 * 86400e3).toISOString() }] });
  if (url.startsWith("https://rdap.test/")) return json({}, 404);
  if (url === "https://openphish.com/feed.txt") return feedsDown ? text("", "text/plain", 503) : text("https://evil.example.net/login/\nhttp://sites.google.com/view/fake-kyc\n");
  if (url === "https://phish.co.za/latest/phishing-domains-ACTIVE.txt") return feedsDown ? text("", "text/plain", 503) : text("# active\nbad-broker.example.org\nzerodha.com\n");
  if (url === "http://bit.ly/x9k") { assert.strictEqual(opt.redirect, "manual"); return text("", "text/html", 301, { location: "https://evil.example.net/login" }); }
  if (url === "https://evil.example.net/login") return text("<html><script>x()</script><p>Guaranteed returns, limited slots. Enter your UPI PIN to receive cashback</p></html>", "text/html; charset=utf-8");
  if (url === "http://rebind.example.com/") throw new Error("must not be fetched");
  if (url.startsWith("https://kite.zerodha.com")) return text("<p>Kite</p>", "text/html");
  if (url.startsWith("http://slow.example.org")) { const e = new Error("t"); e.name = "TimeoutError"; throw e; }
  throw new Error("unexpected fetch " + url);
};

const L = require("./api/link.js");
(async () => {
  // SSRF guard
  for (const a of ["127.0.0.1", "10.1.2.3", "172.16.0.1", "192.168.1.1", "169.254.169.254", "100.64.0.1", "0.0.0.0", "::1", "fc00::1", "fe80::1", "::ffff:127.0.0.1", "224.0.0.1"]) assert(!L.isPublic(a), a);
  for (const a of ["93.184.216.34", "2606:4700::1111", "8.8.8.8"]) assert(L.isPublic(a), a);
  for (const u of ["http://localhost:8001/x", "http://127.0.0.1/", "http://169.254.169.254/latest/meta-data", "http://[::1]/", "http://[::ffff:127.0.0.1]/", "http://[::127.0.0.1]/", "http://2130706433/", "http://user:pw@evil.example.net/", "ftp://evil.example.net/", "http://rebind.example.com/", "http://svc.internal/"]) {
    await assert.rejects(L.checkUrl(u), undefined, u);
  }
  assert.deepStrictEqual(L.hostCandidates("a.b.bad-broker.example.org"), ["a.b.bad-broker.example.org", "b.bad-broker.example.org", "bad-broker.example.org", "example.org"]);
  assert.deepStrictEqual(L.hostCandidates("evil.github.io"), ["evil.github.io", "github.io"]);
  assert.strictEqual(L.normUrl("https://WWW.Evil.Example.net/login/"), "evil.example.net/login");

  // shortener -> phishing page: redirect chain, domain age, page signs, list match
  let f = await L.gatherFacts("http://bit.ly/x9k");
  assert.deepStrictEqual(f.redirects, ["https://evil.example.net/login"]);
  assert.strictEqual(f.final_domain, "evil.example.net"); assert.strictEqual(f.https, true);
  assert.strictEqual(f.age_days, 12, "after a shortener the age is read for where the link lands");
  assert.strictEqual(f.age_domain, "evil.example.net");
  assert.deepStrictEqual(f.feed_matches.map((m) => m.feed), ["OpenPhish"]);
  assert.deepStrictEqual(f.page_signs, ["GUARANTEED_RETURNS", "RECEIVE_TRAP", "URGENCY"]);
  assert.strictEqual(f.status.fetch, "ok"); assert.strictEqual(f.status.feeds.OpenPhish, "ok"); assert.strictEqual(f.status.feeds.URLhaus, "not configured");
  assert.strictEqual(f.status.safe_browsing, "not configured");
  f = await L.gatherFacts("https://evil.example.net/login");
  assert.strictEqual(f.age_days, 12);

  // the facts change the score exactly as on the server
  const E = require("./engine.js")(require("./config.json"));
  const r = E.analyze({ text: "Your cashback is ready: bit.ly/x9k", website_facts: await L.gatherFacts("http://bit.ly/x9k") });
  const codes = new Set(r.evidence.map((e) => e.code));
  ["PHISHING_FEED_MATCH", "URL_SHORTENER", "CROSS_REDIRECT", "PAGE_WARNING_SIGNS"].forEach((c) => assert(codes.has(c), c));
  assert(r.score >= 75 && r.threat.primary === "phishing_link");

  // a private target is refused and never fetched; a genuine domain never matches a list; a timeout is reported
  f = await L.gatherFacts("http://rebind.example.com/");
  assert(/private or reserved/.test(f.status.fetch) && !("final_domain" in f));
  f = await L.gatherFacts("https://kite.zerodha.com/dashboard");
  assert.deepStrictEqual(f.feed_matches, []);
  f = await L.gatherFacts("http://slow.example.org/");
  assert(/timeout/.test(f.status.fetch));

  // a list that cannot be loaded is reported as failed, not as clean
  L._feedCache.clear(); feedsDown = true;
  f = await L.gatherFacts("https://evil.example.net/login");
  assert.strictEqual(f.status.feeds.OpenPhish, "failed"); assert.deepStrictEqual(f.feed_matches, []);
  feedsDown = false; L._feedCache.clear();

  // the HTTP handler: method, missing link, rate limit, and it never echoes the page text
  const call = (url, method = "GET", ip = "1.2.3.4") => new Promise((done) => {
    const res = { headers: {}, statusCode: 0, setHeader(k, v) { this.headers[k.toLowerCase()] = v; }, end(b) { done({ status: this.statusCode, headers: this.headers, body: b ? JSON.parse(b) : null }); } };
    L({ method, url, headers: { "x-forwarded-for": ip }, socket: {} }, res);
  });
  assert.strictEqual((await call("/api/link?u=x", "POST")).status, 405);
  assert.strictEqual((await call("/api/link")).status, 400);
  const ok = await call("/api/link?u=" + encodeURIComponent("bit.ly/x9k"), "GET", "5.5.5.5");
  assert.strictEqual(ok.status, 200); assert.strictEqual(ok.body.url, "http://bit.ly/x9k");
  assert(!JSON.stringify(ok.body).includes("limited slots"), "page text must not be returned");
  let last;
  for (let i = 0; i < 21; i++) last = await call("/api/link", "GET", "9.9.9.9");
  assert.strictEqual(last.status, 429);
  console.log("live link check: all cases pass");
})().catch((e) => { console.error(e); process.exit(1); });
