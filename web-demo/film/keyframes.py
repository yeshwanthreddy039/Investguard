import asyncio, base64, sys
from playwright.async_api import async_playwright
import os
LANG = os.environ.get("FILM_LANG", "en")
TIMES = [float(x) for x in sys.argv[1:]] or [4.5, 10.8, 18.2, 25.6, 31.0, 37.0, 39.8, 46.5]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await b.new_page(viewport={"width": 1280, "height": 720})
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto("file:///home/claude/investguard/web-demo/film/film.html?lang=" + LANG); await pg.wait_for_function("window.ready === true")
        for t in TIMES:
            url = await pg.evaluate(f"frameJPEG({t}, 0.92)")
            open(f"/home/claude/shots/f_{LANG}_{t:05.1f}.jpg", "wb").write(base64.b64decode(url.split(",")[1]))
        print("errors:", errs)
        await b.close()
asyncio.run(main())
