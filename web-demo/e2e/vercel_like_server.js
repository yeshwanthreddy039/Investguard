// Serves web-demo like Vercel does: static files plus /api/link from api/link.js.
// FAKE_NET=1 swaps DNS and fetch for a small fake internet, so the live link check can be tested offline.
const http = require("http"), fs = require("fs"), path = require("path");
const ROOT = path.resolve(__dirname, "..");
if (process.env.FAKE_NET === "1") {
  const dns = require("dns").promises;
  const ips = { "evil.example.net": "93.184.216.34", "bit.ly": "67.199.248.10", "safe-shop.example.org": "93.184.216.40" };
  dns.lookup = async (h) => { if (!ips[h]) throw new Error("ENOTFOUND"); return [{ address: ips[h], family: 4 }]; };
  const j = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { "content-type": "application/json" } });
  const t = (x, c = "text/plain", s = 200, h = {}) => new Response(x, { status: s, headers: { "content-type": c, ...h } });
  globalThis.fetch = async (u) => {
    u = String(u);
    await new Promise((r) => setTimeout(r, 400));
    if (u.startsWith("https://data.iana.org/")) return j({ services: [[["net", "org", "ly"], ["https://rdap.test/"]]] });
    if (u.includes("rdap.test/domain/example.net")) return j({ events: [{ eventAction: "registration", eventDate: new Date(Date.now() - 9 * 86400e3).toISOString() }] });
    if (u.includes("rdap.test/domain/example.org")) return j({ events: [{ eventAction: "registration", eventDate: "2012-05-01T00:00:00Z" }] });
    if (u.startsWith("https://rdap.test/")) return j({}, 404);
    if (u === "https://openphish.com/feed.txt") return t("https://evil.example.net/login\n");
    if (u.startsWith("https://phish.co.za/")) return t("bad-broker.example.org\n");
    if (u === "http://bit.ly/x9k") return t("", "text/html", 301, { location: "https://evil.example.net/login" });
    if (u === "https://evil.example.net/login") return t("<p>Enter your UPI PIN to receive cashback</p>", "text/html");
    if (u.startsWith("https://safe-shop.example.org")) return t("<p>Handmade soaps</p>", "text/html");
    throw new Error("offline " + u);
  };
}
const link = require(path.join(ROOT, "api", "link.js"));
const TYPES = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".json": "application/json", ".webmanifest": "application/manifest+json", ".png": "image/png", ".jpg": "image/jpeg", ".mp4": "video/mp4", ".txt": "text/plain", ".vtt": "text/vtt", ".woff2": "font/woff2" };
http.createServer((req, res) => {
  const u = new URL(req.url, "http://x");
  if (u.pathname === "/api/link") return link(req, res);
  if (u.pathname.startsWith("/api/") || u.pathname === "/share") { res.statusCode = 404; return res.end("not found"); }
  let f = path.join(ROOT, decodeURIComponent(u.pathname));
  if (!f.startsWith(ROOT)) { res.statusCode = 403; return res.end(); }
  if (u.pathname.endsWith("/")) f = path.join(f, "index.html");
  fs.readFile(f, (err, data) => {
    if (err) { res.statusCode = 404; return res.end("not found"); }
    res.setHeader("content-type", TYPES[path.extname(f)] || "application/octet-stream");
    if (u.pathname === "/sw.js") res.setHeader("Cache-Control", "no-cache");
    res.end(data);
  });
}).listen(Number(process.env.PORT || 8090), () => console.log("listening on", process.env.PORT || 8090));
