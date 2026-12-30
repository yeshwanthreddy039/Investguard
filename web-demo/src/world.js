// ---------------- 3D world ----------------
const MODS = ["message", "payment", "registry", "website", "app", "call"];
const SCENE_SAMPLES = { scam: SAMPLES.scam_en, genuine: SAMPLES.genuine };
const SC = {
  en: { ph_in: "Incoming call", ph_cnap: "Name from your network (CNAP)", tag_a: "Says: your bank", tag_b: "Not a 1600 number", tag_c: "Asks for your OTP", tag_d: "Indian mobile · city unknown", see3d: "See this check in 3D", you_msg: "Your message", you_call: "Your call" },
  hi: { ph_in: "आने वाली कॉल", ph_cnap: "आपके नेटवर्क से दिखा नाम (CNAP)", tag_a: "कहता है: आपका बैंक", tag_b: "1600 नंबर नहीं", tag_c: "आपका OTP मांगता है", tag_d: "भारतीय मोबाइल · शहर पता नहीं", see3d: "इस जाँच को 3D में देखें", you_msg: "आपका संदेश", you_call: "आपकी कॉल" },
  te: { ph_in: "ఇన్‌కమింగ్ కాల్", ph_cnap: "మీ నెట్‌వర్క్ చూపిన పేరు (CNAP)", tag_a: "చెబుతున్నది: మీ బ్యాంక్", tag_b: "1600 నంబర్ కాదు", tag_c: "మీ OTP అడుగుతున్నాడు", tag_d: "భారతీయ మొబైల్ · ఊరు తెలియదు", see3d: "ఈ తనిఖీని 3Dలో చూడండి", you_msg: "మీ మెసేజ్", you_call: "మీ కాల్" }
};
const BK = {
  en: { st: ["Input", "Extract", "Checks", "Official lists", "Verify", "Risk engine"], never: "PIN, OTP and passwords are never asked for", nothing: "Nothing to extract", link: "Link", claim: "Claims", number: "Number", cnap: "Name shown", saved: "Saved number", says: "says:", no_warn: "No warning signs found", no_list: "No match in the RBI and NSE lists loaded", server: "Domain age and Google Safe Browsing run on the server", none_left: "Nothing left to confirm", score: "Score", no_points: "No points added", floor: "Official-list match: the score starts at 75", claims: { bank: "bank", broker: "broker", regulator: "SEBI or RBI", police: "police", company: "company", known: "someone you know" } },
  hi: { st: ["इनपुट", "पहचान", "जाँच नियम", "आधिकारिक सूचियाँ", "पुष्टि", "जोखिम इंजन"], never: "PIN, OTP और पासवर्ड कभी नहीं मांगे जाते", nothing: "पहचानने को कुछ नहीं", link: "लिंक", claim: "दावा", number: "नंबर", cnap: "दिखा नाम", saved: "सेव नंबर", says: "कहता है:", no_warn: "कोई चेतावनी संकेत नहीं मिला", no_list: "लोड की गई आरबीआई और एनएसई सूचियों में कोई मिलान नहीं", server: "डोमेन की उम्र और गूगल सेफ़ ब्राउज़िंग सर्वर पर चलते हैं", none_left: "पुष्टि के लिए कुछ बाकी नहीं", score: "स्कोर", no_points: "कोई अंक नहीं जुड़े", floor: "आधिकारिक सूची में मिलान: स्कोर 75 से शुरू होता है", claims: { bank: "बैंक", broker: "ब्रोकर", regulator: "सेबी या आरबीआई", police: "पुलिस", company: "कंपनी", known: "कोई जानकार" } },
  te: { st: ["ఇన్‌పుట్", "గుర్తింపు", "తనిఖీ నియమాలు", "అధికారిక జాబితాలు", "ధృవీకరణ", "రిస్క్ ఇంజిన్"], never: "PIN, OTP, పాస్‌వర్డ్‌లు ఎప్పుడూ అడగరు", nothing: "గుర్తించడానికి ఏమీ లేదు", link: "లింక్", claim: "చెప్పుకున్నది", number: "నంబర్", cnap: "కనిపించిన పేరు", saved: "సేవ్ చేసిన నంబర్", says: "చెబుతున్నది:", no_warn: "హెచ్చరిక సంకేతాలు ఏమీ కనిపించలేదు", no_list: "లోడ్ చేసిన RBI, NSE జాబితాల్లో సరిపోలిక లేదు", server: "డొమైన్ వయసు, గూగుల్ సేఫ్ బ్రౌజింగ్ సర్వర్‌లో నడుస్తాయి", none_left: "నిర్ధారించాల్సింది ఏమీ లేదు", score: "స్కోర్", no_points: "పాయింట్లు ఏమీ కలవలేదు", floor: "అధికారిక జాబితాలో సరిపోలిక: స్కోర్ 75 నుంచి మొదలవుతుంది", claims: { bank: "బ్యాంక్", broker: "బ్రోకర్", regulator: "సెబీ లేదా RBI", police: "పోలీస్", company: "కంపెనీ", known: "తెలిసిన వ్యక్తి" } }
};
const callInput = (c) => ({ text: "", phone_number: c.num, cnap_name: c.cnap || null, claimed_identity: c.claim, call_text: c.text, saved_number: c.saved || null });
const FLOWS = {
  message: () => ({ text: SAMPLES.scam_en.text }),
  payment: () => ({ text: "SEBI registered advisor. Pay the Rs 4,999 joining fee to rajesh.k@okaxis today.", upi_id: "rajesh.k@okaxis" }),
  website: () => ({ text: "Install the official trading app: https://zer0dha-pro.top/ZerodhaPro.apk", url: "https://zer0dha-pro.top/ZerodhaPro.apk" }),
  call: () => callInput(CALL_SAMPLES.bank),
  known: () => callInput(CALL_SAMPLES.known)
};
let currentSample = "message", pinned = null;
const cut = (t, n) => { t = String(t || "").replace(/\s+/g, " ").trim(); return t.length > n ? t.slice(0, n - 1) + "…" : t; };
function stageData(inp, r) {
  const B = BK[lang], ev = r.evidence, L = (e) => e.label[lang] + (e.weight ? ` (${e.weight > 0 ? "+" : ""}${e.weight})` : "");
  const raw = inp.phone_number
    ? [inp.phone_number, inp.claimed_identity && inp.claimed_identity !== "unknown" ? `${B.says} ${B.claims[inp.claimed_identity]}` : ""].filter(Boolean).join(" · ")
    : [inp.text, inp.upi_id, inp.url, inp.app_name, inp.advisor_name].filter((x, i, arr) => x && String(x).trim() && !arr.some((y, j) => j !== i && y && y !== x && String(y).includes(x))).join(" · ");
  const ents = E.extract([inp.text, inp.call_text].filter(Boolean).join("\n")), found = [], o = r.phone_origin;
  if (o) found.push(`${B.number}: ${CALL_T[lang].kinds[o.kind]}${o.kind === "international" && o.country ? " · " + o.country : ""}${o.region ? " · " + o.region : ""}`);
  if (inp.cnap_name) found.push(`${B.cnap}: ${inp.cnap_name}`);
  if (inp.saved_number) found.push(`${B.saved}: ${inp.saved_number}`);
  new Set([...ents.upi_ids.map((u) => u.text), inp.upi_id].filter(Boolean)).forEach((u) => found.push("UPI: " + u));
  new Set([...ents.urls.map((u) => u.text), inp.url].filter(Boolean)).forEach((u) => found.push(`${B.link}: ${u}`));
  ents.sebi_claims.forEach((c) => found.push(`${B.claim}: “${c.text}”`));
  const warn = ev.filter((e) => e.module !== "registry" && (e.kind === "warning" || e.kind === "positive")).sort((a, b) => b.weight - a.weight);
  const off = ev.filter((e) => e.kind === "official_match");
  const ver = r.next_steps.filter((x) => x.code === "CALL_KNOWN_BACK" || x.code === "HANG_UP_CALL_BACK").map((x) => x.text[lang])
    .concat(ev.filter((e) => e.kind === "unknown" || ["KNOWN_CALL_BACK", "KNOWN_CONTACT_MATCH", "OFFICIAL_CLAIM_VERIFY", "NAME_NOT_LOOKED_UP"].includes(e.code)).map((e) => e.label[lang]));
  if (inp.url || ents.urls.length) ver.push(B.server);
  const tot = Object.entries(r.module_totals || {}).filter(([, v]) => v).map(([m, v]) => `${T[lang].mods[m] || m} ${v}`);
  return [
    { state: "ok", lines: [cut(raw, 90) || "–", B.never] },
    { state: "ok", lines: found.length ? found : [B.nothing] },
    { state: warn.some((e) => e.kind === "warning") ? "warn" : "ok", lines: warn.length ? warn.map(L) : [B.no_warn] },
    { state: off.length ? "warn" : "ok", lines: off.length ? off.map((e) => e.label[lang]) : [B.no_list] },
    { state: ev.some((e) => e.kind === "unknown") ? "idle" : "ok", lines: ver.length ? ver : [B.none_left] },
    { state: r.category === "low" ? "ok" : "warn", lines: [`${B.score}: ${r.score}/100 · ${T[lang].cats[r.category]}`, tot.length ? tot.join(" + ") : B.no_points].concat(off.length ? [B.floor] : []) }
  ];
}
function sceneSample(key) {
  if (!FLOWS[key] && !(key === "custom" && customInfo)) key = "message";
  currentSample = key; pinned = null;
  document.querySelectorAll("[data-flow]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.flow === key)));
  const inp = key === "custom" ? customInfo.inp : FLOWS[key](), r = key === "custom" ? customInfo.r : E.analyze(inp), st = stageData(inp, r);
  $("stages").innerHTML = st.map((x, i) => `<li class="stg ${x.state}"><button type="button" data-stage="${i}" aria-pressed="false"><i></i><b>${esc(BK[lang].st[i])}</b><span>${esc(x.lines[0])}</span></button></li>`).join("");
  $("dialScore").textContent = r.score;
  $("dialScore").style.color = `var(--c-${r.category})`;
  $("dialCat").textContent = T[lang].cats[r.category];
  lastStages = st; calloutFor = -1;
  const info = { stages: st, score: r.score, category: r.category, outcome: r.category === "low" ? "pass" : r.category === "caution" ? "hold" : "block" };
  if (world) world.setSample(info);
}
let calloutFor = -1;
function calloutHook(i, x, y, k) {
  const el = $("callout");
  if (i < 0 || !k || k < 0.03) { el.hidden = true; return; }
  if (calloutFor !== i) {
    calloutFor = i; const st = lastStages[i];
    el.className = "callout " + st.state;
    el.innerHTML = `<b>${esc(BK[lang].st[i])}</b><ul>${st.lines.slice(0, 4).map((l) => `<li>${esc(l)}</li>`).join("")}</ul>`;
  }
  const hero = $("top").getBoundingClientRect();
  if (y < hero.top + 40 || y > hero.bottom - 10) { el.hidden = true; return; }
  el.hidden = false;
  const w = el.offsetWidth, h = el.offsetHeight;
  const minX = innerWidth >= 900 ? document.querySelector(".hero .wrap > div").getBoundingClientRect().right + 20 : 12;
  const left = Math.max(minX, Math.min(innerWidth - w - 12, x - w / 2)), top = Math.max(8, y - hero.top - h - 18);
  el.style.transform = `translate(${Math.round(left - hero.left)}px,${Math.round(top)}px)`;
  el.style.opacity = Math.min(1, k * 1.4);
  el.style.setProperty("--ax", `${Math.round(Math.max(18, Math.min(w - 18, x - left)))}px`);
}
let lastStages = [];
function stageHook(i) { document.querySelectorAll(".stg").forEach((li, k) => li.classList.toggle("on", k === i)); }
document.querySelectorAll("[data-flow]").forEach((b) => b.addEventListener("click", () => sceneSample(b.dataset.flow)));
$("stages").addEventListener("click", (e) => {
  const b = e.target.closest("[data-stage]"); if (!b) return;
  const i = +b.dataset.stage; pinned = pinned === i ? null : i;
  document.querySelectorAll("[data-stage]").forEach((x) => x.setAttribute("aria-pressed", String(+x.dataset.stage === pinned)));
  if (world) world.pin(pinned); else stageHook(pinned);
});
function showSaved() { $("savedRow").hidden = $("claim").value !== "known"; }
$("claim").addEventListener("change", showSaved); showSaved();

const FONT = '"Noto Sans","Noto Sans Telugu","Noto Sans Devanagari",system-ui,sans-serif';
function rrPath(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
function wrapLines(g, text, maxW) {
  const out = []; let line = "";
  for (const w of text.split(/\s+/)) { const t = line ? line + " " + w : w; if (g.measureText(t).width > maxW && line) { out.push(line); line = w; } else line = t; }
  if (line) out.push(line); return out;
}
function canvasTex(w, h, draw, mip) {
  const c = document.createElement("canvas"); c.width = w; c.height = h;
  draw(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); t.anisotropy = 4;
  if (!mip) { t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; }
  return t;
}
const mat = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.55, metalness: 0.05, ...o });
function rrShape(w, h, r) {
  const s = new THREE.Shape(), x = -w / 2, y = -h / 2;
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r); s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y); return s;
}
function slab(w, h, d, r, m) {
  const g = new THREE.ExtrudeGeometry(rrShape(w, h, r), { depth: d, bevelEnabled: true, bevelThickness: Math.min(0.03, d / 3), bevelSize: Math.min(0.03, r / 2), bevelSegments: 2, curveSegments: 10 });
  g.center(); return new THREE.Mesh(g, m);
}
function face(w, h, t) { return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true })); }
function swapMap(m, t) { if (m.material.map) m.material.map.dispose(); m.material.map = t; m.material.needsUpdate = true; }
function bars(g, w, h, rows, bg) {
  g.fillStyle = bg || "#ffffff"; rrPath(g, 0, 0, w, h, 26); g.fill();
  rows.forEach(([c, x, y, bw, bh]) => { g.fillStyle = c; rrPath(g, x * w, y * h, bw * w, bh * h, Math.min(bh * h, bw * w) / 2); g.fill(); });
}

