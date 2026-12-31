// Live link check for the hosted website (a Vercel Function at /api/link?u=<link>).
// It returns the same facts as ai-service/app/website.py: domain age from RDAP, where the link
// redirects, HTTPS, warning signs on the page, and matches on public phishing lists
// (OpenPhish, Phishing.Database; URLhaus and Google Safe Browsing only when their keys are set).
// It never returns the page itself, so it cannot be used as an open proxy.
//
// SSRF guard, as in ai-service/app/net.py: http and https only, no credentials in the link, no local
// names, every host resolved and refused if any address is private or reserved, checked again on every
// redirect; at most 5 redirects, 3 s per request, 1 MB per page. Residual risk: DNS rebinding between the
// check and the connection; on Vercel there is no private network of ours behind it to reach.
"use strict";
const dns = require("dns").promises;
const net = require("net");
const C = require("../config.json");
const E = require("../engine.js")(C);

const UA = "InvestGuard-checker/0.1 (+academic project; no JavaScript)";
const MAX_REDIRECTS = 5, TIMEOUT_MS = 3000, MAX_BYTES = 1_000_000;
const FEEDS = [
  { name: "OpenPhish", url: "https://openphish.com/feed.txt", kind: "url" },
  { name: "Phishing.Database", url: "https://phish.co.za/latest/phishing-domains-ACTIVE.txt", kind: "domain" },
];
const FEED_REFRESH_MS = 6 * 3600e3, FEED_TIMEOUT_MS = 8000, FEED_MAX_BYTES = 40_000_000;
const feedCache = new Map();
let bootstrap = null, bootstrapAt = 0;
const hits = new Map();

class Unsafe extends Error {}

function ipv4Private(a) {
  const p = a.split(".").map(Number);
  const [x, y] = p;
  return x === 0 || x === 10 || x === 127 || (x === 100 && y >= 64 && y <= 127) || (x === 169 && y === 254) || (x === 172 && y >= 16 && y <= 31) ||
    (x === 192 && y === 168) || (x === 192 && y === 0 && p[2] === 0) || (x === 192 && y === 0 && p[2] === 2) || (x === 198 && (y === 18 || y === 19)) ||
    (x === 198 && y === 51 && p[2] === 100) || (x === 203 && y === 0 && p[2] === 113) || x >= 224;
}
function isPublic(addr) {
  addr = addr.split("%")[0].toLowerCase();
  if (net.isIPv4(addr)) return !ipv4Private(addr);
  if (!net.isIPv6(addr)) return false;
  const mapped = addr.match(/^::ffff:(\d+\.\d+\.\d+\.\d+)$/), hex = addr.match(/^::ffff:([0-9a-f]{1,4}):([0-9a-f]{1,4})$/);
  if (mapped) return !ipv4Private(mapped[1]);
  if (hex) { const a = parseInt(hex[1], 16), b = parseInt(hex[2], 16); return !ipv4Private([a >> 8, a & 255, b >> 8, b & 255].join(".")); }
  if (addr === "::" || addr === "::1" || /^(::|0{1,4}:)/.test(addr)) return false;   // ::/8, incl. old IPv4-compatible forms
  const first = parseInt(addr.split(":")[0] || "0", 16);
  if ((first & 0xfe00) === 0xfc00) return false;   // unique local fc00::/7
  if ((first & 0xffc0) === 0xfe80) return false;   // link-local fe80::/10
  if ((first & 0xff00) === 0xff00) return false;   // multicast
  if (addr.startsWith("2001:db8") || addr.startsWith("64:ff9b") || addr.startsWith("100::")) return false;
  return true;
}
async function checkUrl(u) {
  let p;
  try { p = new URL(u); } catch { throw new Unsafe("not a valid link"); }
  if (!["http:", "https:"].includes(p.protocol)) throw new Unsafe("only http and https links can be checked");
  if (p.username || p.password) throw new Unsafe("links with embedded credentials are refused");
  const host = p.hostname.replace(/^\[|\]$/g, "").replace(/\.$/, "").toLowerCase();
  if (!host || host === "localhost" || host.endsWith(".localhost") || host.endsWith(".internal")) throw new Unsafe("local addresses are refused");
  let addrs;
  if (net.isIP(host)) addrs = [host];
  else {
    try { addrs = (await dns.lookup(host, { all: true, verbatim: true })).map((a) => a.address); } catch { throw new Unsafe("cannot resolve " + host); }
  }
  if (!addrs.length || !addrs.every(isPublic)) throw new Unsafe("the link points to a private or reserved network address");
  return host;
}

