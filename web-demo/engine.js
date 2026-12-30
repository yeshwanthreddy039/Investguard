// InvestGuard browser engine: a line-by-line port of the Python AI service core
// (extract.py, rules.py, upi.py, lookalike.py, lists.py, risk.py, analyzer.py).
// It reads the same rules, texts and lists, exported by build_config.py.
(function (root) {
  function makeEngine(C) {
    const LANGS = ["en", "hi", "te"];
    const EMAIL = new Set(["gmail", "yahoo", "outlook", "hotmail", "rediffmail", "icloud", "proton"]);
    const UPI_RE = /\b([a-zA-Z0-9][a-zA-Z0-9.\-_]{1,255})@([a-zA-Z][a-zA-Z0-9]{1,63})\b(?!\.[a-zA-Z])/g;
    const URL_RE = /\b((?:https?:\/\/|www\.)[^\s<>"']+|(?:[a-z0-9-]+\.)+(?:com|in|net|org|io|co|app|xyz|top|online|site|info|live|life|world|vip|club|pro|biz|me|cc)(?:\/[^\s<>"']*)?)/gi;
    const PHONE_RE = /(?<!\d)(?:\+91[\s-]?|0)?([6-9]\d{4}[\s-]?\d{5})(?!\d)/g;
    const SEBI_REG_RE = /\b(IN[AHZP])\s?-?\s?(\d{9})\b/gi;
    const SEBI_PREFIX = { INA: "investment_adviser", INH: "research_analyst", INZ: "stock_broker", INP: "portfolio_manager" };
    const APK_RE = /\.apk\b|download\s+(?:the\s+)?apk|apk\s+download/gi;
    const APP_HINT_RE = /(?:download|install|use)\s+(?:our\s+|the\s+)?(?:app\s+)?["']?([A-Z][A-Za-z0-9 ]{2,30}?)["']?\s+(?:app|application)\b/g;
    const SEBI_CLAIM_RE = /sebi\s*(?:-|\s)?(?:registered|regd|approved|certified|authori[sz]ed|licensed)|सेबी\s*(?:पंजीकृत|रजिस्टर्ड|मान्यता)|సెబీ\s*(?:రిజిస్టర్డ్|నమోదిత|ఆమోదం)/gi;
    const VALID_HANDLE = /^([a-zA-Z0-9.\-_]+)\.([a-z]{2,4})@valid([a-z]{2,20})$/i;
    const UPI_FORMAT = /^[a-zA-Z0-9][a-zA-Z0-9.\-_]{1,255}@[a-zA-Z][a-zA-Z0-9]{1,63}$/;
    const RULES = C.rules.map((r) => ({ ...r, res: r.patterns.map((p) => new RegExp(p, "i")) }));
    const CALL_RULES = C.callRules.map((r) => ({ ...r, res: r.patterns.map((p) => new RegExp(p, "i")) }));
    const ORG_WORDS = new RegExp(C.orgWords, "i");
    const looksLikePerson = (n) => !!(n || "").trim() && !ORG_WORDS.test(n);
    function analyzeNumber(raw) {
      const P = C.phone;
      const m = (raw || "").match(/^\s*(?:\+91[\s-]?|0)(\d{2,4})[\s-]/);
      if (m && P.std_codes[m[1]]) return { kind: "indian_landline", country: "India", country_code: "+91", region: P.std_codes[m[1]], national: (raw.replace(/\D/g, "")).slice(-10) };
      let s = (raw || "").replace(/[^\d+]/g, "");
      if (!s || s.replace(/\D/g, "").length < 3) return { kind: "invalid", country: null, region: null };
      const intl = s.startsWith("+") || s.startsWith("00");
      s = s.replace(/^\+/, ""); if (s.startsWith("00")) s = s.slice(2);
      if (!intl) {
        if (s.startsWith("0")) s = "91" + s.slice(1);
        else if (s.length === 10 && "6789".includes(s[0])) s = "91" + s;
        else if (s.startsWith("1600") || s.startsWith("1800")) s = "91" + s;
        else if (!(s.length === 12 && s.startsWith("91"))) s = "91" + s;
      }
      let cc = null;
      for (const size of [3, 2, 1]) if (P.countries[s.slice(0, size)]) { cc = s.slice(0, size); break; }
      if (!cc) return { kind: "international", country: "Unknown country", region: null };
      const nat = s.slice(cc.length);
      if (cc !== "91") return { kind: "international", country: P.countries[cc], country_code: "+" + cc, region: null };
      if (nat.startsWith("1600")) return { kind: "bfsi_service", country: "India", country_code: "+91", region: null };
      if (nat.startsWith("1800")) return { kind: "toll_free", country: "India", country_code: "+91", region: null };
      if (nat.length === 10 && "6789".includes(nat[0])) return { kind: "indian_mobile", country: "India", country_code: "+91", region: null };
      for (const size of [4, 3, 2]) if (P.std_codes[nat.slice(0, size)]) return { kind: "indian_landline", country: "India", country_code: "+91", region: P.std_codes[nat.slice(0, size)] };
      return { kind: "indian_other", country: "India", country_code: "+91", region: null };
    }

    const all = (re, text) => Array.from(text.matchAll(re));
    const dedupe = (arr) => { const s = new Set(); return arr.filter((x) => { const k = x.text.toLowerCase(); if (s.has(k)) return false; s.add(k); return true; }); };
    const span = (m, g = 0) => ({ text: m[g], start: m.index + (g ? m[0].indexOf(m[g]) : 0), end: m.index + (g ? m[0].indexOf(m[g]) : 0) + m[g].length });

    function normaliseUrl(raw) { raw = raw.trim().replace(/[.,);\]]+$/, ""); return /^https?:\/\//i.test(raw) ? raw : "http://" + raw; }
    function domainOf(url) { try { return new URL(normaliseUrl(url)).hostname.toLowerCase().replace(/^www\./, ""); } catch { return ""; } }

    function extract(text) {
      const e = { upi_ids: [], urls: [], phones: [], sebi_reg_nos: [], apk_links: [], app_names: [], sebi_claims: [] };
      if (!text) return e;
      for (const m of all(UPI_RE, text)) if (!EMAIL.has(m[2].toLowerCase())) e.upi_ids.push(span(m));
      const upiSpans = e.upi_ids.map((s) => [s.start, s.end]);
      for (const m of all(URL_RE, text)) {
        if (upiSpans.some(([a, b]) => a <= m.index && m.index < b)) continue;
        e.urls.push({ text: m[0].replace(/[.,);\]]+$/, ""), start: m.index, end: m.index + m[0].length });
      }
      for (const m of all(PHONE_RE, text)) e.phones.push({ text: m[0].trim(), start: m.index, end: m.index + m[0].length });
      for (const m of all(SEBI_REG_RE, text)) { const p = m[1].toUpperCase(); e.sebi_reg_nos.push({ text: m[0], reg_no: p + m[2], type: SEBI_PREFIX[p], start: m.index, end: m.index + m[0].length }); }
      for (const m of all(APK_RE, text)) e.apk_links.push(span(m));
      for (const u of e.urls) if (u.text.toLowerCase().split("?")[0].endsWith(".apk")) e.apk_links.push(u);
      for (const m of all(APP_HINT_RE, text)) e.app_names.push({ ...span(m, 1), text: m[1].trim() });
      for (const m of all(SEBI_CLAIM_RE, text)) e.sebi_claims.push(span(m));
      for (const k of ["upi_ids", "urls", "phones", "apk_links", "app_names"]) e[k] = dedupe(e[k]);
      return e;
    }

    function runRules(text, rules = RULES) {
      const hits = [];
      if (!text) return hits;
      for (const r of rules) {
        let best = null;
        for (const re of r.res) { const m = re.exec(text); if (m && (!best || m.index < best.index)) best = m; }
        if (best) hits.push({ code: r.code, weight: r.weight, text: best[0], start: best.index, end: best.index + best[0].length });
      }
      return hits;
    }

    function detectScript(t) {
      let te = 0, hi = 0;
      for (const ch of t) { const c = ch.codePointAt(0); if (c >= 0xc00 && c <= 0xc7f) te++; else if (c >= 0x900 && c <= 0x97f) hi++; }
      return te === 0 && hi === 0 ? "en" : te >= hi ? "te" : "hi";
    }

    function checkUpi(upi) {
      upi = (upi || "").trim();
      if (!UPI_FORMAT.test(upi)) return { upi_id: upi, format_valid: false, is_valid_handle: false };
      const m = upi.match(VALID_HANDLE);
      return m ? { upi_id: upi, format_valid: true, is_valid_handle: true, category: { brk: "stock broker", mf: "mutual fund" }[m[2].toLowerCase()] || "category not recognised", bank: m[3].toLowerCase() }
               : { upi_id: upi, format_valid: true, is_valid_handle: false };
    }

    // --- lookalikes
    const skeleton = (s) => Array.from(s.toLowerCase()).map((ch) => C.homoglyphs[ch] ?? ch).join("").replaceAll("rn", "m").replaceAll("vv", "w").replace(/[-_ ]/g, "");
    function registrable(domain) {
      const p = domain.toLowerCase().replace(/^\.+|\.+$/g, "").split(".");
      if (p.length >= 3 && C.secondLevel.includes(p.slice(-2).join("."))) return [p.at(-3), p.slice(-3).join(".")];
      if (p.length >= 2) return [p.at(-2), p.slice(-2).join(".")];
      return [domain, domain];
    }
    function lev(a, b) {
      if (a === b) return 0;
      let prev = Array.from({ length: b.length + 1 }, (_, i) => i);
      for (let i = 1; i <= a.length; i++) {
        const cur = [i];
        for (let j = 1; j <= b.length; j++) cur.push(Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] !== b[j - 1])));
        prev = cur;
      }
      return prev.at(-1);
    }
    function checkDomain(domain) {
      try { if (domain.includes("xn--")) domain = new URL("http://" + domain).hostname; } catch {}
      domain = domain.toLowerCase().replace(/^www\./, "");
      const [label, reg] = registrable(domain);
      for (const g of C.genuineDomains) if (reg === g || domain.endsWith("." + g)) return { domain, is_genuine: true };
      const tokens = new Set(label.toLowerCase().split(/[-_.]/));
      for (const [t, d] of Object.entries(C.regulatorTokens)) if (tokens.has(t)) return { domain, is_genuine: false, lookalike_of: d, reason: "uses a regulator's name in another domain" };
      const sk = skeleton(label);
      for (const g of C.genuineDomains) {
        const [gl] = registrable(g), gs = skeleton(gl);
        if (gl.length < 4) continue;
        if (sk === gs) return { domain, is_genuine: false, lookalike_of: g, reason: "swaps look-alike characters" };
        const maxEdits = gl.length >= 8 ? 2 : 1;
        if (gl.length >= 5 && lev(sk, gs) <= maxEdits) return { domain, is_genuine: false, lookalike_of: g, reason: "differs by one or two letters" };
        if (gl.length >= 5 && sk.includes(gs)) return { domain, is_genuine: false, lookalike_of: g, reason: "adds words to a real brand name" };
      }
      return { domain, is_genuine: false };
    }
    function brandIn(text) {
      const sk = skeleton(text);
      const words = new Set((Array.from(text.toLowerCase()).map((ch) => C.homoglyphs[ch] ?? ch).join("").match(/[a-z0-9]+/g)) || []);
      for (const b of [...C.brands].sort((x, y) => y.length - x.length)) {
        if (b.length <= 3) { if (words.has(b)) return b; } else if (sk.includes(skeleton(b))) return b;
      }
      return null;
    }

    // --- lists
    const STOP = new Set(["pvt", "ltd", "private", "limited", "the", "llp", "india", "co", "company"]);
    const normName = (s) => (s.toLowerCase().match(/[a-z0-9]+/g) || []).filter((w) => !STOP.has(w)).join(" ");
    const normSite = (s) => s.toLowerCase().trim().replace(/^https?:\/\//, "").replace(/^www\./, "").replace(/\/+$/, "");
    function ratio(a, b) { // difflib-like similarity: 2*LCS-ish via edit distance fallback
      if (!a.length && !b.length) return 1;
      return 1 - lev(a, b) / Math.max(a.length, b.length);
    }
    const last10 = (s) => { const d = (s || "").replace(/\D/g, ""); return d.length >= 10 ? d.slice(-10) : ""; };
    function matchList(names, sites, source, phones = []) {
      const out = [], seen = new Set(), tels = new Set(phones.map(last10).filter(Boolean));
      const nn = names.map(normName).filter(Boolean), ns = sites.filter(Boolean).map(normSite);
      for (const row of C.lists[source] || []) {
        if (seen.has(row.name)) continue;
        const site = normSite(row.website || "");
        let hit = null;
        const tel = last10(row.phone || "");
        if (tel && tels.has(tel)) hit = "phone";
        else if (site && ns.some((s) => s === site || s.startsWith(site + "/") || s.endsWith("." + site))) hit = "website";
        else { const rn = normName(row.name); for (const n of nn) if (ratio(n, rn) >= 0.88 || (rn.length >= 6 && n.includes(rn))) { hit = "name"; break; } }
        if (hit) { seen.add(row.name); out.push({ name: row.name, match_type: hit, as_of: row.as_of, source: row.source }); }
      }
      return out;
    }

    // --- risk engine
    const BANDS = [[75, "very_high"], [50, "high"], [25, "caution"], [0, "low"]];
    const categoryFor = (s) => BANDS.find(([t]) => s >= t)[1];
    function score(items, applicable, completed) {
      const totals = {};
      for (const it of items) if (it.kind === "warning" || it.kind === "positive") totals[it.module] = (totals[it.module] || 0) + it.weight;
      const capped = {};
      for (const [m, v] of Object.entries(totals)) capped[m] = Math.max(0, Math.min(C.caps[m] ?? 30, v));
      const sub = Object.values(capped).reduce((a, b) => a + b, 0);
      const official = items.filter((i) => i.kind === "official_match");
      const floor = official.length ? C.floor : 0;
      const final = Math.min(100, Math.max(floor, sub));
      const done = [...completed].filter((c) => applicable.has(c));
      const conf = applicable.size ? Math.round((done.length / applicable.size) * 100) / 100 : 0;
      return { score: final, category: categoryFor(final), module_totals: capped, floor, floor_reason: official[0]?.code || null, confidence: conf,
        confidence_label: conf >= 0.8 ? "high" : conf >= 0.5 ? "medium" : "low", checks_applicable: [...applicable].sort(), checks_completed: done.sort(), engine_version: C.engineVersion };
    }

    function label(code, lang, facts = {}) {
      if (facts.claimed && C.claims[facts.claimed]) facts = { ...facts, claimed: C.claims[facts.claimed][lang] };
      const t = (C.labels[code] || {})[lang] || (C.labels[code] || {}).en || code;
      return t.replace(/\{(\w+)\}/g, (_, k) => (facts[k] ?? `{${k}}`));
    }

    const ev = (code, module, kind, weight = 0, extra = {}) => ({ code, module, kind, weight: ["context", "unknown", "official_match"].includes(kind) ? 0 : weight, facts: {}, ...extra });

    function analyze(inp) {
      const items = [], applicable = new Set(), completed = new Set();
      const text = (inp.text || "").slice(0, 5000), ents = extract(text);
      if (text.trim()) {
        applicable.add("message"); completed.add("message");
        for (const h of runRules(text)) items.push(ev(h.code, "message", h.weight ? "warning" : "context", h.weight, { span: { text: h.text, start: h.start, end: h.end } }));
      }
      const claims = ents.sebi_claims.length > 0 || ents.sebi_reg_nos.length > 0;
      const upi = inp.upi_id || ents.upi_ids[0]?.text || null;
      let upiRes = null;
      if (upi) {
        ["payment", "sebi_check", "ncrp"].forEach((c) => applicable.add(c));
        upiRes = checkUpi(upi);
        if (upiRes.format_valid) {
          completed.add("payment");
          if (upiRes.is_valid_handle) items.push(ev("VALID_HANDLE_FORMAT", "payment", "context", 0, { facts: { upi_id: upi } }));
          else if (claims) items.push(ev("NON_VALID_UPI_WITH_CLAIM", "payment", "warning", 25, { facts: { upi_id: upi } }));
        }
      }
      if (ents.phones.length) applicable.add("ncrp");
      const chk = Object.fromEntries((inp.user_checks || []).map((c) => [c.portal, c]));
      if (applicable.has("sebi_check")) {
        const sc = chk.sebi_check;
        if (sc?.result === "found") { completed.add("sebi_check"); items.push(ev("SEBI_CHECK_CONFIRMED", "payment", "positive", -20, { source: "SEBI Check (user-checked)", checked_at: sc.checked_at })); }
        else if (sc?.result === "not_found") { completed.add("sebi_check"); const w = claims ? 20 : 0; items.push(ev("SEBI_CHECK_NOT_FOUND", "payment", w ? "warning" : "context", w, { source: "SEBI Check (user-checked)", checked_at: sc.checked_at })); }
        else items.push(ev("SEBI_CHECK_PENDING", "payment", "unknown"));
      }
      if (applicable.has("ncrp")) {
        const nc = chk.ncrp;
        if (nc?.result === "found") { completed.add("ncrp"); items.push(ev("NCRP_MATCH", "payment", "warning", 20, { source: "NCRP suspect search (user-checked)", checked_at: nc.checked_at })); }
        else if (nc?.result === "not_found") { completed.add("ncrp"); items.push(ev("NCRP_NO_MATCH", "payment", "context", 0, { source: "NCRP suspect search (user-checked)", checked_at: nc.checked_at })); }
        else items.push(ev("NCRP_PENDING", "payment", "unknown"));
      }
      const url = inp.url || ents.urls[0]?.text || null;
      const names = [inp.advisor_name, inp.app_name].filter(Boolean);
      const sites = ents.urls.map((u) => u.text).concat(inp.url ? [inp.url] : []);
      const regs = ents.sebi_reg_nos.map((r) => r.reg_no);
      if (names.length || sites.length || regs.length) {
        applicable.add("registry"); completed.add("registry");
        for (const [src, code] of [["rbi", "OFFICIAL_RBI_ALERT"], ["nse", "OFFICIAL_NSE_CAUTION"]])
          for (const m of matchList(names, sites, src)) items.push(ev(code, "registry", "official_match", 0, { facts: { name: m.name, as_of: m.as_of }, source: m.source }));
        if (names.length || regs.length) { items.push(ev("SEBI_LIST_NOT_LOADED", "registry", "unknown")); completed.delete("registry"); }
      }
      if (url) {
        applicable.add("website");
        const look = checkDomain(domainOf(url));
        if (look.is_genuine) items.push(ev("GENUINE_DOMAIN", "website", "context", 0, { facts: { target: look.domain } }));
        else if (look.lookalike_of) items.push(ev("LOOKALIKE_DOMAIN", "website", "warning", 20, { facts: { target: look.lookalike_of, reason: look.reason } }));
        if (/^http:\/\//i.test(url)) items.push(ev("NO_HTTPS", "website", "warning", 5));
        items.push(ev("DOMAIN_AGE_UNKNOWN", "website", "unknown"));
      }
      const app = inp.app_name || ents.app_names[0]?.text || null;
      if (app || ents.apk_links.length) {
        applicable.add("app"); completed.add("app");
        if (ents.apk_links.length) { const a = ents.apk_links[0]; items.push(ev("APK_LINK", "app", "warning", 15, { span: a })); }
        if (app) {
          const b = brandIn(app);
          if (b && inp.app_publisher) { if (!brandIn(inp.app_publisher)) items.push(ev("APP_IMPERSONATION", "app", "warning", 20, { facts: { brand: b, publisher: inp.app_publisher } })); }
          else if (b) items.push(ev("APP_BRAND_UNVERIFIED", "app", "context", 0, { facts: { brand: b } }));
        }
      }
      let origin = null;
      if (inp.phone_number || (inp.call_text || "").trim()) {
        applicable.add("call"); completed.add("call");
        const claimed = inp.claimed_identity || "unknown";
        const ORIG = { international: "ORIGIN_INTERNATIONAL", indian_mobile: "ORIGIN_INDIAN_MOBILE", indian_landline: "ORIGIN_LANDLINE", bfsi_service: "ORIGIN_1600", toll_free: "ORIGIN_TOLL_FREE", indian_other: "ORIGIN_OTHER", invalid: "ORIGIN_INVALID" };
        if (inp.phone_number) {
          applicable.add("ncrp");
          origin = analyzeNumber(inp.phone_number);
          items.push(ev(ORIG[origin.kind], "call", "context", 0, { facts: { country: origin.country, cc: origin.country_code, region: origin.region } }));
          items.push(ev("NAME_NOT_LOOKED_UP", "call", "context"));
          if (origin.kind === "international" && ["bank", "regulator", "police", "broker"].includes(claimed)) items.push(ev("INTL_CLAIMS_INDIAN_ORG", "call", "warning", 20, { facts: { country: origin.country, claimed } }));
          if (claimed === "bank" || claimed === "broker") {
            if (origin.kind === "bfsi_service") items.push(ev("BFSI_USES_1600", "call", "context"));
            else if (origin.kind !== "invalid") items.push(ev("BFSI_NOT_1600", "call", "warning", 15, { source: "TRAI Direction, 19 Nov 2025" }));
          }
          for (const m of matchList([], [], "nse", [inp.phone_number])) { items.push(ev("OFFICIAL_NSE_CAUTION", "registry", "official_match", 0, { facts: { name: m.name, as_of: m.as_of }, source: m.source })); applicable.add("registry"); completed.add("registry"); }
        }
        if (inp.cnap_name) {
          if (["bank", "regulator", "police", "broker", "company"].includes(claimed) && looksLikePerson(inp.cnap_name)) items.push(ev("CNAP_PERSON_NAME", "call", "warning", 20, { facts: { name: inp.cnap_name, claimed } }));
          else items.push(ev("CNAP_SHOWN", "call", "context", 0, { facts: { name: inp.cnap_name } }));
        }
        if (claimed === "police" || claimed === "regulator") items.push(ev("OFFICIAL_CLAIM_VERIFY", "call", "context"));
        if (claimed === "known") {
          const saved = last10(inp.saved_number || ""), now10 = last10(inp.phone_number || "");
          if (saved && now10 && saved !== now10) items.push(ev("KNOWN_CONTACT_MISMATCH", "call", "warning", 30));
          else if (saved && now10) items.push(ev("KNOWN_CONTACT_MATCH", "call", "context"));
          else items.push(ev("KNOWN_CALL_BACK", "call", "context"));
        }
        for (const h of runRules(inp.call_text || "", CALL_RULES).concat(runRules(inp.call_text || ""))) items.push(ev(h.code, "call", h.weight ? "warning" : "context", h.weight, { span: { text: h.text, start: h.start, end: h.end, field: "call_text" } }));
        if (applicable.has("ncrp") && !items.some((i) => i.code.startsWith("NCRP"))) {
          const nc = chk.ncrp;
          if (nc?.result === "found") { completed.add("ncrp"); items.push(ev("NCRP_MATCH", "payment", "warning", 20, { source: "NCRP suspect search (user-checked)", checked_at: nc.checked_at })); }
          else if (nc?.result === "not_found") { completed.add("ncrp"); items.push(ev("NCRP_NO_MATCH", "payment", "context", 0, { source: "NCRP suspect search (user-checked)", checked_at: nc.checked_at })); }
          else items.push(ev("NCRP_PENDING", "payment", "unknown"));
        }
      }
      const r = score(items, applicable, completed);
      const codes = new Set(items.map((i) => i.code)), steps = [];
      if (r.category === "high" || r.category === "very_high") steps.push("CALL_1930");
      if (codes.has("SEBI_CHECK_PENDING")) steps.push("DO_SEBI_CHECK");
      if (codes.has("NCRP_PENDING")) steps.push("DO_NCRP_CHECK");
      if (codes.has("ACCOUNT_HANDLING")) steps.push("NEVER_SHARE_LOGIN");
      if (codes.has("OTP_REQUEST") || codes.has("REMOTE_ACCESS")) steps.push("NEVER_SHARE_OTP");
      if (["BFSI_NOT_1600", "CNAP_PERSON_NAME", "INTL_CLAIMS_INDIAN_ORG", "OFFICIAL_CLAIM_VERIFY", "DIGITAL_ARREST"].some((c) => codes.has(c))) steps.push("HANG_UP_CALL_BACK");
      if (["KNOWN_CONTACT_MISMATCH", "KNOWN_CONTACT_MATCH", "KNOWN_CALL_BACK"].some((c) => codes.has(c))) steps.push("CALL_KNOWN_BACK");
      if (r.category !== "low") steps.push("REPORT_CHAKSHU");
      return { ...r, detected_language: text ? detectScript(text) : null, entities: ents, upi: upiRes,
        evidence: items.map((i) => ({ ...i, label: Object.fromEntries(LANGS.map((l) => [l, label(i.code, l, i.facts)])) })),
        phone_origin: origin, summary: C.summary[r.category], next_steps: steps.map((s) => ({ code: s, text: C.nextSteps[s] })), disclaimer: C.disclaimer };
    }
    return { analyze, extract, runRules, checkUpi, checkDomain, brandIn, score, analyzeNumber };
  }
  if (typeof module !== "undefined") module.exports = makeEngine; else root.makeEngine = makeEngine;
})(typeof window !== "undefined" ? window : globalThis);
