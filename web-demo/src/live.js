
// Threat details for experts, the UPI QR scanner and the live link check.
// The live link check calls /api/link (a Vercel Function on the hosted site). When the page is served by the
// InvestGuard API instead, the server runs the same checks itself, so this file does nothing extra there.
const XP = {
  en: { t: "Threat details", sub: "for experts", type: "Threat type", vec: "Attack vector", tac: "Tactics", sev: "Severity", ioc: "Indicators",
    none_type: "No clear scam pattern", none_tac: "None found", none_ioc: "No indicators in what you entered", live: "Live link check",
    age: "Domain registered {n} days ago", age_unk: "Domain age unknown", redir: "Redirects to", lists: "Public phishing lists", listed: "Listed on {f}",
    clean: "Not listed on {f}", failed: "Could not check {f}", https: "Uses HTTPS", nohttps: "No HTTPS", checking: "Checking the link live…",
    off: "The live link check runs on the hosted InvestGuard site or the InvestGuard server. It is not available on this copy.", copy: "Copy indicators", copied: "Copied",
    fetch_fail: "Could not open the page: {e}", engine: "Rules", conf: "confidence", rep_t: "InvestGuard threat report", rep_checked: "Checked",
    notes: { "redirect target": "redirect target", "from payment link": "from payment link", caller: "caller", claimed: "claimed", "in payment link": "in payment link", redirect: "redirect" },
    scan: "Scan QR", qr_reading: "Reading the QR code…", qr_none: "No QR code found in that picture. Try a closer, sharper photo of just the code.", qr_err: "Could not open that picture." },
  hi: { t: "खतरे का विवरण", sub: "विशेषज्ञों के लिए", type: "खतरे का प्रकार", vec: "हमले का तरीका", tac: "चालें", sev: "गंभीरता", ioc: "संकेतक (IOC)",
    none_type: "कोई साफ़ धोखाधड़ी पैटर्न नहीं", none_tac: "कोई नहीं मिली", none_ioc: "आपने जो डाला उसमें कोई संकेतक नहीं", live: "लाइव लिंक जाँच",
    age: "डोमेन {n} दिन पहले रजिस्टर हुआ", age_unk: "डोमेन की उम्र पता नहीं", redir: "यहाँ रीडायरेक्ट होता है", lists: "सार्वजनिक फ़िशिंग सूचियाँ", listed: "{f} की सूची में है",
    clean: "{f} की सूची में नहीं", failed: "{f} जाँच नहीं हो सकी", https: "HTTPS है", nohttps: "HTTPS नहीं है", checking: "लिंक की लाइव जाँच हो रही है…",
    off: "लाइव लिंक जाँच होस्ट की गई InvestGuard साइट या InvestGuard सर्वर पर चलती है। इस कॉपी पर यह उपलब्ध नहीं है।", copy: "संकेतक कॉपी करें", copied: "कॉपी हो गया",
    fetch_fail: "पेज नहीं खुल सका: {e}", engine: "नियम", conf: "भरोसा", rep_t: "InvestGuard खतरा रिपोर्ट", rep_checked: "जाँच का समय",
    notes: { "redirect target": "रीडायरेक्ट का पता", "from payment link": "भुगतान लिंक से", caller: "कॉल करने वाला", claimed: "दावा किया गया", "in payment link": "भुगतान लिंक में", redirect: "रीडायरेक्ट" },
    scan: "QR स्कैन करें", qr_reading: "QR कोड पढ़ा जा रहा है…", qr_none: "इस तस्वीर में QR कोड नहीं मिला। सिर्फ़ कोड की पास से, साफ़ फ़ोटो लें।", qr_err: "यह तस्वीर नहीं खुल सकी।" },
  te: { t: "ముప్పు వివరాలు", sub: "నిపుణుల కోసం", type: "ముప్పు రకం", vec: "దాడి మార్గం", tac: "ఎత్తుగడలు", sev: "తీవ్రత", ioc: "సూచికలు (IOC)",
    none_type: "స్పష్టమైన మోసం నమూనా లేదు", none_tac: "ఏవీ కనిపించలేదు", none_ioc: "మీరు ఇచ్చినదానిలో సూచికలు లేవు", live: "లైవ్ లింక్ తనిఖీ",
    age: "డొమైన్ {n} రోజుల క్రితం రిజిస్టర్ అయింది", age_unk: "డొమైన్ వయసు తెలియదు", redir: "ఇక్కడికి రీడైరెక్ట్ అవుతుంది", lists: "పబ్లిక్ ఫిషింగ్ జాబితాలు", listed: "{f} జాబితాలో ఉంది",
    clean: "{f} జాబితాలో లేదు", failed: "{f} తనిఖీ కాలేదు", https: "HTTPS ఉంది", nohttps: "HTTPS లేదు", checking: "లింక్‌ను లైవ్‌గా తనిఖీ చేస్తున్నాం…",
    off: "లైవ్ లింక్ తనిఖీ హోస్ట్ చేసిన InvestGuard సైట్‌లో లేదా InvestGuard సర్వర్‌లో జరుగుతుంది. ఈ కాపీలో అది అందుబాటులో లేదు.", copy: "సూచికలు కాపీ చేయండి", copied: "కాపీ అయింది",
    fetch_fail: "పేజీ తెరుచుకోలేదు: {e}", engine: "నియమాలు", conf: "నమ్మకం", rep_t: "InvestGuard ముప్పు నివేదిక", rep_checked: "తనిఖీ సమయం",
    notes: { "redirect target": "రీడైరెక్ట్ చిరునామా", "from payment link": "చెల్లింపు లింక్ నుంచి", caller: "కాల్ చేసినవారు", claimed: "చెప్పుకున్నది", "in payment link": "చెల్లింపు లింక్‌లో", redirect: "రీడైరెక్ట్" },
    scan: "QR స్కాన్", qr_reading: "QR కోడ్ చదువుతున్నాం…", qr_none: "ఈ ఫోటోలో QR కోడ్ కనిపించలేదు. కోడ్‌ను మాత్రమే దగ్గరగా, స్పష్టంగా ఫోటో తీయండి.", qr_err: "ఈ ఫోటో తెరుచుకోలేదు." },
};
const TL = CONFIG.threat.labels;
let xpOpen = false, qrText = null, imageText = null;
const live = { cache: new Map(), pending: null, off: false };

