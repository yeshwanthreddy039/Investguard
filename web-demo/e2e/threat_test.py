"""Browser test for rules 1.3 features: the expert threat panel, the live link check, the UPI QR scanner
(from the button and from a shared picture) and copying indicators, on a phone-sized screen.
Run the stand-in for the hosted site first:  FAKE_NET=1 node web-demo/e2e/vercel_like_server.js
then:  BASE=http://localhost:8090 python web-demo/e2e/threat_test.py"""
import asyncio, base64, io, os, sys
import qrcode
from playwright.async_api import async_playwright

BASE = os.environ.get("BASE", "http://localhost:8090")
THREE = os.environ.get("THREE", "/tmp/three/node_modules/three/build/three.min.js")
LINK = "upi://pay?pa=sebi.refund%40ybl&pn=SEBI%20Refund%20Desk&am=4999.00&tn=Refund&cu=INR"
SHOTS = os.environ.get("SHOTS", "/home/claude/shots/rules13")
os.makedirs(SHOTS, exist_ok=True)


def qr_png(data, path):
    img = qrcode.make(data, box_size=8, border=3).convert("RGB")
    canvas = qrcode.image.pil.Image.new("RGB", (img.width + 300, img.height + 200), (236, 232, 222)) if False else None
    from PIL import Image
    bg = Image.new("RGB", (img.width + 260, img.height + 180), (230, 226, 214))
    bg.paste(img, (130, 90))
    bg.save(path)
    return path


failures = []
def check(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg)
    if not cond: failures.append(msg)


