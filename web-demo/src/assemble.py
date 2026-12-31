"""Assembles index.src.html from src/top.html, src/world.js and the app logic kept in src/parts.json."""
import json
from pathlib import Path

HERE = Path(__file__).parent
parts = json.loads((HERE / "parts.json").read_text(encoding="utf-8"))
app = parts["app"]


def rep(a, b):
    global app
    assert app.count(a) == 1, a[:70]
    app = app.replace(a, b)


rep('let mode = "offer";', 'let mode = "offer", world = null, G3 = null, customInfo = null;')
rep('function run() {', 'function run(quiet) {')
rep('  last = E.analyze({ ...lastInput, user_checks });\n  render(last);', '''  last = E.analyze({ ...lastInput, user_checks });
  render(last);
  if (!quiet) {
    customInfo = { r: last, inp: lastInput, call: mode === "call", text: (mode === "call" ? [lastInput.phone_number, lastInput.call_text] : [lastInput.text, lastInput.upi_id, lastInput.url, lastInput.app_name, lastInput.advisor_name]).filter((x) => x && String(x).trim()).join(" · ") };
    $("youBtn").hidden = false;
    if (currentSample === "custom") sceneSample("custom");
  }''')
rep('  h += `<p class="disc">', '  if (world) h += `<p style="margin:14px 0 0"><button type="button" class="sbtn" id="see3d">${SC[lang].see3d} ↑</button></p>`;\n  h += `<p class="disc">')
rep('<div class="top">${gauge(r.score, r.category)}', '<div class="top"><div class="gwrap" id="gwrap">${G3 ? `<b class="gnum">${r.score}</b>` : gauge(r.score, r.category)}</div>')
rep('  $("report").innerHTML = h;\n', '  $("report").innerHTML = h;\n  if (G3) G3.show($("gwrap"), r.score, r.category);\n')
rep('  sceneSample(currentSample);\n}', '  if (world) world.relabel();\n  if (typeof filmLang === "function") filmLang();\n  sceneSample(currentSample);\n}')
rep('const CALL_T = {', (HERE / "strings.js").read_text(encoding="utf-8") + "const CALL_T = {")

chk = parts["check"]
for a, b in [
    ('<option value="company" data-t="o_company">A company</option></select>', '<option value="company" data-t="o_company">A company</option><option value="known" data-t="o_known">Someone I know (friend or family)</option></select>\n<div id="savedRow"><label for="csaved" data-t="l_csaved">The number you saved for that person</label><input id="csaved" type="tel" inputmode="tel" autocomplete="off" placeholder="+91 98480 12345"><p class="small" style="margin:4px 0 0" data-t="h_csaved">Only compared with the number that called. Nothing is looked up or stored.</p></div>'),
    ('<button type="button" data-cfill="real" data-t="cf3">Real bank on 1600</button>', '<button type="button" data-cfill="real" data-t="cf3">Real bank on 1600</button><button type="button" data-cfill="known" data-t="cf4">"New number" from someone you know</button>'),
]:
    assert chk.count(a) == 1, a[:60]
    chk = chk.replace(a, b)
parts["check"] = chk
rep('  real:{num:', '  known:{num:"+91 87654 32109",cnap:"",claim:"known",saved:"+91 98480 12345",text:"Hi, it\'s me, Ravi. This is my new number, my phone broke. I\'m in hospital, please send Rs 20,000 on UPI urgently."},\n  real:{num:')
rep('claimed_identity: $("claim").value, call_text: $("ctext").value };', 'claimed_identity: $("claim").value, call_text: $("ctext").value, saved_number: $("claim").value === "known" ? $("csaved").value.trim() || null : null };')
rep('$("claim").value = s.claim; $("ctext").value = s.text; }', '$("claim").value = s.claim; $("ctext").value = s.text; $("csaved").value = s.saved || ""; showSaved(); }')

top = (HERE / "top.html").read_text(encoding="utf-8")
for k in ["stats", "check", "new", "status", "footer"]:
    top = top.replace("/*" + k.upper() + "*/", parts[k])
world = (HERE / "world.js").read_text(encoding="utf-8") + (HERE / "apimode.js").read_text(encoding="utf-8") + (HERE / "live.js").read_text(encoding="utf-8") + (HERE / "complaint.js").read_text(encoding="utf-8")
init = '''
try { world = makeWorld(); } catch (err) { document.documentElement.classList.add("no3d"); console.warn("3D world off:", err.message); }
try { G3 = makeGauge(); } catch (err) { G3 = null; }
setLang(lang);
fill("scam_en"); run(true);
'''
out = top + '''
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
const CONFIG = /*CONFIG*/;
/*ENGINE*/
</script>
<script>
{
''' + app + "\n\n" + world + init + (HERE / "pwa.js").read_text(encoding="utf-8") + (HERE / "ux.js").read_text(encoding="utf-8") + "}\n</script>\n" + parts["hot"] + "\n</body>\n</html>\n"
(HERE.parent / "index.src.html").write_text(out, encoding="utf-8")
print("wrote index.src.html")