// --- which input the check came from, and the live facts for its link
function liveUrl(inp) {
  if (!inp || mode === "call") return null;
  const raw = inp.url || (E.extract(inp.text || "").urls[0] || {}).text;
  if (!raw) return null;
  const u = raw.trim().replace(/[.,);\]]+$/, "");
  return /^https?:\/\//i.test(u) ? u : "http://" + u;
}
function inputSource(t) { return qrText && t === qrText ? "qr" : imageText && t === imageText ? "image" : null; }
const baseAnalyze = E.analyze;
E.analyze = (inp) => {
  const u = liveUrl(inp), f = u && live.cache.get(u);
  return baseAnalyze({ ...inp, ...(f && !inp.website_facts ? { website_facts: f } : {}) });
};

async function startLive() {
  if (apiOn || live.off || !/^https?:$/.test(location.protocol)) return;
  const u = liveUrl(lastInput);
  if (!u || live.cache.has(u) || live.pending === u) return;
  live.pending = u;
  render(last);
  try {
    const ctl = new AbortController(), timer = setTimeout(() => ctl.abort(), 20000);
    const res = await fetch("/api/link?u=" + encodeURIComponent(u), { signal: ctl.signal });
    clearTimeout(timer);
    const ctype = res.headers.get("content-type") || "";
    if (res.status === 404 || !ctype.includes("json")) { live.off = true; return; }
    const j = await res.json();
    if (j && j.facts) live.cache.set(u, j.facts);
  } catch (e) {
    /* network error or timeout: leave the link unchecked */
  } finally {
    live.pending = null;
    if (liveUrl(lastInput) === u) run(true); else if (last) render(last);
  }
}
// SEBI's register is loaded only when a check quotes a registration number or names an adviser.
const sebi = { loading: null };
function needsSebi(inp) { return !!inp && mode !== "call" && (!!inp.advisor_name || !!inp.app_name || /\bIN[AHZP]\s?-?\s?\d{9}\b/i.test(inp.text || "")); }
async function ensureSebi() {
  if (!CONFIG.sebiFile || CONFIG.lists.sebi || !needsSebi(lastInput) || !/^https?:$/.test(location.protocol)) return;
  sebi.loading = sebi.loading || fetch(CONFIG.sebiFile.path).then((r) => (r.ok ? r.json() : null)).then((j) => {
    if (j && j.rows) CONFIG.lists.sebi = j.rows.map(([name, reg_no, type, as_of, si]) => ({ name, reg_no, type, as_of, source: j.sources[si] }));
  }).catch(() => {});
  await sebi.loading;
  if (CONFIG.lists.sebi && lastInput && needsSebi(lastInput)) run(true);
}
const runBeforeLive = run;
run = function (quiet) { runBeforeLive(quiet); if (!quiet) { startLive(); ensureSebi(); } };

