
// Installable app and "Share to InvestGuard". The service worker receives what another app shares
// (WhatsApp, Telegram, SMS, a screenshot), keeps it only until this page picks it up, and the
// check runs at once. Nothing is read from the phone unless the user shares it.
const SH = {
  en: { reading: "Reading the screenshot…", ocr_off: "Reading screenshots needs the InvestGuard server. Paste the message text instead.", ocr_fail: "Could not read text from that screenshot. Paste the message text instead." },
  hi: { reading: "स्क्रीनशॉट पढ़ा जा रहा है…", ocr_off: "स्क्रीनशॉट पढ़ने के लिए InvestGuard सर्वर चाहिए। इसकी जगह संदेश का टेक्स्ट पेस्ट करें।", ocr_fail: "उस स्क्रीनशॉट से टेक्स्ट नहीं पढ़ा जा सका। इसकी जगह संदेश का टेक्स्ट पेस्ट करें।" },
  te: { reading: "స్క్రీన్‌షాట్ చదువుతున్నాం…", ocr_off: "స్క్రీన్‌షాట్ చదవడానికి InvestGuard సర్వర్ కావాలి. బదులుగా మెసేజ్ టెక్స్ట్ పేస్ట్ చేయండి.", ocr_fail: "ఆ స్క్రీన్‌షాట్ నుంచి టెక్స్ట్ చదవలేకపోయాం. బదులుగా మెసేజ్ టెక్స్ట్ పేస్ట్ చేయండి." },
};
let installEvt = null;
if ("serviceWorker" in navigator && /^https?:$/.test(location.protocol)) {
  try { navigator.serviceWorker.register("sw.js").catch(() => {}); } catch (e) {}
}
addEventListener("beforeinstallprompt", (e) => { e.preventDefault(); installEvt = e; $("installBtn").hidden = false; });
addEventListener("appinstalled", () => { installEvt = null; $("installBtn").hidden = true; });
$("installBtn").addEventListener("click", async () => {
  if (!installEvt) return;
  installEvt.prompt();
  try { await installEvt.userChoice; } catch (e) {}
  installEvt = null; $("installBtn").hidden = true;
});

async function readShare() {
  let data = null, image = null;
  try {
    const cache = await caches.open("ig-share");
    const r = await cache.match("shared");
    if (r) {
      data = await r.json();
      if (data.image) { const ir = await cache.match("shared-image"); if (ir) image = await ir.blob(); }
      await cache.delete("shared"); await cache.delete("shared-image");
    }
  } catch (e) {}
  return { data, image };
}

async function ocrShared(image) {
  try {
    const h = await fetch("/api/health").then((r) => (r.ok ? r.json() : null));
    if (!h || h.status !== "ok") return { off: true };
    const r = await fetch("/api/ocr", { method: "POST", headers: { "content-type": image.type || "image/png" }, body: image });
    const j = r.ok ? await r.json() : null;
    return { text: j && j.text ? j.text : "" };
  } catch (e) { return { off: true }; }
}

async function takeShared() {
  const q = new URLSearchParams(location.search);
  if (!q.has("shared")) return;
  history.replaceState(null, "", location.pathname + "#check");
  const { data, image } = await readShare();
  let text = data && data.text ? data.text : [q.get("title"), q.get("text"), q.get("url")].filter(Boolean).join("\n");
  setMode("offer");
  ["upi", "url", "app", "pub", "adv"].forEach((id) => { $(id).value = ""; });
  $("text").value = text;
  $("check").scrollIntoView();
  let note = "";
  if (image) {
    $("formErr").textContent = SH[lang].reading;
    // A QR code in the picture (a UPI payment QR, say) is read on the phone first; no server is needed for that.
    let qr = null;
    try { qr = await decodeQR(image); } catch (e) { qr = null; }
    if (qr) {
      text = [text, qr.trim()].filter(Boolean).join("\n").slice(0, 5000);
      $("text").value = text; qrText = text;
    } else {
      const o = await ocrShared(image);
      if (o.text) text = [text, o.text].filter(Boolean).join("\n").slice(0, 5000);
      $("text").value = text; imageText = text;
      note = o.off ? SH[lang].ocr_off : o.text ? "" : SH[lang].ocr_fail;
    }
  }
  if (text.trim()) { checks = {}; run(); $("report").scrollIntoView({ block: "nearest" }); }
  $("formErr").textContent = note;
}
takeShared();