function makeWorld() {
  if (!window.THREE) throw new Error("three.js not loaded");
  const canvas = $("world");
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const scene = new THREE.Scene();
  scene.fog = new THREE.Fog(0x0F5260, 16, 42);
  const camera = new THREE.PerspectiveCamera(38, 1, 0.1, 160);
  scene.add(new THREE.HemisphereLight(0xE6F4F2, 0x0A2E35, 0.9));
  const sun = new THREE.DirectionalLight(0xffffff, 0.95); sun.position.set(-6, 10, 8); scene.add(sun);
  const rim = new THREE.DirectionalLight(0x9FDCD7, 0.5); rim.position.set(7, 4, -8); scene.add(rim);
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  const FLOOR = -1.25, WHITE = 0xf8fafc, STEEL = 0x1A5A64;
  const COL = { idle: 0x4F8A91, ok: 0x6EE7A0, warn: 0xff4b5a, dim: 0x24606A };

  // ground, shadows, dust
  const grid = canvasTex(256, 256, (g) => { g.fillStyle = "#0D4A54"; g.fillRect(0, 0, 256, 256); g.strokeStyle = "rgba(170,230,225,.16)"; g.lineWidth = 3; g.strokeRect(0, 0, 256, 256); }, true);
  grid.wrapS = grid.wrapT = THREE.RepeatWrapping; grid.repeat.set(90, 24);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(240, 64), new THREE.MeshLambertMaterial({ map: grid }));
  floor.rotation.x = -Math.PI / 2; floor.position.set(40, FLOOR, -10); scene.add(floor);
  const blobTex = canvasTex(128, 128, (g) => { const r = g.createRadialGradient(64, 64, 2, 64, 64, 62); r.addColorStop(0, "rgba(2,18,22,.6)"); r.addColorStop(1, "rgba(2,18,22,0)"); g.fillStyle = r; g.fillRect(0, 0, 128, 128); });
  function blob(w, d) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshBasicMaterial({ map: blobTex, transparent: true, depthWrite: false })); m.rotation.x = -Math.PI / 2; m.position.y = FLOOR + 0.01; return m; }
  const pts = new Float32Array(700 * 3);
  for (let i = 0; i < 700; i++) { pts[i * 3] = -20 + Math.random() * 125; pts[i * 3 + 1] = FLOOR + Math.random() * 9; pts[i * 3 + 2] = -18 + Math.random() * 24; }
  const pg = new THREE.BufferGeometry(); pg.setAttribute("position", new THREE.BufferAttribute(pts, 3));
  const dust = new THREE.Points(pg, new THREE.PointsMaterial({ color: 0xBFE8E4, size: 0.05, transparent: true, opacity: 0.6, depthWrite: false })); scene.add(dust);

  // labels
  function sprite(h) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ transparent: true, depthWrite: false })); s.userData.h = h; return s; }
  function setLabel(s, text, o = {}) {
    const fs = 44, pad = 26;
    const c = document.createElement("canvas"), g = c.getContext("2d");
    g.font = `600 ${fs}px ${FONT}`;
    const w = Math.ceil(g.measureText(text).width) + pad * 2, h = Math.round(fs * 1.75);
    c.width = w; c.height = h; g.font = `600 ${fs}px ${FONT}`;
    g.fillStyle = o.bg || "rgba(8,46,54,.92)"; rrPath(g, 0, 0, w, h, h / 2); g.fill();
    g.strokeStyle = o.border || "rgba(127,211,207,.55)"; g.lineWidth = 4; rrPath(g, 2, 2, w - 4, h - 4, h / 2 - 2); g.stroke();
    g.fillStyle = o.color || "#F1F8F7"; g.textBaseline = "middle"; g.fillText(text, pad, h / 2 + 2);
    const t = new THREE.CanvasTexture(c); t.generateMipmaps = false; t.minFilter = THREE.LinearFilter;
    if (s.material.map) s.material.map.dispose();
    s.material.map = t; s.material.needsUpdate = true; s.scale.set((s.userData.h * w) / h, s.userData.h, 1);
  }

  // ---- station 1: the scanner (hero) ----
  const scanner = new THREE.Group(); scene.add(scanner);
  const SK = 0.62; scanner.scale.setScalar(SK); scanner.position.set(0.8, FLOOR * (1 - SK), 0);
  const path = new THREE.CatmullRomCurve3([V(-6.4, 0.5, 4.4), V(-4.3, 0.58, 2.7), V(-2.2, 0.66, 1.0), V(-0.1, 0.72, -0.7), V(2.0, 0.78, -2.4), V(3.7, 0.84, -3.8)]);
  const COL2 = { ok: COL.ok, warn: COL.warn, idle: 0xF5C451 };
  const ICON_DRAW = [
    (g) => { g.beginPath(); g.moveTo(128, 30); g.lineTo(128, 118); g.moveTo(94, 86); g.lineTo(128, 120); g.lineTo(162, 86); g.moveTo(62, 116); g.lineTo(62, 160); g.lineTo(194, 160); g.lineTo(194, 116); g.stroke(); },
    (g) => { g.beginPath(); g.arc(112, 88, 44, 0, 7); g.stroke(); g.beginPath(); g.moveTo(144, 120); g.lineTo(188, 164); g.stroke(); },
    (g) => { [[52, 1], [100, 0], [148, 1]].forEach(([y, ok]) => { g.beginPath(); if (ok) { g.moveTo(52, y); g.lineTo(64, y + 12); g.lineTo(86, y - 12); } else { g.moveTo(56, y - 11); g.lineTo(80, y + 11); g.moveTo(80, y - 11); g.lineTo(56, y + 11); } g.stroke(); g.beginPath(); g.moveTo(112, y); g.lineTo(198, y); g.stroke(); }); },
    (g) => { g.strokeRect(72, 24, 112, 150); [60, 88, 116].forEach((y) => { g.beginPath(); g.moveTo(94, y); g.lineTo(162, y); g.stroke(); }); g.beginPath(); g.arc(166, 156, 20, 0, 7); g.stroke(); },
    (g) => { g.beginPath(); g.arc(96, 70, 28, 0, 7); g.stroke(); g.beginPath(); g.arc(96, 172, 58, Math.PI * 1.12, Math.PI * 1.88); g.stroke(); g.font = `700 96px ${FONT}`; g.fillText("?", 150, 134); },
    (g) => { g.beginPath(); g.arc(128, 142, 80, Math.PI, 0); g.stroke(); g.beginPath(); g.moveTo(128, 142); g.lineTo(178, 94); g.stroke(); g.beginPath(); g.arc(128, 142, 11, 0, 7); g.fill(); }
  ];
  const iconTex = (i) => canvasTex(256, 200, (g, w, h) => { g.fillStyle = "#0E4A55"; rrPath(g, 0, 0, w, h, 22); g.fill(); g.strokeStyle = g.fillStyle = "#D3ECEA"; g.lineWidth = 12; g.lineCap = "round"; g.lineJoin = "round"; ICON_DRAW[i](g); });
  const ST_T = [0.15, 0.28, 0.41, 0.54, 0.67, 0.8];
  scanner.add(new THREE.Mesh(new THREE.TubeGeometry(path, 160, 0.07, 10), new THREE.MeshStandardMaterial({ color: 0x2A9BA8, emissive: 0x12606A, emissiveIntensity: 0.7, roughness: 0.3 })));
  const stations = ST_T.map((t, i) => {
    const p = path.getPointAt(t), g = new THREE.Group(); g.position.copy(p); g.rotation.y = 0.2; scanner.add(g);
    g.add(slab(1.3, 1.0, 0.95, 0.14, mat(STEEL, { metalness: 0.4, roughness: 0.38 })));
    const front = face(1.02, 0.8, iconTex(i)); front.position.z = 0.51; g.add(front);
    const light = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.07, 0.85), new THREE.MeshBasicMaterial({ color: COL.dim })); light.position.y = 0.54; g.add(light);
    const len = p.y - 0.5 - FLOOR;
    [-0.44, 0.44].forEach((x) => { const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, len, 10), mat(0x124650)); leg.position.set(x, -0.5 - len / 2, 0); g.add(leg); });
    const label = sprite(0.32); label.position.y = 0.98; g.add(label);
    const sh = blob(2.0, 1.2); sh.position.x = p.x; sh.position.z = p.z; scanner.add(sh);
    return { g, light, label, t, p };
  });
  // shield, from the logo outline
  const S = 0.11, P = (x, y) => [(x - 12) * S, (12 - y) * S], shp = new THREE.Shape();
  shp.moveTo(...P(12, 2)); shp.lineTo(...P(20, 5)); shp.lineTo(...P(20, 11)); shp.bezierCurveTo(...P(20, 16), ...P(16.6, 20.4), ...P(12, 22));
  shp.bezierCurveTo(...P(7.4, 20.4), ...P(4, 16), ...P(4, 11)); shp.lineTo(...P(4, 5)); shp.lineTo(...P(12, 2));
  const sg = new THREE.ExtrudeGeometry(shp, { depth: 0.3, bevelEnabled: true, bevelThickness: 0.08, bevelSize: 0.08, bevelSegments: 3, curveSegments: 24 }); sg.center();
  const shield = new THREE.Group();
  shield.add(new THREE.Mesh(sg, mat(0x0B5F6E, { metalness: 0.35, roughness: 0.32 })));
  const tick = new THREE.CurvePath(); const a = V(...P(8, 12), 0.27), b = V(...P(11, 15), 0.27), c = V(...P(16.5, 8.5), 0.27);
  tick.add(new THREE.LineCurve3(a, b)); tick.add(new THREE.LineCurve3(b, c));
  const tickMat = mat(WHITE, { emissive: 0x000000, roughness: 0.3 });
  shield.add(new THREE.Mesh(new THREE.TubeGeometry(tick, 40, 0.1, 10), tickMat));
  const aura = new THREE.Mesh(new THREE.TorusGeometry(1.75, 0.05, 10, 90), new THREE.MeshBasicMaterial({ color: 0x2F7C86 })); aura.position.z = -0.3; shield.add(aura);
  shield.scale.setScalar(1.5); shield.position.set(4.5, 1.15, -4.9); shield.rotation.y = -0.6; scanner.add(shield);
  const plinth = new THREE.Mesh(new THREE.CylinderGeometry(1.45, 1.6, 0.3, 48), mat(0x124650, { metalness: 0.3 })); plinth.position.set(4.5, FLOOR + 0.15, -4.9); scanner.add(plinth);
  const ps = blob(4.2, 2.6); ps.position.set(4.6, FLOOR + 0.01, -4.7); scanner.add(ps);
  // the data packet
  const packetMat = new THREE.MeshBasicMaterial({ color: 0xffffff });
  const packet = new THREE.Mesh(new THREE.SphereGeometry(0.17, 24, 16), packetMat); scanner.add(packet);
  const glowTex = canvasTex(128, 128, (g) => { const r = g.createRadialGradient(64, 64, 4, 64, 64, 62); r.addColorStop(0, "rgba(255,255,255,.95)"); r.addColorStop(0.35, "rgba(160,235,228,.45)"); r.addColorStop(1, "rgba(160,210,255,0)"); g.fillStyle = r; g.fillRect(0, 0, 128, 128); });
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); glow.scale.set(1.1, 1.1, 1); packet.add(glow);
  const packetShadow = blob(0.9, 0.5); scanner.add(packetShadow);
  const MOVE = 0.6, DWELL = 2.1, OUTRO = 2.8, CYC = ST_T.length * (MOVE + DWELL) + MOVE + OUTRO;
  const ease = (x) => x * x * (3 - 2 * x);
  function timeline(tm) {
    let x = tm % CYC, prev = 0.02;
    for (let i = 0; i < ST_T.length; i++) {
      if (x < MOVE) return { t: prev + (ST_T[i] - prev) * ease(x / MOVE), stage: -1 };
      x -= MOVE;
      if (x < DWELL) return { t: ST_T[i], stage: i, dwell: x / DWELL };
      x -= DWELL; prev = ST_T[i];
    }
    if (x < MOVE) return { t: prev + (0.985 - prev) * ease(x / MOVE), stage: -1 };
    return { t: 0.985, stage: 6, out: (x - MOVE) / OUTRO };
  }
  // score badge floating over the shield
  const OUT = { block: ["#c1121f", 0xff3b4e], hold: ["#a16207", 0xF5C451], pass: ["#1E7A3E", 0x6EE7A0] };
  const badge = sprite(1.25); badge.position.set(4.5, 3.75, -4.9); scanner.add(badge);
  const BADGE = { low: "#6EE7A0", caution: "#F5C451", high: "#FDA56B", very_high: "#FF8A93" };
  function badgeTexture(info) {
    const t = canvasTex(256, 256, (g, w, h) => {
      g.fillStyle = "rgba(8,46,54,.95)"; g.beginPath(); g.arc(128, 128, 120, 0, 7); g.fill();
      g.strokeStyle = BADGE[info.category]; g.lineWidth = 14; g.beginPath(); g.arc(128, 128, 110, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * Math.max(0.02, info.score / 100)); g.stroke();
      g.fillStyle = "#ffffff"; g.textAlign = "center"; g.font = `700 92px ${FONT}`; g.fillText(String(info.score), 128, 142);
      const word = T[lang].cats[info.category]; let fs = 26; g.font = `600 ${fs}px ${FONT}`;
      while (g.measureText(word).width > 170 && fs > 14) { fs -= 2; g.font = `600 ${fs}px ${FONT}`; }
      g.fillStyle = BADGE[info.category]; g.fillText(word, 128, 186);
    });
    return t;
  }
  const BADGE_HEX = { low: 0x6EE7A0, caution: 0xF5C451, high: 0xFDA56B, very_high: 0xFF8A93 };
  let lastStage = -2;
  function heroFrame(tm, still, pin) {
    const tl = pin != null ? { t: ST_T[pin], stage: pin, dwell: 0.5 } : still ? { t: ST_T[5], stage: 5, dwell: 0.5 } : timeline(tm);
    const p = path.getPointAt(Math.min(1, tl.t)), sts = info.stages || [];
    packet.position.copy(p); packet.scale.setScalar(1);
    stations.forEach((s, i) => {
      const done = sts[i] && tl.t >= s.t - 1e-4;
      s.light.material.color.setHex(done ? COL2[sts[i].state] : COL.dim);
      s.g.scale.setScalar(i === tl.stage && !still && pin == null ? 1 + Math.sin(tl.dwell * Math.PI) * 0.06 : 1);
    });
    let pc = 0xffffff;
    if (sts[2] && tl.t > ST_T[2] + 1e-4) pc = sts[2].state === "warn" ? 0xff8a95 : 0xA7F3C8;
    if (tl.stage === 6 || (tl.stage === 5 && tl.dwell > 0.4)) pc = BADGE_HEX[info.category];
    packetMat.color.setHex(pc); glow.material.color.setHex(pc);
    if (tl.stage >= 0 && tl.stage < 6 && sts[tl.stage] && station === "hero") {
      const v = new THREE.Vector3(); stations[tl.stage].g.getWorldPosition(v); v.y += 0.72 * SK; v.project(camera);
      calloutHook(tl.stage, (v.x + 1) / 2 * W, (1 - v.y) / 2 * H, still || pin != null ? 1 : Math.min(1, tl.dwell * 7, (1 - tl.dwell) * 7));
    } else calloutHook(-1);
    let flash = 0;
    aura.material.color.setHex(0x2F7C86); aura.scale.setScalar(1); tickMat.emissiveIntensity = 0;
    if (tl.stage === 6) {
      const k = tl.out; flash = Math.sin(Math.min(1, k * 2.2) * Math.PI);
      if (info.outcome === "block") { const f = Math.min(1, Math.max(0, k - 0.1) / 0.5); packet.position.y = p.y - (p.y - FLOOR - 0.17) * f * f; packet.position.x += f * 0.5; }
      else if (info.outcome === "hold") packet.position.y += Math.sin(k * Math.PI * 6) * 0.1;
      else packet.scale.setScalar(Math.max(0.001, 1 - k * 1.6));
      aura.material.color.setHex(flash > 0.03 ? OUT[info.outcome][1] : 0x2F7C86); aura.scale.setScalar(1 + flash * 0.14);
      tickMat.emissive.setHex(info.outcome === "pass" ? 0x34C77B : 0x000000); tickMat.emissiveIntensity = flash * 0.9;
    }
    badge.scale.set(1.25 * (1 + flash * 0.15), 1.25 * (1 + flash * 0.15), 1);
    packetShadow.position.set(packet.position.x, FLOOR + 0.012, packet.position.z);
    packetShadow.scale.setScalar(Math.max(0.3, 1.1 - (packet.position.y - FLOOR) * 0.25) * packet.scale.x);
    if (tl.stage !== lastStage) { lastStage = tl.stage; stageHook(tl.stage); }
  }

  // ---- station 2: the six checks ----
  const tint = (c, rows, bg) => canvasTex(512, 512 * c, (g, w, h) => bars(g, w, h, rows, bg));
  const ICONS = [
    () => { // message bubble
      const g = new THREE.Group(), m = mat(WHITE, { roughness: 0.4 });
      g.add(slab(1.15, 0.74, 0.1, 0.2, m));
      const tail = new THREE.Shape(); tail.moveTo(-0.34, -0.3); tail.lineTo(-0.52, -0.62); tail.lineTo(-0.08, -0.34);
      const tg = new THREE.ExtrudeGeometry(tail, { depth: 0.1, bevelEnabled: false }); tg.translate(0, 0, -0.05); g.add(new THREE.Mesh(tg, m));
      const f = face(1.05, 0.64, tint(0.61, [["#0B5F6E", 0.08, 0.18, 0.55, 0.13], ["#c1121f", 0.08, 0.43, 0.38, 0.13], ["#A7B8BA", 0.08, 0.68, 0.72, 0.13]])); f.position.z = 0.085; g.add(f);
      return g;
    },
    () => { // coin with the rupee sign
      const top = canvasTex(256, 256, (g) => { g.fillStyle = "#EEF2F1"; g.fillRect(0, 0, 256, 256); g.strokeStyle = "#A7B8BA"; g.lineWidth = 10; g.beginPath(); g.arc(128, 128, 104, 0, 7); g.stroke(); g.fillStyle = "#0B5F6E"; g.font = `700 140px ${FONT}`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("₹", 128, 138); });
      const coin = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.14, 56), mat(0xCAD6D5, { metalness: 0.6, roughness: 0.3 }));
      coin.rotation.x = Math.PI / 2; const g = new THREE.Group(); g.add(coin);
      [1, -1].forEach((sd) => { const f = new THREE.Mesh(new THREE.CircleGeometry(0.53, 56), new THREE.MeshStandardMaterial({ map: top, roughness: 0.4, metalness: 0.2 })); f.position.z = 0.071 * sd; if (sd < 0) f.rotation.y = Math.PI; g.add(f); });
      return g;
    },
    () => { // official list, two sheets
      const g = new THREE.Group(), back = slab(0.8, 1.05, 0.04, 0.05, mat(0xDCE5E4)); back.position.set(0.12, 0.08, -0.1); g.add(back);
      g.add(slab(0.8, 1.05, 0.04, 0.05, mat(WHITE)));
      const f = face(0.76, 1.0, canvasTex(380, 500, (c, w, h) => { bars(c, w, h, [["#0B5F6E", 0.1, 0.08, 0.6, 0.06], ["#A7B8BA", 0.1, 0.24, 0.8, 0.04], ["#A7B8BA", 0.1, 0.34, 0.7, 0.04], ["#c1121f", 0.1, 0.44, 0.8, 0.04], ["#A7B8BA", 0.1, 0.54, 0.65, 0.04], ["#A7B8BA", 0.1, 0.64, 0.75, 0.04]]); c.strokeStyle = "#c1121f"; c.lineWidth = 9; c.beginPath(); c.arc(w * 0.72, h * 0.84, 42, 0, 7); c.stroke(); }));
      f.position.z = 0.036; g.add(f); return g;
    },
    () => { // browser window with a lookalike address
      const g = new THREE.Group(); g.add(slab(1.3, 0.88, 0.07, 0.08, mat(WHITE)));
      const f = face(1.24, 0.82, canvasTex(620, 410, (c, w, h) => {
        bars(c, w, h, [["#DCE5E4", 0, 0, 1, 0.2], ["#A7B8BA", 0.06, 0.32, 0.5, 0.08], ["#A7B8BA", 0.06, 0.48, 0.86, 0.06], ["#A7B8BA", 0.06, 0.6, 0.7, 0.06], ["#0B5F6E", 0.06, 0.76, 0.3, 0.1]]);
        ["#c1121f", "#a16207", "#0f766e"].forEach((col, i) => { c.fillStyle = col; c.beginPath(); c.arc(30 + i * 30, 41, 9, 0, 7); c.fill(); });
        c.fillStyle = "#ffffff"; rrPath(c, 130, 20, 440, 42, 21); c.fill(); c.fillStyle = "#c1121f"; c.font = `700 26px ${FONT}`; c.fillText("zer0dha-pro.top", 150, 50);
      }));
      f.position.z = 0.067; g.add(f); return g;
    },
    () => { // phone with an APK icon
      const g = new THREE.Group(); g.add(slab(0.62, 1.22, 0.09, 0.12, mat(0x1a1f29, { metalness: 0.5, roughness: 0.35 })));
      const cols = ["#2A9BA8", "#1E7A3E", "#a16207", "#6b7a90", "#c1121f", "#2A9BA8", "#6b7a90", "#1E7A3E", "#2A9BA8"];
      const f = face(0.54, 1.12, canvasTex(270, 560, (c, w, h) => {
        c.fillStyle = "#0E1C20"; rrPath(c, 0, 0, w, h, 30); c.fill();
        cols.forEach((col, i) => { const x = 28 + (i % 3) * 78, y = 90 + Math.floor(i / 3) * 96; c.fillStyle = col; rrPath(c, x, y, 58, 58, 14); c.fill(); });
        c.fillStyle = "#fff"; c.font = `700 19px ${FONT}`; c.textAlign = "center"; c.fillText("APK", 28 + 78 + 29, 90 + 96 + 36);
      }));
      f.position.z = 0.08; g.add(f); return g;
    },
    () => { // handset with ring waves
      const g = new THREE.Group(), hs = new THREE.Group(), m = mat(0x1a1f29, { metalness: 0.45, roughness: 0.35 });
      hs.rotation.z = 0.55; hs.position.set(-0.1, -0.1, 0); g.add(hs);
      hs.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(V(-0.5, -0.22, 0), V(0, 0.4, 0), V(0.5, -0.22, 0)), 28, 0.1, 12), m));
      [-1, 1].forEach((s) => { const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.15, 0.2, 24), m); cup.position.set(0.5 * s, -0.3, 0); cup.rotation.z = s * 0.45; hs.add(cup); });
      [0.55, 0.78].forEach((r) => { const w = new THREE.Mesh(new THREE.TorusGeometry(r, 0.03, 6, 32, 1.3), new THREE.MeshBasicMaterial({ color: COL.warn })); w.rotation.z = Math.PI / 2 - 1.1; w.position.set(0.15, 0.15, 0); g.add(w); });
      return g;
    }
  ];
  const BOARDS = [
    [["“Guaranteed 5% daily returns”", "bad"], ["“Last chance, join VIP group”", "bad"]],
    [["abc.brk@validhdfc", "ok"], ["rajesh.k@okaxis", "bad"]],
    [["RBI Alert List", null], ["NSE investor cautions", null]],
    [["zerodha.com", "ok"], ["zer0dha-pro.top", "bad"]],
    [["Play Store: official publisher", "ok"], ["ZerodhaPro.apk", "bad"]],
    [["1600 123 456 · bank", "ok"], ["98765 43210 · “bank”", "bad"]]
  ];
  function mark(g, x, y, kind) {
    g.lineWidth = 7; g.lineCap = "round"; g.strokeStyle = kind === "ok" ? "#6EE7A0" : "#FF8A93";
    g.beginPath(); g.arc(x, y, 19, 0, 7); g.stroke(); g.beginPath();
    if (kind === "ok") { g.moveTo(x - 9, y + 1); g.lineTo(x - 2, y + 8); g.lineTo(x + 10, y - 7); }
    else { g.moveTo(x - 7, y - 7); g.lineTo(x + 7, y + 7); g.moveTo(x + 7, y - 7); g.lineTo(x - 7, y + 7); }
    g.stroke();
  }
  const boardTex = (rows) => canvasTex(720, 300, (g, w, h) => {
    g.fillStyle = "rgba(8,46,54,.9)"; rrPath(g, 4, 4, w - 8, h - 8, 28); g.fill();
    g.strokeStyle = "rgba(127,211,207,.5)"; g.lineWidth = 4; rrPath(g, 4, 4, w - 8, h - 8, 28); g.stroke();
    rows.forEach(([text, kind], i) => {
      const y = 108 + i * 96; g.font = `600 40px ${FONT}`;
      g.fillStyle = kind === "bad" ? "#ffc2c7" : kind === "ok" ? "#C7F7DA" : "#F1F8F7";
      g.fillText(text, kind ? 96 : 48, y + 14); if (kind) mark(g, 58, y, kind);
    });
  });
  const checks = new THREE.Group(); checks.position.x = 40; scene.add(checks);
  const peds = MODS.map((m, i) => {
    const x = (i - 2.5) * 2.7, z = -Math.abs(i - 2.5) * 0.35;
    const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = -x * 0.04;
    const base = new THREE.Mesh(new THREE.CylinderGeometry(0.64, 0.72, 0.5, 40), mat(0x124650, { metalness: 0.3, roughness: 0.45 })); base.position.y = FLOOR + 0.25;
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.66, 0.035, 8, 48), new THREE.MeshBasicMaterial({ color: COL.dim })); ring.rotation.x = Math.PI / 2; ring.position.y = FLOOR + 0.5;
    const icon = ICONS[i](); icon.position.y = 0.25;
    const label = sprite(0.32); label.position.y = 1.62;
    const board = face(2.35, 0.98, boardTex(BOARDS[i])); board.position.set(0, 2.55, -1.7); board.rotation.x = -0.06;
    g.add(base, ring, icon, label, board, blob(1.7, 1.1)); checks.add(g);
    return { g, ring, icon, label, board, x, z };
  });

  // ---- station 3: the unknown call ----
  const callG = new THREE.Group(); callG.position.x = 80; scene.add(callG);
  const phone = new THREE.Group(); phone.position.set(0, 0.5, 0); callG.add(phone);
  phone.add(slab(1.6, 3.2, 0.12, 0.26, mat(0x1a1f29, { metalness: 0.55, roughness: 0.3 })));
  const screen = face(1.46, 3.04, null); screen.position.z = 0.1; phone.add(screen);
  const waves = [0, 1, 2].map(() => { const w = new THREE.Mesh(new THREE.TorusGeometry(1, 0.025, 8, 90), new THREE.MeshBasicMaterial({ color: 0x9FDCD7, transparent: true, depthWrite: false })); w.position.z = -0.2; phone.add(w); return w; });
  const ph = blob(2.6, 1.3); ph.position.set(0, FLOOR + 0.01, 0.2); callG.add(ph);
  const TAGS = [["tag_a", -1, 1.75, true], ["tag_b", 1, 1.05, true], ["tag_c", -1, 0.1, true], ["tag_d", 1, -0.7, false]];
  const tags = TAGS.map(([, side, y]) => { const s = sprite(0.27); s.position.set(side, y, 0.75); callG.add(s); return s; });
  function phoneTex() {
    const s = SC[lang];
    return canvasTex(600, 1250, (g, w, h) => {
      const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#1F3A40"); gr.addColorStop(1, "#0E1C20");
      g.fillStyle = gr; rrPath(g, 0, 0, w, h, 70); g.fill();
      g.textAlign = "center"; g.fillStyle = "#CFE3E3"; g.font = `500 36px ${FONT}`; g.fillText(s.ph_in, w / 2, 170);
      g.fillStyle = "#355A61"; g.beginPath(); g.arc(w / 2, 360, 112, 0, 7); g.fill();
      g.fillStyle = "#e2e8f0"; g.font = `700 82px ${FONT}`; g.fillText("RK", w / 2, 390);
      g.fillStyle = "#ffffff"; g.font = `700 58px ${FONT}`; g.fillText("Ramesh Kumar", w / 2, 575);
      g.fillStyle = "#CFE3E3"; g.font = `500 40px ${FONT}`; g.fillText("+91 98765 43210", w / 2, 640);
      g.fillStyle = "#A9C6C7"; g.font = `500 29px ${FONT}`; wrapLines(g, s.ph_cnap, w - 90).forEach((l, i) => g.fillText(l, w / 2, 705 + i * 40));
      [["#dc2626", w * 0.28, 2.36], ["#16a34a", w * 0.72, 0]].forEach(([col, x, rot]) => {
        g.fillStyle = col; g.beginPath(); g.arc(x, h - 210, 74, 0, 7); g.fill();
        g.save(); g.translate(x, h - 210); g.rotate(rot); g.strokeStyle = "#fff"; g.lineWidth = 16; g.lineCap = "round"; g.beginPath(); g.arc(0, 14, 30, Math.PI * 1.1, Math.PI * 1.9); g.stroke(); g.restore();
      });
    });
  }

  // ---- camera, layout, loop ----
  let W = 1, H = 1, last = performance.now(), time = 0, active = 0, info = { outcome: "block", stages: [], score: 0, category: "low" }, pinStage = null, need = true, drag = 0, station = "hero", vis = 1, first = true;
  const bands = [...document.querySelectorAll("[data-station]")], steps = [...document.querySelectorAll(".step")];
  const cur = { pos: V(0, 0, 0), look: V(0, 0, 0), ox: 0, oy: 0 };
  function target() {
    let pos, look;
    if (station === "checks") { const p = peds[active]; pos = V(40 + p.x * 0.85, 2.6, 10.6); look = V(40 + p.x, 0.75, -0.8); }
    else if (station === "call") { pos = V(80.5, 1.2, 11.2); look = V(80, 0.45, 0); }
    else { pos = V(1.2, 2.4, 11.6); look = V(0.9, 0.35, -1.0); }
    const wide = W >= 900, asp = W / H;
    let k = wide ? 1 : (asp < 1 ? 1 + (1 - asp) * 1.05 : 1.08) * (station === "call" ? 0.8 : station === "hero" ? 1.08 : 1);
    if (!wide && station === "hero") { look.x -= 0.35; pos.x -= 0.35; }
    if (wide && station === "hero") k = Math.max(1, (0.9 * H) / Math.max(320, W - 680));
    pos = look.clone().add(pos.sub(look).multiplyScalar(k));
    return { pos, look, ox: wide ? (station === "hero" ? -370 : -W * (station === "checks" ? 0.22 : 0.18)) : 0, oy: wide ? (station === "hero" ? -H * 0.04 : 0) : H * (station === "checks" ? 0.2 : 0.23) };
  }
  function pick() {
    let best = null, bv = 0;
    for (const b of bands) { const r = b.getBoundingClientRect(), v = Math.min(r.bottom, H) - Math.max(r.top, 0); if (v > bv) { bv = v; best = b; } }
    vis = bv; if (best && best.dataset.station !== station) { station = best.dataset.station; need = true; }
    if (station === "checks") {
      let bi = active, bd = 1e9;
      steps.forEach((s, i) => { const r = s.getBoundingClientRect(), d = Math.abs(r.top + r.height / 2 - H * 0.55); if (d < bd) { bd = d; bi = i; } });
      if (bi !== active) { active = bi; need = true; steps.forEach((s, i) => s.classList.toggle("on", i === bi)); }
    }
  }
  function resize() {
    W = canvas.clientWidth || innerWidth; H = canvas.clientHeight || innerHeight;
    renderer.setPixelRatio(Math.min(devicePixelRatio || 1, W < 700 ? 1.5 : 1.75));
    renderer.setSize(W, H, false); camera.aspect = W / H; camera.fov = W < 900 ? 46 : 38; camera.updateProjectionMatrix(); need = true;
  }
  function frame(now) {
    requestAnimationFrame(frame);
    const dt = Math.min(0.05, (now - last) / 1000); last = now;
    if (document.hidden) return;
    pick();
    if (vis <= 0 || (reduced && !need)) return;
    need = false;
    if (!reduced) time += dt;
    const tg = target(), f = first || reduced ? 1 : 1 - Math.exp(-dt * 3.2); first = false;
    cur.pos.lerp(tg.pos, f); cur.look.lerp(tg.look, f); cur.ox += (tg.ox - cur.ox) * f; cur.oy += (tg.oy - cur.oy) * f;
    camera.position.copy(cur.pos); camera.lookAt(cur.look); camera.setViewOffset(W, H, cur.ox, cur.oy, W, H);
    heroFrame(time, reduced, pinStage);
    scanner.rotation.y += (drag - scanner.rotation.y) * (reduced ? 1 : 0.12);
    peds.forEach((p, i) => {
      const on = i === active;
      p.icon.position.y += ((on ? 0.62 : 0.22) - p.icon.position.y) * (reduced ? 1 : 0.1);
      p.icon.rotation.y = on && !reduced ? Math.sin(time * 1.3) * 0.45 : p.icon.rotation.y * 0.9;
      p.ring.material.color.setHex(on ? 0x7FD3CF : COL.dim);
      p.label.material.opacity = on ? 1 : 0.6;
      p.board.material.opacity += ((on ? 1 : 0.28) - p.board.material.opacity) * (reduced ? 1 : 0.12);
    });
    phone.rotation.set(-0.04, -0.3 + (reduced ? 0 : Math.sin(time * 0.8) * 0.07), 0);
    waves.forEach((w, i) => { const q = reduced ? (i + 1) / 4 : (time * 0.45 + i / 3) % 1; w.scale.setScalar(1.4 + q * 1.7); w.material.opacity = (1 - q) * 0.7; });
    dust.position.y = reduced ? 0 : Math.sin(time * 0.25) * 0.3;
    renderer.render(scene, camera);
  }

  const hero = $("top"); let x0 = null, r0 = 0;
  hero.addEventListener("pointerdown", (e) => { if (e.target.closest("a,button,input,textarea,select,.live")) return; x0 = e.clientX; r0 = drag; hero.classList.add("dragging"); });
  addEventListener("pointermove", (e) => { if (x0 === null) return; drag = Math.max(-0.75, Math.min(0.75, r0 + (e.clientX - x0) / 260)); need = true; });
  const stop = () => { x0 = null; hero.classList.remove("dragging"); };
  addEventListener("pointerup", stop); addEventListener("pointercancel", stop);
  addEventListener("scroll", () => (need = true), { passive: true });
  const worldRO = new ResizeObserver(resize); worldRO.observe(canvas);
  resize();

  function relabel() {
    stations.forEach((st, i) => setLabel(st.label, BK[lang].st[i]));
    peds.forEach((p, i) => setLabel(p.label, T[lang].mods[MODS[i]]));
    tags.forEach((s, i) => { setLabel(s, SC[lang][TAGS[i][0]], TAGS[i][3] ? { border: "#FF8A93", color: "#ffd5d9", bg: "rgba(60,8,16,.94)" } : {}); s.position.x = TAGS[i][1] * (0.35 + s.scale.x / 2); });
    swapMap(screen, phoneTex());
    need = true;
  }
  function setSample(inf) {
    info = inf; time = 0; pinStage = null; lastStage = -2; calloutFor = -1;
    if (badge.material.map) badge.material.map.dispose(); badge.material.map = badgeTexture(info); badge.material.needsUpdate = true;
    need = true;
  }
  function pin(i) { pinStage = i; need = true; }
  if (document.fonts) document.fonts.ready.then(() => { relabel(); sceneSample(currentSample); });
  requestAnimationFrame(frame);
  return { relabel, setSample, pin };
}