// --- expert panel
function xpanel(r) {
  const x = XP[lang], th = r.threat || { types: [], tactics: [], vectors: [], indicators: [] }, L = (grp, k) => (TL[grp][k] || {})[lang] || k;
  const chips = (arr, grp) => arr.map((k) => `<span class="xchip">${esc(L(grp, k))}</span>`).join("");
  const others = th.types.filter((t) => t.type !== th.primary).map((t) => esc(L("threat", t.type))).join(", ");
  let h = `<details class="xp" id="xp"${xpOpen ? " open" : ""}><summary><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5l7.5 2.8v5.6c0 4.6-3.1 8.6-7.5 10.1-4.4-1.5-7.5-5.5-7.5-10.1V5.3z" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M12 8v5m0 3h.01" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg><span>${x.t}</span><span class="xsub">${x.sub}</span></summary><div class="xbody">`;
  h += `<dl class="xgrid"><dt>${x.type}</dt><dd>${th.primary ? `<b class="xprim">${esc(L("threat", th.primary))}</b>${others ? `<span class="small"> · ${others}</span>` : ""}` : `<span class="small">${x.none_type}</span>`}</dd>`;
  h += `<dt>${x.vec}</dt><dd>${chips(th.vectors, "vector") || "–"}</dd><dt>${x.tac}</dt><dd>${chips(th.tactics, "tactic") || `<span class="small">${x.none_tac}</span>`}</dd>`;
  h += `<dt>${x.sev}</dt><dd>${r.score}/100 · ${esc(T[lang].cats[r.category])} · ${x.conf} ${Math.round(r.confidence * 100)}%</dd></dl>`;
  h += `<h4>${x.ioc}</h4>`;
  if (th.indicators.length) {
    h += `<table class="ioc"><tbody>` + th.indicators.map((i) => `<tr><th scope="row">${esc(L("indicator", i.type))}</th><td><code>${esc(i.defanged)}</code>${i.note ? `<span class="small"> · ${esc(x.notes[i.note] || i.note)}</span>` : ""}</td></tr>`).join("") + `</tbody></table>`;
  } else h += `<p class="small" style="margin:0">${x.none_ioc}</p>`;
  const u = liveUrl(lastInput);
  if (u || r.website) {
    h += `<h4>${x.live}</h4><ul class="xlive">`;
    const w = r.website;
    if (w) {
      const st = w.status || {}, feeds = st.feeds || {};
      if (st.fetch && st.fetch !== "ok") h += `<li class="k-unknown">${x.fetch_fail.replace("{e}", esc(st.fetch))}</li>`;
      const ad = w.age_domain ? ` <code>${esc(defangUrl(w.age_domain))}</code>` : "";
      h += w.age_days == null ? `<li class="k-unknown">${x.age_unk}${ad}</li>` : `<li class="${w.age_days < 90 ? "k-warning" : "k-context"}">${x.age.replace("{n}", w.age_days)}${ad}</li>`;
      if (w.https != null) h += `<li class="${w.https ? "k-context" : "k-warning"}">${w.https ? x.https : x.nohttps}</li>`;
      if ((w.redirects || []).length) h += `<li class="k-context">${x.redir} <code>${esc(defangUrl(w.redirects[w.redirects.length - 1]))}</code></li>`;
      const listed = (w.feed_matches || []).map((m) => m.feed), names = Object.keys(feeds);
      const ok = names.filter((n) => /^ok/.test(feeds[n]) && !listed.includes(n)), bad = names.filter((n) => feeds[n] === "failed" || /failed/.test(feeds[n]));
      for (const f of listed) h += `<li class="k-official_match">${x.listed.replace("{f}", esc(f))}</li>`;
      if (ok.length) h += `<li class="k-positive">${x.clean.replace("{f}", esc(ok.join(", ")))}</li>`;
      if (bad.length) h += `<li class="k-unknown">${x.failed.replace("{f}", esc(bad.join(", ")))}</li>`;
    } else if (live.pending === u) h += `<li class="k-context xwait">${x.checking}</li>`;
    else if (live.off || !/^https?:$/.test(location.protocol)) h += `<li class="k-unknown">${x.off}</li>`;
    h += `</ul>`;
  }
  h += `<div class="xacts"><button type="button" class="btn ghost" id="copyIoc">${x.copy}</button><span class="small">${x.engine}: ${esc(r.rules_version || CONFIG.rulesVersion)} · ${esc(r.engine_version)}</span></div></div></details>`;
  return h;
}
const defangUrl = (s) => E.defang ? E.defang(s) : s;