async function readCapped(res, cap) {
  const reader = res.body && res.body.getReader ? res.body.getReader() : null;
  if (!reader) return "";
  const chunks = []; let size = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    chunks.push(value); size += value.length;
    if (size >= cap) { try { await reader.cancel(); } catch {} break; }
  }
  return Buffer.concat(chunks.map((c) => Buffer.from(c))).subarray(0, cap).toString("utf8");
}
const visibleText = (html) => html.replace(/<(script|style)[^>]*>[\s\S]*?<\/\1>|<[^>]+>/gi, " ").replace(/\s+/g, " ").trim().slice(0, 20000);

async function safeFetch(url) {
  let current = url; const chain = [];
  try {
    for (let i = 0; i <= MAX_REDIRECTS; i++) {
      await checkUrl(current);
      const res = await fetch(current, { redirect: "manual", headers: { "User-Agent": UA }, signal: AbortSignal.timeout(TIMEOUT_MS) });
      const loc = res.headers.get("location");
      if (res.status >= 300 && res.status < 400 && loc) {
        try { await res.body?.cancel(); } catch {}
        current = new URL(loc, current).href; chain.push(current); continue;
      }
      const ctype = res.headers.get("content-type") || "";
      const body = /html|text/.test(ctype) ? await readCapped(res, MAX_BYTES) : (await res.body?.cancel().catch(() => {}), "");
      return { final: current, status: res.status, https: current.startsWith("https://"), chain, text: body ? visibleText(body) : "", error: null };
    }
    return { final: current, https: current.startsWith("https://"), chain, text: "", error: "too many redirects" };
  } catch (e) {
    const msg = e instanceof Unsafe ? e.message : `could not reach the site (${e.name === "TimeoutError" ? "timeout" : e.name || "error"})`;
    return { final: current, https: current.startsWith("https://"), chain, text: "", error: msg };
  }
}

function registrable(domain) {
  const p = domain.toLowerCase().replace(/^\.+|\.+$/g, "").split(".");
  if (p.length >= 3 && C.secondLevel.includes(p.slice(-2).join("."))) return p.slice(-3).join(".");
  return p.length >= 2 ? p.slice(-2).join(".") : domain;
}
async function domainAge(domain) {
  try {
    if (!bootstrap || Date.now() - bootstrapAt > 24 * 3600e3) {
      bootstrap = await (await fetch("https://data.iana.org/rdap/dns.json", { signal: AbortSignal.timeout(TIMEOUT_MS) })).json();
      bootstrapAt = Date.now();
    }
  } catch { if (!bootstrap) return [null, "RDAP bootstrap failed"]; }
  const reg = registrable(domain), tld = reg.split(".").pop();
  const svc = (bootstrap.services || []).find(([tlds]) => tlds.includes(tld));
  if (!svc) return [null, "no RDAP service for this domain ending"];
  const base = (svc[1].find((u) => u.startsWith("https://")) || svc[1][0]).replace(/\/$/, "");
  try {
    const res = await fetch(`${base}/domain/${reg}`, { headers: { Accept: "application/rdap+json" }, signal: AbortSignal.timeout(TIMEOUT_MS) });
    if (res.status !== 200) return [null, `RDAP answered ${res.status}`];
    const ev = ((await res.json()).events || []).find((e) => e.eventAction === "registration" && e.eventDate);
    if (!ev) return [null, "RDAP record has no registration date"];
    return [Math.max(0, Math.floor((Date.now() - Date.parse(ev.eventDate)) / 86400e3)), "ok"];
  } catch { return [null, "RDAP lookup failed"]; }
}

