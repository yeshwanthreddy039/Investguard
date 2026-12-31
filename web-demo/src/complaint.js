
// Complaint pack: turns a check into a ready-to-paste complaint for 1930 and cybercrime.gov.in.
// Everything stays on the phone: nothing is sent or saved, and it never asks for a PIN, OTP or password.
const CP = {
  en: { btn: "Complaint pack", t: "Complaint pack", lead: "Fill in what you know. The complaint text updates as you type. Nothing is sent or saved.",
    lost: "Did you lose money?", yes: "Yes, I paid", no: "No, I have not paid", amount: "Amount paid (₹)", when: "When did you pay?", method: "How did you pay?",
    methods: { upi: "UPI", bank: "Bank transfer", card: "Card", cash: "Cash deposit", other: "Other" }, to: "Paid to (UPI ID or account name)", utr: "Transaction ID or UTR (optional)",
    platform: "Where did they contact you?", platforms: { whatsapp: "WhatsApp", telegram: "Telegram", sms: "SMS", call: "Phone call", social: "Instagram or Facebook", web: "Website or app", other: "Other" },
    tlang: "Write the complaint in", text: "Complaint text", copy: "Copy text", copied: "Copied", share: "Share", close: "Close", call: "Call 1930", file: "File at cybercrime.gov.in",
    steps_t: "What to do now", steps: ["If you paid, call 1930 at once. Reporting quickly gives the best chance of stopping the money.", "File the complaint at cybercrime.gov.in and paste this text in the description.", "Tell your bank or UPI app what happened.", "Keep screenshots of the chat, the payment and your bank statement."],
    never: "Never give anyone your PIN, OTP or password, even someone who says they are from the police or a bank." },
  hi: { btn: "शिकायत पैक", t: "शिकायत पैक", lead: "जो पता है वह भरें। शिकायत का टेक्स्ट लिखते-लिखते बदलता है। कुछ भेजा या सहेजा नहीं जाता।",
    lost: "क्या आपके पैसे गए?", yes: "हाँ, मैंने भुगतान किया", no: "नहीं, मैंने भुगतान नहीं किया", amount: "भुगतान की राशि (₹)", when: "भुगतान कब किया?", method: "भुगतान कैसे किया?",
    methods: { upi: "UPI", bank: "बैंक ट्रांसफ़र", card: "कार्ड", cash: "नकद जमा", other: "अन्य" }, to: "किसे भुगतान किया (UPI ID या खाते का नाम)", utr: "ट्रांज़ैक्शन ID या UTR (वैकल्पिक)",
    platform: "उन्होंने आपसे कहाँ संपर्क किया?", platforms: { whatsapp: "व्हाट्सऐप", telegram: "टेलीग्राम", sms: "SMS", call: "फ़ोन कॉल", social: "इंस्टाग्राम या फ़ेसबुक", web: "वेबसाइट या ऐप", other: "अन्य" },
    tlang: "शिकायत इस भाषा में लिखें", text: "शिकायत का टेक्स्ट", copy: "टेक्स्ट कॉपी करें", copied: "कॉपी हो गया", share: "शेयर करें", close: "बंद करें", call: "1930 पर कॉल करें", file: "cybercrime.gov.in पर शिकायत करें",
    steps_t: "अब क्या करें", steps: ["अगर भुगतान किया है, तो तुरंत 1930 पर कॉल करें। जल्दी रिपोर्ट करने से पैसे रुकने की सबसे अच्छी संभावना रहती है।", "cybercrime.gov.in पर शिकायत करें और विवरण में यह टेक्स्ट पेस्ट करें।", "अपने बैंक या UPI ऐप को बताएं कि क्या हुआ।", "चैट, भुगतान और बैंक स्टेटमेंट के स्क्रीनशॉट रखें।"],
    never: "अपना PIN, OTP या पासवर्ड कभी किसी को न दें, चाहे वह खुद को पुलिस या बैंक से बताए।" },
  te: { btn: "ఫిర్యాదు ప్యాక్", t: "ఫిర్యాదు ప్యాక్", lead: "మీకు తెలిసినది నింపండి. మీరు టైప్ చేస్తున్నప్పుడే ఫిర్యాదు టెక్స్ట్ మారుతుంది. ఏదీ పంపదు, దాచదు.",
    lost: "మీరు డబ్బు పోగొట్టుకున్నారా?", yes: "అవును, డబ్బు కట్టాను", no: "లేదు, ఇంకా కట్టలేదు", amount: "కట్టిన మొత్తం (₹)", when: "ఎప్పుడు కట్టారు?", method: "ఎలా కట్టారు?",
    methods: { upi: "UPI", bank: "బ్యాంక్ ట్రాన్స్‌ఫర్", card: "కార్డ్", cash: "నగదు డిపాజిట్", other: "ఇతర" }, to: "ఎవరికి కట్టారు (UPI ID లేదా ఖాతా పేరు)", utr: "ట్రాన్సాక్షన్ ID లేదా UTR (ఐచ్ఛికం)",
    platform: "వాళ్లు మిమ్మల్ని ఎక్కడ సంప్రదించారు?", platforms: { whatsapp: "వాట్సాప్", telegram: "టెలిగ్రామ్", sms: "SMS", call: "ఫోన్ కాల్", social: "ఇన్‌స్టాగ్రామ్ లేదా ఫేస్‌బుక్", web: "వెబ్‌సైట్ లేదా యాప్", other: "ఇతర" },
    tlang: "ఫిర్యాదును ఈ భాషలో రాయండి", text: "ఫిర్యాదు టెక్స్ట్", copy: "టెక్స్ట్ కాపీ చేయండి", copied: "కాపీ అయింది", share: "షేర్ చేయండి", close: "మూసివేయండి", call: "1930కి కాల్ చేయండి", file: "cybercrime.gov.in లో ఫిర్యాదు చేయండి",
    steps_t: "ఇప్పుడు ఏం చేయాలి", steps: ["డబ్బు కట్టి ఉంటే, వెంటనే 1930కి కాల్ చేయండి. త్వరగా రిపోర్ట్ చేస్తే డబ్బు ఆగే అవకాశం ఎక్కువ.", "cybercrime.gov.in లో ఫిర్యాదు చేసి, వివరణలో ఈ టెక్స్ట్ పేస్ట్ చేయండి.", "జరిగింది మీ బ్యాంక్ లేదా UPI యాప్‌కి చెప్పండి.", "చాట్, చెల్లింపు, బ్యాంక్ స్టేట్‌మెంట్ స్క్రీన్‌షాట్లు దాచుకోండి."],
    never: "మీ PIN, OTP లేదా పాస్‌వర్డ్ ఎవరికీ ఇవ్వకండి, పోలీస్ లేదా బ్యాంక్ నుంచి అని చెప్పినా సరే." },
};
// Sentence frames for the complaint itself, in the language chosen for the complaint.
const CPT = {
  en: { head: "Cyber fraud complaint (draft prepared with InvestGuard)", what: "What happened",
    got: (p, th, s, c, d) => `I was contacted via ${p}. I believe this is a scam of the type "${th}". InvestGuard rated it ${s}/100 (${c}) on ${d}.`,
    paid: (a, w, m, to, u) => `I paid ₹${a || "[amount]"} on ${w || "[date and time]"} by ${m}${to ? " to " + to : ""}${u ? " (transaction ID " + u + ")" : ""}.`, notpaid: "I have not paid any money.",
    said: "They wrote:", call: "On the call they said:", sus: "Suspect details", signs: "Warning signs found", ask: "I request you to investigate, and to freeze the money if it can still be traced.",
    types: { url: "Website or link", domain: "Domain", upi_id: "UPI ID", phone: "Phone number", apk: "App file", amount: "Amount mentioned", sebi_reg_no: "Registration number they claimed", app: "App name" }, scam: "scam" },
  hi: { head: "साइबर धोखाधड़ी की शिकायत (InvestGuard से तैयार मसौदा)", what: "क्या हुआ",
    got: (p, th, s, c, d) => `${p} पर मुझसे संपर्क किया गया। मेरे हिसाब से यह "${th}" प्रकार की धोखाधड़ी है। InvestGuard ने ${d} को इसे ${s}/100 (${c}) आँका।`,
    paid: (a, w, m, to, u) => `मैंने ${w || "[तारीख और समय]"} को ${to ? to + " को " : ""}${m} से ₹${a || "[राशि]"} का भुगतान किया${u ? " (ट्रांज़ैक्शन ID " + u + ")" : ""}।`, notpaid: "मैंने कोई भुगतान नहीं किया है।",
    said: "उन्होंने लिखा:", call: "कॉल पर उन्होंने कहा:", sus: "संदिग्ध का विवरण", signs: "मिले चेतावनी संकेत", ask: "कृपया जाँच करें, और अगर पैसे अभी भी ट्रेस हो सकते हैं तो उन्हें रोकें।",
    types: { url: "वेबसाइट या लिंक", domain: "डोमेन", upi_id: "UPI ID", phone: "फ़ोन नंबर", apk: "ऐप फ़ाइल", amount: "बताई गई राशि", sebi_reg_no: "उनका बताया पंजीकरण नंबर", app: "ऐप का नाम" }, scam: "धोखाधड़ी" },
  te: { head: "సైబర్ మోసం ఫిర్యాదు (InvestGuard తో తయారు చేసిన డ్రాఫ్ట్)", what: "ఏం జరిగింది",
    got: (p, th, s, c, d) => `${p} లో నన్ను సంప్రదించారు. నా అనుమానం ప్రకారం ఇది "${th}" రకం మోసం. InvestGuard ${d} న దీనికి ${s}/100 (${c}) ఇచ్చింది.`,
    paid: (a, w, m, to, u) => `నేను ${w || "[తేదీ, సమయం]"} న ${to ? to + " కి " : ""}${m} ద్వారా ₹${a || "[మొత్తం]"} కట్టాను${u ? " (ట్రాన్సాక్షన్ ID " + u + ")" : ""}.`, notpaid: "నేను ఇంకా ఎలాంటి డబ్బు కట్టలేదు.",
    said: "వాళ్లు రాసింది:", call: "కాల్‌లో వాళ్లు చెప్పింది:", sus: "అనుమానితుడి వివరాలు", signs: "కనిపించిన హెచ్చరిక సంకేతాలు", ask: "దయచేసి దర్యాప్తు చేసి, డబ్బు ఇంకా ట్రేస్ అయితే దాన్ని ఆపండి.",
    types: { url: "వెబ్‌సైట్ లేదా లింక్", domain: "డొమైన్", upi_id: "UPI ID", phone: "ఫోన్ నంబర్", apk: "యాప్ ఫైల్", amount: "చెప్పిన మొత్తం", sebi_reg_no: "వాళ్లు చెప్పిన రిజిస్ట్రేషన్ నంబర్", app: "యాప్ పేరు" }, scam: "మోసం" },
};
const CATS = { en: { low: "low risk", caution: "caution", high: "high risk", very_high: "very high risk" }, hi: { low: "कम जोखिम", caution: "सावधानी", high: "उच्च जोखिम", very_high: "बहुत उच्च जोखिम" }, te: { low: "తక్కువ ప్రమాదం", caution: "జాగ్రత్త", high: "అధిక ప్రమాదం", very_high: "చాలా అధిక ప్రమాదం" } };