function iocText(r) {
  const x = XP[lang], th = r.threat, L = (grp, k) => (TL[grp][k] || {})[lang] || k;
  const lines = [x.rep_t, `${x.type}: ${th.primary ? L("threat", th.primary) : x.none_type}`, `${x.sev}: ${r.score}/100 (${T[lang].cats[r.category]})`];
  if (th.vectors.length) lines.push(`${x.vec}: ${th.vectors.map((v) => L("vector", v)).join(", ")}`);
  if (th.tactics.length) lines.push(`${x.tac}: ${th.tactics.map((v) => L("tactic", v)).join(", ")}`);
  if (th.indicators.length) { lines.push(`${x.ioc}:`); for (const i of th.indicators) lines.push(`  ${L("indicator", i.type)}: ${i.defanged}${i.note ? " (" + (x.notes[i.note] || i.note) + ")" : ""}`); }
  for (const e of r.evidence.filter((e) => e.kind === "warning" || e.kind === "official_match")) lines.push(`  - ${e.label[lang]}`);
  lines.push(`${x.rep_checked}: ${new Date().toLocaleString()} · ${r.rules_version || CONFIG.rulesVersion} · ${r.engine_version}`);
  return lines.join("\n");
}

$("report").addEventListener("toggle", (e) => { if (e.target && e.target.id === "xp") xpOpen = e.target.open; }, true);
$("report").addEventListener("click", async (e) => {
  const b = e.target.closest("#copyIoc");
  if (!b || !last) return;
  try { await navigator.clipboard.writeText(iocText(last)); b.textContent = XP[lang].copied; setTimeout(() => { b.textContent = XP[lang].copy; }, 1800); } catch (err) { /* clipboard blocked */ }
});

// --- QR codes: the phone's own barcode reader when it has one (Chrome on Android), else jsQR loaded on demand
let jsqrLoading = null;
function loadJsQR() {
  if (window.jsQR) return Promise.resolve(window.jsQR);
  jsqrLoading = jsqrLoading || new Promise((ok, fail) => { const s = document.createElement("script"); s.src = "vendor/jsqr.min.js"; s.onload = () => ok(window.jsQR); s.onerror = fail; document.head.appendChild(s); });
  return jsqrLoading;
}
async function decodeQR(blob) {
  let bmp;
  try { bmp = await createImageBitmap(blob); } catch (e) { throw new Error("image"); }
  if ("BarcodeDetector" in window) {
    try {
      const formats = await BarcodeDetector.getSupportedFormats();
      if (formats.includes("qr_code")) { const found = await new BarcodeDetector({ formats: ["qr_code"] }).detect(bmp); if (found.length) return found[0].rawValue; }
    } catch (e) { /* fall back to jsQR */ }
  }
  const jsQR = await loadJsQR();
  for (const max of [1200, 700]) {
    const k = Math.min(1, max / Math.max(bmp.width, bmp.height)), w = Math.max(1, Math.round(bmp.width * k)), h = Math.max(1, Math.round(bmp.height * k));
    const cv = document.createElement("canvas"); cv.width = w; cv.height = h;
    const ctx = cv.getContext("2d", { willReadFrequently: true }); ctx.drawImage(bmp, 0, 0, w, h);
    const res = jsQR(ctx.getImageData(0, 0, w, h).data, w, h, { inversionAttempts: "attemptBoth" });
    if (res && res.data) return res.data;
  }
  return null;
}
async function scanFile(file) {
  if (!file) return;
  $("formErr").textContent = XP[lang].qr_reading;
  try {
    const data = await decodeQR(file);
    if (!data) { $("formErr").textContent = XP[lang].qr_none; return; }
    setMode("offer");
    ["upi", "url", "app", "pub", "adv"].forEach((id) => { $(id).value = ""; });
    if (/^https?:\/\//i.test(data.trim()) && !/\s/.test(data.trim())) { $("text").value = data.trim(); }
    else $("text").value = data.trim().slice(0, 5000);
    qrText = $("text").value;
    $("formErr").textContent = "";
    checks = {}; run(); $("report").scrollIntoView({ behavior: "smooth", block: "nearest" });
  } catch (e) { $("formErr").textContent = XP[lang].qr_err; }
}
$("qrBtn").addEventListener("click", () => $("qrFile").click());
$("qrFile").addEventListener("change", (e) => { scanFile(e.target.files[0]); e.target.value = ""; });
// Read-only handle for testing and for anyone inspecting a result in the browser console.
window.InvestGuard = Object.freeze({ report: () => last, rulesVersion: CONFIG.rulesVersion });