// Same normalisation and matching as ai-service/app/feeds.py
function normUrl(u) {
  let p; try { p = new URL(u.trim()); } catch { return ""; }
  const host = p.hostname.toLowerCase().replace(/^www\./, "");
  if (!host) return "";
  return host + p.pathname.replace(/\/+$/, "") + (p.search ? p.search : "");
}
async function loadFeed(f) {
  const now = Date.now(), entry = feedCache.get(f.name);
  if (entry && now - entry.at < FEED_REFRESH_MS && entry.items.size) return entry;
  try {
    const res = await fetch(f.url, { headers: { "User-Agent": UA }, signal: AbortSignal.timeout(FEED_TIMEOUT_MS) });
    if (!res.ok) throw new Error(String(res.status));
    const text = await readCapped(res, FEED_MAX_BYTES), items = new Set();
    for (let line of text.split(/\r?\n/)) {
      line = line.trim();
      if (!line || line.startsWith("#")) continue;
      // A line that is not a link or a domain (an HTML error page served as the list, say) is ignored.
      if (f.kind === "url") { if (/^https?:\/\/\S+$/i.test(line)) { const n = normUrl(line); if (n) items.add(n); } }
      else { const d = line.toLowerCase().replace(/^www\./, "").replace(/\.$/, ""); if (/^[a-z0-9-]+(?:\.[a-z0-9-]+)*\.[a-z]{2,63}$/.test(d)) items.add(d); }
    }
    if (!items.size) throw new Error("empty");
    const fresh = { at: now, items, status: "ok" };
    feedCache.set(f.name, fresh);
    return fresh;
  } catch {
    const kept = entry && entry.items.size ? { ...entry, status: "ok (earlier copy)" } : { at: now - FEED_REFRESH_MS + 600e3, items: new Set(), status: "failed" };
    feedCache.set(f.name, kept);
    return kept;
  }
}
function hostCandidates(host) {
  host = host.toLowerCase().replace(/^www\./, "");
  const reg = registrable(host), out = [];
  let h = host;
  while (h && h.length >= reg.length) { out.push(h); if (h === reg || !h.includes(".")) break; h = h.slice(h.indexOf(".") + 1); }
  return out;
}
async function checkFeeds(urls) {
  const matches = [], status = {}, genuine = new Set(C.genuineDomains);
  const loaded = await Promise.all(FEEDS.map(loadFeed));
  FEEDS.forEach((f, i) => {
    const entry = loaded[i]; status[f.name] = entry.status;
    if (!entry.items.size) return;
    for (const u of urls) {
      const n = normUrl(u), host = n.split("/")[0].split("?")[0];
      if (!host || genuine.has(registrable(host))) continue;
      const hit = f.kind === "url" ? (entry.items.has(n) ? "url" : null) : (hostCandidates(host).some((h) => entry.items.has(h)) ? "domain" : null);
      if (hit && !matches.some((m) => m.feed === f.name)) matches.push({ feed: f.name, match: hit, source: f.url });
    }
  });
  const key = process.env.URLHAUS_AUTH_KEY || "";
  if (key) {
    try {
      const res = await fetch("https://urlhaus-api.abuse.ch/v1/url/", { method: "POST", headers: { "Auth-Key": key, "content-type": "application/x-www-form-urlencoded" }, body: "url=" + encodeURIComponent(urls[0]), signal: AbortSignal.timeout(FEED_TIMEOUT_MS) });
      const d = await res.json();
      status.URLhaus = d.query_status === "ok" || d.query_status === "no_results" ? "ok" : "answered " + d.query_status;
      if (d.query_status === "ok") matches.push({ feed: "URLhaus", match: "url", detail: d.threat || "malware_download", source: d.urlhaus_reference || "https://urlhaus.abuse.ch/" });
    } catch { status.URLhaus = "lookup failed"; }
  } else status.URLhaus = "not configured";
  return [matches, status];
}
async function safeBrowsing(url) {
  const key = process.env.SAFE_BROWSING_API_KEY || "";
  if (!key) return [null, "not configured"];
  try {
    const res = await fetch("https://safebrowsing.googleapis.com/v4/threatMatches:find?key=" + encodeURIComponent(key), {
      method: "POST", headers: { "content-type": "application/json" }, signal: AbortSignal.timeout(TIMEOUT_MS),
      body: JSON.stringify({ client: { clientId: "investguard-academic", clientVersion: "0.1" }, threatInfo: { threatTypes: ["MALWARE", "SOCIAL_ENGINEERING", "UNWANTED_SOFTWARE", "POTENTIALLY_HARMFUL_APPLICATION"], platformTypes: ["ANY_PLATFORM"], threatEntryTypes: ["URL"], threatEntries: [{ url }] } }),
    });
    if (!res.ok) return [null, "lookup failed"];
    const m = (await res.json()).matches || [];
    return [m.length ? m[0].threatType : null, "ok"];
  } catch { return [null, "lookup failed"]; }
}