$("report").addEventListener("click", (e) => { if (!e.target.closest("#see3d")) return; sceneSample("custom"); $("top").scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" }); });
const navLinks = [...document.querySelectorAll("nav a")];
const navSpy = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) navLinks.forEach((a) => a.getAttribute("href") === "#" + e.target.id ? a.setAttribute("aria-current", "true") : a.removeAttribute("aria-current")); }), { rootMargin: "-45% 0px -50% 0px" });
["top", "how", "call", "check", "new", "status"].forEach((id) => $(id) && navSpy.observe($(id)));

// The 3D film: chapters and captions in the page language
const CH = [0, 6, 13, 20, 27, 34, 41], FILM_END = 49;
const SV = {
  en: { ch: ["Across borders", "The hook", "Fake group", "Fake profits", "Money trail", "The trap", "Check first"], cap: [
    "Investment scams cross borders. The message can come from anywhere, to anyone.",
    "It starts with a message or an ad: guaranteed daily returns, no risk, a \"SEBI registered\" advisor.",
    "You are added to a \"VIP\" group. The members posting profits are fake accounts or paid helpers.",
    "A lookalike app shows your money growing fast. The balance is only a number on their screen.",
    "You pay by UPI to personal accounts. The money is quickly passed through other accounts and out of reach.",
    "When you try to withdraw, they ask for \"tax\" or a \"fee\" first. Then the app and the group disappear.",
    "Check before you pay. InvestGuard flags the warning signs. Lost money? Call 1930 or report at cybercrime.gov.in."], play: "Play the film", pause: "Pause the film", sOn: "Sound on", sOff: "Sound off" },
  hi: { ch: ["सीमाओं के पार", "चारा", "नकली ग्रुप", "नकली मुनाफ़ा", "पैसे का रास्ता", "फंदा", "पहले जाँचें"], cap: [
    "निवेश धोखाधड़ी सीमाओं के पार चलती है। संदेश कहीं से भी, किसी को भी आ सकता है।",
    "शुरुआत एक संदेश या विज्ञापन से होती है: रोज़ गारंटीड रिटर्न, कोई जोखिम नहीं, \"सेबी पंजीकृत\" सलाहकार।",
    "आपको एक \"VIP\" ग्रुप में जोड़ा जाता है। मुनाफ़ा दिखाने वाले सदस्य नकली खाते या पैसे लेकर काम करने वाले होते हैं।",
    "एक नकली ऐप आपका पैसा तेज़ी से बढ़ता दिखाता है। बैलेंस सिर्फ़ उनकी स्क्रीन पर एक संख्या है।",
    "आप UPI से निजी खातों में पैसे भेजते हैं। पैसा जल्दी से दूसरे खातों से होकर पहुँच से बाहर कर दिया जाता है।",
    "जब आप पैसे निकालना चाहते हैं, तो पहले \"टैक्स\" या \"फ़ीस\" मांगी जाती है। फिर ऐप और ग्रुप गायब हो जाते हैं।",
    "पैसे देने से पहले जाँचें। InvestGuard चेतावनी संकेत दिखाता है। पैसे गँवाए? 1930 पर कॉल करें या cybercrime.gov.in पर शिकायत करें।"], play: "फ़िल्म चलाएँ", pause: "फ़िल्म रोकें", sOn: "आवाज़ चालू करें", sOff: "आवाज़ बंद करें" },
  te: { ch: ["సరిహద్దుల దాటి", "ఎర", "నకిలీ గ్రూప్", "నకిలీ లాభాలు", "డబ్బు దారి", "ఉచ్చు", "ముందే తనిఖీ"], cap: [
    "పెట్టుబడి మోసాలు సరిహద్దులు దాటుతాయి. మెసేజ్ ఎక్కడి నుంచైనా, ఎవరికైనా రావచ్చు.",
    "ఒక మెసేజ్ లేదా ప్రకటనతో మొదలవుతుంది: రోజూ గ్యారంటీ లాభాలు, రిస్క్ లేదు, \"సెబీ రిజిస్టర్డ్\" సలహాదారు.",
    "మిమ్మల్ని ఒక \"VIP\" గ్రూప్‌లో చేరుస్తారు. లాభాలు పోస్ట్ చేసే సభ్యులు నకిలీ ఖాతాలు లేదా డబ్బు తీసుకుని పనిచేసేవాళ్లు.",
    "ఒక నకిలీ యాప్ మీ డబ్బు వేగంగా పెరుగుతున్నట్టు చూపిస్తుంది. బ్యాలెన్స్ వాళ్ల స్క్రీన్‌పై ఒక అంకె మాత్రమే.",
    "మీరు UPIతో వ్యక్తిగత ఖాతాలకు డబ్బు పంపుతారు. ఆ డబ్బును వేగంగా వేరే ఖాతాల ద్వారా అందకుండా తరలిస్తారు.",
    "మీరు డబ్బు తీయాలనుకున్నప్పుడు, ముందు \"ట్యాక్స్\" లేదా \"ఫీజు\" అడుగుతారు. తర్వాత యాప్, గ్రూప్ మాయమవుతాయి.",
    "డబ్బు కట్టే ముందు తనిఖీ చేయండి. InvestGuard హెచ్చరిక సంకేతాలను చూపిస్తుంది. డబ్బు పోయిందా? 1930కి కాల్ చేయండి లేదా cybercrime.gov.inలో ఫిర్యాదు చేయండి."], play: "సినిమా ప్లే చేయండి", pause: "సినిమా ఆపండి", sOn: "సౌండ్ ఆన్", sOff: "సౌండ్ ఆఫ్" }
};
const EX = {
  ch: [0, 6, 13.5, 39.9, 61.9, 70.9, 77.9, 99.9, 107.9], end: 113.4,
  en: { ch: ["Welcome", "The problem", "How a scam works", "Inside the backend", "Six checks", "Unknown caller", "Live demo", "Never does", "Get help"], cap: [
    "InvestGuard checks investment offers and phone calls for the warning signs of a scam.",
    "Investment scams take most of the money lost to cyber fraud in India.",
    "How a scam works: the hook, a fake group, fake profits, the money trail and the trap.",
    "Inside the backend: a data packet moves through six stages to a risk score.",
    "Six checks, each shown in 3D with a safe and a risky example.",
    "Unknown caller: where the number is from, the 1600 rule, the name shown and what they asked for.",
    "Live demo: paste a message, get a score with every warning sign, and check a \"new number\" call.",
    "InvestGuard never asks for your PIN, OTP or passwords, and never looks up who owns a number.",
    "Check before you pay. Lost money? Call 1930 or report at cybercrime.gov.in."] },
  hi: { ch: ["परिचय", "समस्या", "धोखाधड़ी कैसे होती है", "बैकएंड के अंदर", "छह जाँचें", "अनजान कॉल", "लाइव डेमो", "कभी नहीं करता", "मदद"], cap: [
    "InvestGuard निवेश ऑफ़र और फ़ोन कॉल में धोखाधड़ी के चेतावनी संकेत जाँचता है।",
    "भारत में साइबर धोखाधड़ी से गया ज़्यादातर पैसा निवेश घोटालों में जाता है।",
    "धोखाधड़ी कैसे होती है: चारा, नकली ग्रुप, नकली मुनाफ़ा, पैसे का रास्ता और फंदा।",
    "बैकएंड के अंदर: एक डेटा पैकेट छह चरणों से होकर जोखिम स्कोर तक पहुँचता है।",
    "छह जाँचें, हर एक 3D में सुरक्षित और जोखिम भरे उदाहरण के साथ।",
    "अनजान कॉल: नंबर कहाँ का है, 1600 नियम, दिखा नाम और उन्होंने क्या मांगा।",
    "लाइव डेमो: संदेश डालें, हर चेतावनी संकेत के साथ स्कोर पाएँ, और \"नया नंबर\" वाली कॉल जाँचें।",
    "InvestGuard कभी आपका PIN, OTP या पासवर्ड नहीं मांगता, और कभी नहीं खोजता कि नंबर किसका है।",
    "पैसे देने से पहले जाँचें। पैसे गँवाए? 1930 पर कॉल करें या cybercrime.gov.in पर शिकायत करें।"] },
  te: { ch: ["పరిచయం", "సమస్య", "మోసం ఎలా జరుగుతుంది", "బ్యాకెండ్ లోపల", "ఆరు తనిఖీలు", "తెలియని కాల్", "లైవ్ డెమో", "ఎప్పుడూ చేయనిది", "సహాయం"], cap: [
    "InvestGuard పెట్టుబడి ఆఫర్లు, ఫోన్ కాల్స్‌లో మోసపు హెచ్చరిక సంకేతాలను తనిఖీ చేస్తుంది.",
    "భారత్‌లో సైబర్ మోసాల్లో పోయే డబ్బులో ఎక్కువ భాగం పెట్టుబడి మోసాలదే.",
    "మోసం ఎలా జరుగుతుంది: ఎర, నకిలీ గ్రూప్, నకిలీ లాభాలు, డబ్బు దారి, ఉచ్చు.",
    "బ్యాకెండ్ లోపల: ఒక డేటా ప్యాకెట్ ఆరు దశల గుండా వెళ్లి రిస్క్ స్కోర్ వస్తుంది.",
    "ఆరు తనిఖీలు, ప్రతిదీ 3Dలో సురక్షిత, ప్రమాదకర ఉదాహరణలతో.",
    "తెలియని కాల్: నంబర్ ఎక్కడిది, 1600 నియమం, కనిపించిన పేరు, వాళ్లు ఏం అడిగారు.",
    "లైవ్ డెమో: మెసేజ్ ఇవ్వండి, ప్రతి హెచ్చరిక సంకేతంతో స్కోర్ పొందండి, \"కొత్త నంబర్\" కాల్‌ను తనిఖీ చేయండి.",
    "InvestGuard మీ PIN, OTP, పాస్‌వర్డ్‌లు ఎప్పుడూ అడగదు, నంబర్ ఎవరిదో ఎప్పుడూ వెతకదు.",
    "డబ్బు కట్టే ముందు తనిఖీ చేయండి. డబ్బు పోయిందా? 1930కి కాల్ చేయండి లేదా cybercrime.gov.inలో ఫిర్యాదు చేయండి."] }
};
let vid = "scam";
const vCH = () => (vid === "scam" ? CH : EX.ch), vEND = () => (vid === "scam" ? FILM_END : EX.end), vTXT = () => (vid === "scam" ? SV[lang] : EX[lang]);
const vSRC = () => (vid === "scam" ? `media/scam-story-${lang}.mp4` : "media/investguard-explained.mp4");
const film = $("film"), player = $("player"), filmReduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
let userPaused = false, capIdx = -1, filmRAF = 0;
const chapterAt = (t) => vCH().reduce((n, c, k) => (t >= c ? k : n), 0);
function filmTick() {
  const t = film.currentTime || 0, i = chapterAt(t);
  if (i !== capIdx) { capIdx = i; $("capLine").textContent = vTXT().cap[i]; }
  const ch = vCH(), end = vEND();
  document.querySelectorAll("#chapters button").forEach((b, k) => {
    const a = ch[k], z = ch[k + 1] || end;
    b.querySelector("i").style.width = Math.max(0, Math.min(1, (t - a) / (z - a))) * 100 + "%";
    b.classList.toggle("on", k === i);
  });
}
function soundLabel() { $("filmSound").setAttribute("aria-pressed", String(!film.muted)); $("filmSoundTxt").textContent = film.muted ? SV[lang].sOn : SV[lang].sOff; }
function filmLang() {
  const want = vSRC();
  if (film.dataset.src !== want) {   // each language has its own scam film, with built-in titles and subtitles
    const at = film.dataset.vid === vid ? film.currentTime || 0 : 0, wasPlaying = !film.paused || film.dataset.vid !== vid;
    film.dataset.src = want; film.dataset.vid = vid; film.src = want;
    film.poster = vid === "scam" ? "media/scam-poster.jpg" : "media/explained-poster.jpg";
    film.addEventListener("loadedmetadata", () => { try { if (at) film.currentTime = at; } catch (e) {} if (wasPlaying && !userPaused) playFilm(); }, { once: true });
  }
  soundLabel();
  $("chapters").style.setProperty("--n", vCH().length);
  $("chapters").innerHTML = vCH().map((c, i) => `<button type="button" data-ch="${i}"><span class="bar"><i></i></span>${esc(vTXT().ch[i])}</button>`).join("");
  $("filmPlay").setAttribute("aria-label", SV[lang].play); capIdx = -1; filmTick();
}
const filmLoop = () => { filmTick(); if (!film.paused) filmRAF = requestAnimationFrame(filmLoop); };
const playFilm = () => { userPaused = false; const p = film.play(); if (p) p.catch(() => { if (!film.muted) { film.muted = true; soundLabel(); const q = film.play(); if (q) q.catch(() => {}); } }); };
film.addEventListener("playing", () => { player.classList.add("playing"); cancelAnimationFrame(filmRAF); filmLoop(); });
film.addEventListener("error", () => player.classList.remove("playing"));
film.addEventListener("pause", () => { player.classList.remove("playing"); filmTick(); });
film.addEventListener("ended", () => { player.classList.remove("playing"); userPaused = true; });
film.addEventListener("seeked", filmTick);
film.addEventListener("click", () => { if (film.paused) playFilm(); else { userPaused = true; film.pause(); } });
$("filmPlay").addEventListener("click", playFilm);
$("filmSound").addEventListener("click", () => { film.muted = !film.muted; soundLabel(); if (!film.muted && film.paused) playFilm(); });
film.addEventListener("volumechange", soundLabel);
$("watchFilm").addEventListener("click", playFilm);
$("chapters").addEventListener("click", (e) => { const b = e.target.closest("[data-ch]"); if (!b) return; film.currentTime = vCH()[+b.dataset.ch] + 0.01; playFilm(); });
document.querySelectorAll("[data-vid]").forEach((b) => b.addEventListener("click", () => {
  if (vid === b.dataset.vid) return;
  vid = b.dataset.vid; document.querySelectorAll("[data-vid]").forEach((x) => x.setAttribute("aria-selected", String(x === b)));
  filmLang();
}));
const filmIO = new IntersectionObserver((es) => {
  const e = es[es.length - 1];
  if (e.intersectionRatio >= 0.5 && !userPaused && !filmReduced) playFilm();
  else if (e.intersectionRatio < 0.2 && !film.paused) film.pause();
}, { threshold: [0, 0.2, 0.5] });
filmIO.observe(player);
filmLang();