function complaintText(r, inp, f) {
  const L = f.tl, P = CPT[L], th = r.threat || { indicators: [] };
  const threatName = th.primary ? ((CONFIG.threat.labels.threat[th.primary] || {})[L] || th.primary) : P.scam;
  const plat = (L === "en" ? { call: "a phone call", social: "Instagram or Facebook", web: "a website or app", other: "another channel" }[f.platform] : null) || CP[L].platforms[f.platform] || f.platform;
  const lines = [P.head, "", P.what, P.got(plat, threatName, r.score, CATS[L][r.category], new Date().toLocaleDateString("en-IN"))];
  lines.push(f.lost ? P.paid(f.amount.trim(), f.when ? new Date(f.when).toLocaleString("en-IN", { dateStyle: "medium", timeStyle: "short" }) : "", CP[L].methods[f.method], f.to.trim(), f.utr.trim()) : P.notpaid);
  const msg = (inp.text || "").trim(), said = (inp.call_text || "").trim();
  if (msg) lines.push("", P.said, `"${msg.slice(0, 700)}${msg.length > 700 ? "…" : ""}"`);
  if (said) lines.push("", P.call, `"${said.slice(0, 500)}"`);
  const ind = th.indicators.filter((i) => i.type !== "amount" || !f.lost);
  if (ind.length) { lines.push("", P.sus); for (const i of ind) lines.push(`- ${P.types[i.type] || i.type}: ${i.value}`); }
  const signs = r.evidence.filter((e) => e.kind === "warning" || e.kind === "official_match");
  if (signs.length) { lines.push("", P.signs); for (const e of signs) lines.push(`- ${e.label[L]}`); }
  lines.push("", P.ask);
  return lines.join("\n");
}