async function gatherFacts(url) {
  const domain = new URL(url).hostname.toLowerCase().replace(/^www\./, "");
  const [fetched, [threat, sbStatus]] = await Promise.all([safeFetch(url), safeBrowsing(url)]);
  // After a redirect to another domain (a link shortener, say) the age that matters is where the link lands.
  const finalDomain = fetched.error ? null : new URL(fetched.final).hostname.toLowerCase().replace(/^www\./, "");
  const ageDomain = finalDomain && finalDomain !== domain && !finalDomain.endsWith("." + domain) ? finalDomain : domain;
  const [age, ageStatus] = await domainAge(ageDomain);
  const checked = [url].concat(fetched.final && fetched.final !== url ? [fetched.final] : []);
  const [feedMatches, feedStatus] = await checkFeeds(checked);
  const pageSigns = fetched.text ? [...new Set(E.runRules(fetched.text).filter((h) => h.weight).map((h) => h.code))].sort() : [];
  const facts = { age_days: age, age_domain: ageDomain, safe_browsing_threat: threat, page_signs: pageSigns, feed_matches: feedMatches, redirects: fetched.chain.slice(0, 5) };
  if (!fetched.error) { facts.https = fetched.https; facts.final_domain = new URL(fetched.final).hostname.toLowerCase().replace(/^www\./, ""); }
  facts.status = { fetch: fetched.error || "ok", rdap: ageStatus, safe_browsing: sbStatus, feeds: feedStatus };
  return facts;
}

function limited(ip) {
  const now = Date.now(), list = (hits.get(ip) || []).filter((t) => now - t < 60e3);
  list.push(now); hits.set(ip, list);
  if (hits.size > 5000) hits.clear();
  return list.length > 20;
}

module.exports = async function handler(req, res) {
  res.setHeader("X-Content-Type-Options", "nosniff");
  if (req.method !== "GET") { res.statusCode = 405; return res.end(); }
  const ip = String(req.headers["x-forwarded-for"] || req.socket?.remoteAddress || "?").split(",")[0].trim();
  if (limited(ip)) { res.statusCode = 429; res.setHeader("content-type", "application/json"); return res.end(JSON.stringify({ error: "too many checks, wait a minute" })); }
  let raw = "";
  try { raw = new URL(req.url, "http://x").searchParams.get("u") || ""; } catch {}
  raw = raw.trim().replace(/[.,);\]]+$/, "");
  if (!raw || raw.length > 2048) { res.statusCode = 400; res.setHeader("content-type", "application/json"); return res.end(JSON.stringify({ error: "give a link in ?u=" })); }
  const url = /^https?:\/\//i.test(raw) ? raw : "http://" + raw;
  let facts;
  try { new URL(url); facts = await gatherFacts(url); } catch (e) {
    res.statusCode = 400; res.setHeader("content-type", "application/json"); return res.end(JSON.stringify({ error: "not a valid link" }));
  }
  res.statusCode = 200;
  res.setHeader("content-type", "application/json; charset=utf-8");
  res.setHeader("Cache-Control", "public, max-age=0, s-maxage=900");
  res.end(JSON.stringify({ url, facts, checked_at: new Date().toISOString() }));
};
module.exports.isPublic = isPublic;
module.exports.checkUrl = checkUrl;
module.exports.hostCandidates = hostCandidates;
module.exports.normUrl = normUrl;
module.exports.gatherFacts = gatherFacts;
module.exports._feedCache = feedCache;