// The score in the report as a small 3D ring
function makeGauge() {
  if (!window.THREE) throw new Error("three.js not loaded");
  const canvas = document.createElement("canvas"); canvas.setAttribute("aria-hidden", "true");
  const r = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  r.setPixelRatio(Math.min(2, devicePixelRatio || 1)); r.setSize(132, 132, false);
  const s = new THREE.Scene(), cam = new THREE.PerspectiveCamera(30, 1, 0.1, 50); cam.position.set(0, 0, 7.6);
  s.add(new THREE.HemisphereLight(0xffffff, 0x334155, 0.95)); const d = new THREE.DirectionalLight(0xffffff, 0.8); d.position.set(-3, 5, 6); s.add(d);
  const g = new THREE.Group(); g.rotation.x = -0.5; s.add(g);
  const trackMat = mat(0xdde3ea, { roughness: 0.7 }), arcMat = mat(0xc1121f, { roughness: 0.32, metalness: 0.1 });
  g.add(new THREE.Mesh(new THREE.TorusGeometry(1.6, 0.17, 18, 120), trackMat));
  let arc = null, shown = 0, raf = 0;
  function setArc(fr) {
    if (arc) { g.remove(arc); arc.geometry.dispose(); arc = null; }
    if (fr < 0.004) return;
    arc = new THREE.Mesh(new THREE.TorusGeometry(1.6, 0.25, 18, Math.max(6, Math.round(120 * fr)), Math.PI * 2 * fr), arcMat);
    arc.rotation.z = -Math.PI / 2; arc.scale.x = -1; arc.position.z = 0.02; g.add(arc);
  }
  const probe = document.createElement("span"); probe.style.display = "none"; document.body.appendChild(probe);
  const css = (v) => { probe.style.color = `var(${v})`; return getComputedStyle(probe).color; };
  function show(host, score, cat) {
    host.appendChild(canvas);
    arcMat.color.set(css({ low: "--low", caution: "--caution", high: "--high", very_high: "--vhigh" }[cat]));
    trackMat.color.set(css("--line"));
    const from = shown, to = score / 100, t0 = performance.now(), dur = matchMedia("(prefers-reduced-motion: reduce)").matches ? 0 : 700;
    cancelAnimationFrame(raf);
    const step = (now) => {
      const k = dur ? Math.min(1, (now - t0) / dur) : 1, e = 1 - (1 - k) ** 3;
      shown = from + (to - from) * e; setArc(shown); g.rotation.y = (1 - e) * 0.6; r.render(s, cam);
      if (k < 1) raf = requestAnimationFrame(step);
    };
    raf = requestAnimationFrame(step);
  }
  return { show };
}
