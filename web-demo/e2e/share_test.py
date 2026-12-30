"""End-to-end check of the installable app and "Share to InvestGuard" in a phone-sized Chromium.

Start the AI service and the API first (see the README), then run:  python web-demo/e2e/share_test.py
It checks that the app is installable, that a shared text message and a shared screenshot are both
checked at once, and that the shared data is removed afterwards. Needs: pip install playwright,
then playwright install chromium. The screenshot is drawn by the script itself.
"""
import asyncio, base64, json
from playwright.async_api import async_playwright
def make_png():
    from io import BytesIO
    from PIL import Image, ImageDraw, ImageFont
    try: font = ImageFont.truetype("DejaVuSans.ttf", 28)
    except OSError: font = ImageFont.load_default()
    im = Image.new("RGB", (900, 260), "white"); d = ImageDraw.Draw(im)
    for i, line in enumerate(["Guaranteed 5% daily returns on your investment.", "Join our VIP trading group today, limited seats.", "Pay the joining fee now."]):
        d.text((30, 40 + i * 60), line, fill="black", font=font)
    buf = BytesIO(); im.save(buf, "PNG"); return base64.b64encode(buf.getvalue()).decode()
PNG = make_png()
import os
BASE = os.environ.get("BASE", "http://localhost:8080")
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width":412,"height":900})
        pg = await ctx.new_page(); errs=[]
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(BASE + "/"); await pg.wait_for_timeout(1500)
        await pg.evaluate("navigator.serviceWorker.ready.then(() => true)")
        await pg.reload(); await pg.wait_for_timeout(1500)
        print("controlled by SW:", await pg.evaluate("!!navigator.serviceWorker.controller"))
        cdp = await ctx.new_cdp_session(pg)
        man = await cdp.send("Page.getAppManifest")
        print("manifest errors:", man.get("errors"))
        inst = await cdp.send("Page.getInstallabilityErrors")
        print("installability errors:", inst.get("installabilityErrors"))
        # 1. share a text message, as WhatsApp would
        await pg.evaluate("""async () => { const f = new FormData(); f.append('text', 'రోజుకు 5% లాభం గ్యారంటీ, ఇప్పుడే చేరండి'); await fetch('/share', { method: 'POST', body: f }); }""")
        await pg.goto(BASE + "/?shared=1#check"); await pg.wait_for_timeout(1500)
        print("text share ->", await pg.evaluate("[document.querySelector('#text').value, document.querySelector('#report .gnum, #report svg text')?.textContent, location.search]"))
        rep = await pg.evaluate("document.querySelector('#report').innerText.slice(0,120).replace(/\\n/g,' | ')"); print("   report:", rep)
        # 2. share a screenshot
        await pg.evaluate("""async (b64) => { const bin = Uint8Array.from(atob(b64), c => c.charCodeAt(0)); const f = new FormData(); f.append('image', new File([bin], 'shot.png', { type: 'image/png' })); await fetch('/share', { method: 'POST', body: f }); }""", PNG)
        await pg.goto(BASE + "/?shared=1#check"); await pg.wait_for_timeout(6000)
        print("image share -> text:", (await pg.evaluate("document.querySelector('#text').value")).replace("\n"," / "))
        print("   err line:", await pg.evaluate("document.querySelector('#formErr').textContent"))
        rep = await pg.evaluate("document.querySelector('#report').innerText.slice(0,160).replace(/\\n/g,' | ')"); print("   report:", rep)
        print("   share cache left:", await pg.evaluate("caches.open('ig-share').then(c => c.keys()).then(k => k.length)"))
        # 3. phone section in Telugu
        await pg.click("[data-lang=te]"); await pg.wait_for_timeout(300)
        print("te phone card:", await pg.evaluate("document.querySelector('#phone').innerText.slice(0,90).replace(/\\n/g,' | ')"))
        print("errors:", errs)
        await b.close()
asyncio.run(main())