const cpState = { lost: false, amount: "", when: "", method: "upi", to: "", utr: "", platform: "whatsapp", tl: "en" };
function openComplaint() {
  const r = last, inp = lastInput || {};
  if (!r) return;
  const x = CP[lang];
  cpState.tl = lang;
  cpState.platform = mode === "call" ? "call" : cpState.platform === "call" ? "whatsapp" : cpState.platform;
  if (!cpState.to) { const u = (r.threat.indicators || []).find((i) => i.type === "upi_id"); cpState.to = u ? u.value : ""; }
  let d = $("cpDlg");
  if (!d) { d = document.createElement("dialog"); d.id = "cpDlg"; d.className = "cp"; document.body.appendChild(d); }
  const opt = (obj, cur) => Object.entries(obj).map(([k, v]) => `<option value="${k}"${k === cur ? " selected" : ""}>${esc(v)}</option>`).join("");
  d.innerHTML = `<form method="dialog" class="cpf" id="cpForm">
    <div class="cph"><h3>${x.t}</h3><button type="submit" class="cpx" aria-label="${x.close}">×</button></div>
    <p class="small" style="margin:0 0 12px">${x.lead}</p>
    <fieldset class="cpq"><legend>${x.lost}</legend><label><input type="radio" name="cpLost" value="1"${cpState.lost ? " checked" : ""}> ${x.yes}</label><label><input type="radio" name="cpLost" value="0"${cpState.lost ? "" : " checked"}> ${x.no}</label></fieldset>
    <div class="cppaid"${cpState.lost ? "" : " hidden"}>
      <div class="row2"><div><label for="cpAmt">${x.amount}</label><input id="cpAmt" inputmode="decimal" autocomplete="off" value="${esc(cpState.amount)}"></div>
      <div><label for="cpWhen">${x.when}</label><input id="cpWhen" type="datetime-local" value="${esc(cpState.when)}"></div></div>
      <div class="row2"><div><label for="cpMethod">${x.method}</label><select id="cpMethod">${opt(x.methods, cpState.method)}</select></div>
      <div><label for="cpTo">${x.to}</label><input id="cpTo" autocomplete="off" value="${esc(cpState.to)}"></div></div>
      <label for="cpUtr">${x.utr}</label><input id="cpUtr" autocomplete="off" value="${esc(cpState.utr)}">
    </div>
    <div class="row2"><div><label for="cpPlat">${x.platform}</label><select id="cpPlat">${opt(x.platforms, cpState.platform)}</select></div>
    <div><label for="cpTl">${x.tlang}</label><select id="cpTl">${opt({ en: "English", hi: "हिंदी", te: "తెలుగు" }, cpState.tl)}</select></div></div>
    <label for="cpText">${x.text}</label><textarea id="cpText" readonly rows="10"></textarea>
    <div class="cpa"><button type="button" class="btn primary" id="cpCopy">${x.copy}</button><button type="button" class="btn ghost" id="cpShare">${x.share}</button></div>
    <h4>${x.steps_t}</h4><ol class="cps">${x.steps.map((s) => `<li>${esc(s)}</li>`).join("")}</ol>
    <div class="cpa"><a class="btn danger" href="tel:1930">${x.call}</a><a class="btn ghost" href="https://cybercrime.gov.in/" target="_blank" rel="noopener">${x.file} ↗</a></div>
    <p class="small" style="margin:12px 0 0">${x.never}</p>
  </form>`;
  const sync = () => {
    cpState.lost = d.querySelector('input[name="cpLost"]:checked').value === "1";
    d.querySelector(".cppaid").hidden = !cpState.lost;
    cpState.amount = $("cpAmt").value; cpState.when = $("cpWhen").value; cpState.method = $("cpMethod").value;
    cpState.to = $("cpTo").value; cpState.utr = $("cpUtr").value; cpState.platform = $("cpPlat").value; cpState.tl = $("cpTl").value;
    $("cpText").value = complaintText(r, inp, cpState);
  };
  d.addEventListener("input", sync); d.addEventListener("change", sync);
  $("cpCopy").addEventListener("click", async (e) => { try { await navigator.clipboard.writeText($("cpText").value); e.target.textContent = x.copied; setTimeout(() => { e.target.textContent = x.copy; }, 1800); } catch (err) { $("cpText").select(); } });
  $("cpShare").addEventListener("click", async () => { const text = $("cpText").value; if (navigator.share) { try { await navigator.share({ title: x.t, text }); } catch (err) { /* closed */ } } else { try { await navigator.clipboard.writeText(text); } catch (err) { /* blocked */ } } });
  sync();
  if (d.showModal) d.showModal(); else d.setAttribute("open", "");
}
$("report").addEventListener("click", (e) => { if (e.target.closest("#cpBtn")) openComplaint(); });