async def main():
    qr_path = qr_png(LINK, "/tmp/upi_qr.png")
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
        await ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=BASE)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await ctx.route("https://cdnjs.cloudflare.com/ajax/libs/three.js/**", lambda r: r.fulfill(path=THREE, content_type="text/javascript"))
        await ctx.route("https://fonts.googleapis.com/**", lambda r: r.fulfill(body="", content_type="text/css"))
        await ctx.route("https://fonts.gstatic.com/**", lambda r: r.fulfill(status=404, body=""))
        await pg.goto(BASE + "/"); await pg.wait_for_timeout(1500)

        # 1. a message with a shortened link: instant result, then the live check raises it
        await pg.fill("#text", "Your cashback of Rs 2,000 is ready. Claim at bit.ly/x9k within 24 hours")
        await pg.click("#form button[type=submit]")
        await pg.wait_for_timeout(150)
        first = await pg.evaluate("InvestGuard.report().score")
        await pg.click("#xp > summary")
        waiting = await pg.evaluate("!!document.querySelector('.xwait')")
        await pg.wait_for_function("InvestGuard.report().website && InvestGuard.report().website.feed_matches && InvestGuard.report().website.feed_matches.length > 0", timeout=15000)
        await pg.wait_for_timeout(300)
        r = await pg.evaluate("({score: InvestGuard.report().score, cat: InvestGuard.report().category, primary: InvestGuard.report().threat.primary, codes: InvestGuard.report().evidence.map(e => e.code), open: document.querySelector('#xp').open, live: document.querySelector('.xlive').innerText})")
        check(first < 75 and r["score"] >= 75, f"live check raised the score {first} -> {r['score']} ({r['cat']})")
        check(waiting, "panel showed 'Checking the link live…' while waiting")
        check({"PHISHING_FEED_MATCH", "URL_SHORTENER", "CROSS_REDIRECT"} <= set(r["codes"]), "feed match, shortener and redirect in the evidence")
        check(r["primary"] == "phishing_link" and r["open"], "threat type is phishing link and the panel stayed open after re-render")
        check("Listed on OpenPhish" in r["live"] and "9 days" in r["live"] or "Listed on OpenPhish" in r["live"], "live rows: " + r["live"].replace("\n", " | "))
        el = await pg.query_selector("#xp")
        await el.scroll_into_view_if_needed(); await pg.wait_for_timeout(300)
        await pg.screenshot(path=f"{SHOTS}/01_panel_link.png")
        await el.screenshot(path=f"{SHOTS}/01b_panel_only.png")
        await pg.click("#copyIoc"); await pg.wait_for_timeout(300)
        clip = await pg.evaluate("navigator.clipboard.readText()")
        check("hxxps://evil[.]example[.]net/login" in clip and "InvestGuard threat report" in clip, "copied indicators are defanged:\n      " + clip.replace("\n", "\n      ")[:500])

        # 2. scan a UPI QR picture with the button
        await pg.set_input_files("#qrFile", qr_path)
        await pg.wait_for_function("document.querySelector('#text').value.startsWith('upi://')", timeout=15000)
        await pg.wait_for_timeout(300)
        r = await pg.evaluate("({text: document.querySelector('#text').value, score: InvestGuard.report().score, primary: InvestGuard.report().threat.primary, vec: InvestGuard.report().threat.vectors, codes: InvestGuard.report().evidence.map(e => e.code), jsqr: !!window.jsQR})")
        check(r["text"] == LINK, "QR decoded to the UPI link")
        check(r["primary"] == "payment_trap" and r["vec"][:2] == ["qr", "upi_link"] and "UPI_LINK_RECEIVE_TRAP" in r["codes"], f"QR check: {r['score']} {r['primary']} {r['vec']}")
        check(r["jsqr"], "jsQR loaded on demand from vendor/ (no BarcodeDetector on desktop Linux)")
        await pg.evaluate("document.querySelector('#xp').open = true"); await pg.wait_for_timeout(200)
        await (await pg.query_selector("#report")).screenshot(path=f"{SHOTS}/02_qr_report.png")

        # 2b. complaint pack from the QR result: payee prefilled, amount typed, Telugu text, copy, close
        await pg.click("#cpBtn"); await pg.wait_for_timeout(300)
        check(await pg.evaluate("document.querySelector('#cpDlg').open"), "complaint pack opens as a dialog")
        await pg.check('input[name="cpLost"][value="1"]'); await pg.fill("#cpAmt", "4999"); await pg.fill("#cpUtr", "UTR123456789")
        await pg.wait_for_timeout(200)
        txt = await pg.evaluate("document.querySelector('#cpText').value")
        check("I paid ₹4999" in txt and "sebi.refund@ybl" in txt and "UTR123456789" in txt and "UPI payment trap" in txt, "English complaint has amount, payee, UTR and threat type")
        check("[amount]" not in txt and "PIN" not in txt.split("Warning signs")[0], "no placeholders left; no PIN asked for")
        await pg.select_option("#cpTl", "te"); await pg.wait_for_timeout(200)
        txt_te = await pg.evaluate("document.querySelector('#cpText').value")
        check("సైబర్ మోసం ఫిర్యాదు" in txt_te and "₹4999" in txt_te, "complaint switches to Telugu")
        await pg.click("#cpCopy"); await pg.wait_for_timeout(200)
        check((await pg.evaluate("navigator.clipboard.readText()")) == txt_te, "Copy puts the complaint on the clipboard")
        await (await pg.query_selector("#cpDlg")).screenshot(path=f"{SHOTS}/04_complaint.png")
        await pg.click(".cpx"); await pg.wait_for_timeout(200)
        check(not await pg.evaluate("document.querySelector('#cpDlg').open"), "× closes the complaint pack")

        # 3. a picture with no QR code
        from PIL import Image
        Image.new("RGB", (400, 300), (250, 250, 250)).save("/tmp/blank.png")
        await pg.set_input_files("#qrFile", "/tmp/blank.png"); await pg.wait_for_timeout(1500)
        check("No QR code found" in await pg.evaluate("document.querySelector('#formErr').textContent"), "blank picture gives a clear message")

        # 4. Telugu labels in the panel
        await pg.click("[data-lang=te]"); await pg.wait_for_timeout(300)
        await pg.fill("#text", "మీ మీద సీబీఐ కేసు ఉంది, డిజిటల్ అరెస్ట్ చేస్తాం. ఎవరికీ చెప్పకండి"); await pg.click("#form button[type=submit]"); await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelector('#xp').open = true"); await pg.wait_for_timeout(200)
        te = await pg.evaluate("document.querySelector('#xp').innerText")
        check("డిజిటల్ అరెస్ట్ / నకిలీ అధికారి" in te and "ముప్పు రకం" in te, "Telugu panel: " + te[:120].replace("\n", " | "))
        await (await pg.query_selector("#report")).screenshot(path=f"{SHOTS}/03_te_digital_arrest.png")
        await pg.click("[data-lang=en]"); await pg.wait_for_timeout(200)

        # 5. share a picture of the QR code into the installed app (service worker share target)
        await pg.evaluate("navigator.serviceWorker.ready.then(() => true)"); await pg.reload(); await pg.wait_for_timeout(1200)
        b64 = base64.b64encode(open(qr_path, "rb").read()).decode()
        await pg.evaluate("""async (b64) => { const bin = Uint8Array.from(atob(b64), c => c.charCodeAt(0)); const f = new FormData();
            f.append('text', 'Scan to receive your refund'); f.append('image', new File([bin], 'qr.png', { type: 'image/png' })); await fetch('/share', { method: 'POST', body: f }); }""", b64)
        await pg.goto(BASE + "/?shared=1#check"); await pg.wait_for_timeout(3000)
        r = await pg.evaluate("({text: document.querySelector('#text').value, err: document.querySelector('#formErr').textContent, score: InvestGuard.report().score, cat: InvestGuard.report().category, vec: InvestGuard.report().threat.vectors})")
        check(LINK in r["text"] and r["err"] == "" and r["score"] == 55 and r["vec"][0] == "qr", f"shared QR picture read on the phone, no server: {r['score']} {r['cat']} {r['vec']}")

        # 6. layout: nothing wider than the phone
        sw = await pg.evaluate("document.documentElement.scrollWidth")
        check(sw <= 390, f"no sideways scroll ({sw}px)")
        check(not errs, f"no page errors {errs}")
        await b.close()
    print("\n%d failures" % len(failures))
    sys.exit(1 if failures else 0)

asyncio.run(main())
