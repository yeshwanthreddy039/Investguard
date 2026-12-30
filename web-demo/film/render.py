"""Films film.html scene by scene into MP4 files, then joins them."""
import asyncio, base64, os, subprocess, sys, time
from playwright.async_api import async_playwright
LANG = os.environ.get("FILM_LANG", "en")
OUT = f"/home/claude/investguard/web-demo/film/out/{LANG}"; os.makedirs(OUT, exist_ok=True)
FPS = 30
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await b.new_page(viewport={"width": 1280, "height": 720})
        await pg.goto("file:///home/claude/investguard/web-demo/film/film.html?lang=" + LANG); await pg.wait_for_function("window.ready === true")
        scenes = await pg.evaluate("SCENES")
        only = set(sys.argv[1:])
        for key, a, z in scenes:
            if only and key not in only: continue
            final, tmp = f"{OUT}/{key}.mp4", f"{OUT}/{key}.part.mp4"
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
            n, t0 = round((z - a) * FPS), time.time()
            for f in range(n):
                url = await pg.evaluate(f"frameJPEG({a + f / FPS}, 0.92)")
                ff.stdin.write(base64.b64decode(url.split(",", 1)[1]))
            ff.stdin.close(); ok = ff.wait() == 0
            if ok: os.replace(tmp, final)
            print(LANG, key, n, "frames", f"{time.time() - t0:.0f}s", "ok" if ok else "FAILED", flush=True)
        await b.close()
    order = [k for k, _, _ in scenes]
    with open(f"{OUT}/list.txt", "w") as fh: fh.writelines(f"file '{OUT}/{k}.mp4'\n" for k in order)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt", "-c", "copy", "-movflags", "+faststart", f"{OUT}/scam-story.part.mp4"], check=True)
    os.replace(f"{OUT}/scam-story.part.mp4", f"{OUT}/scam-story.mp4")
    print("joined", flush=True)
asyncio.run(main())
