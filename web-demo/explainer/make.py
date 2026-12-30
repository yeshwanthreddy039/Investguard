"""Builds the English explainer video of the InvestGuard website.
Usage: python make.py [segment ...]   (no names = all segments, then join)
       python make.py --frames backend 5 15   (save stills at those seconds to check)"""
import asyncio, os, subprocess, sys, time
from pathlib import Path
from playwright.async_api import async_playwright

HERE = Path(__file__).parent
SITE = (HERE.parent / "index.html").as_uri()
CARDS = (HERE / "cards.html").as_uri()
FILM = HERE.parent / "media" / "scam-story-en.mp4"
OUT = HERE / "out"; OUT.mkdir(exist_ok=True)
FPS, W, H = 30, 1280, 720
THREE = Path("/tmp/three/node_modules/three/build/three.min.js").read_bytes()
FONTS = HERE / "fonts"
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS)]
LATIN = "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2212"
EXT = "U+0100-02BA,U+20A0-20C0,U+2113"
FONT_CSS = "@font-face{font-family:Literata;font-weight:600;src:url(https://fonts.gstatic.com/x/literata-latin-600-normal.woff2)}" + "".join(
    f"@font-face{{font-family:'Noto Sans';font-weight:{w};src:url(https://fonts.gstatic.com/x/noto-sans-{sub}-{w}-normal.woff2);unicode-range:{rng}}}"
    for w in (400, 600, 700) for sub, rng in (("latin", LATIN), ("latin-ext", EXT)))

HELPERS = r"""
(() => {
  const st = document.createElement('style');
  st.textContent = `header{position:relative!important} html{scroll-behavior:auto!important}
  #vcur{position:fixed;left:0;top:0;z-index:2147483647;pointer-events:none;width:34px;height:34px;filter:drop-shadow(0 3px 4px #0009)}
  #vrip{position:fixed;left:0;top:0;z-index:2147483646;pointer-events:none;width:60px;height:60px;margin:-30px 0 0 -30px;border:3px solid #8ec5ff;border-radius:50%;opacity:0}
  #vcap{position:fixed;left:50%;bottom:28px;transform:translateX(-50%);z-index:2147483645;width:max-content;max-width:1040px;text-align:center;font:600 25px/1.45 "Noto Sans",sans-serif;color:#fff;background:rgba(2,10,20,.9);border:1px solid #2a5a8a;border-radius:14px;padding:12px 24px;opacity:0;box-shadow:0 18px 40px -16px #000}
  #vtitle{position:fixed;inset:0;z-index:2147483644;display:grid;place-content:center;justify-items:center;gap:14px;background:radial-gradient(820px 480px at 50% 42%,#0f4479,transparent 70%),#061a30;opacity:0;pointer-events:none;text-align:center;color:#fff}
  #vtitle .l{display:flex;align-items:center;gap:18px;font:600 78px/1 Literata,serif}
  #vtitle .s{font:600 30px/1.3 "Noto Sans",sans-serif;color:#b7f5ea;margin-top:8px}
  #vtitle .f{font:400 20px "Noto Sans",sans-serif;color:#8ea9c7;margin-top:18px}`;
  document.head.appendChild(st);
  document.body.insertAdjacentHTML('beforeend', `<svg id="vcur" viewBox="0 0 24 24"><path d="M4 2l15 11.5-6.6.9 3.8 7.6-2.9 1.4-3.8-7.7L4 20z" fill="#fff" stroke="#0b1a2e" stroke-width="1.4" stroke-linejoin="round"/></svg><div id="vrip"></div><div id="vcap"></div>
  <div id="vtitle"><div class="l"><svg width="80" height="80" viewBox="0 0 24 24"><path d="M12 2l8 3v6c0 5-3.4 9.4-8 11-4.6-1.6-8-6-8-11V5l8-3z" fill="#2f7fe0"/><path d="M8 12l3 3 5-6" stroke="#fff" stroke-width="2.2" fill="none" stroke-linecap="round"/></svg>InvestGuard</div><div class="s">Check an investment offer or a phone call before you pay</div><div class="f">B.Tech CSE major project · 2026–27</div></div>`);
  Element.prototype.scrollIntoView = function () {};
  const $ = (i) => document.getElementById(i);
  window.V = {
    cur(x, y, o) { const c = $('vcur'); c.style.transform = `translate(${x - 4}px,${y - 2}px)`; c.style.opacity = o; },
    rip(x, y, k) { const r = $('vrip'); r.style.left = x + 'px'; r.style.top = y + 'px'; r.style.opacity = k > 0 && k < 1 ? (1 - k) : 0; r.style.transform = `scale(${0.3 + k * 1.2})`; },
    cap(text, o) { const c = $('vcap'); if (c.textContent !== text) c.textContent = text; c.style.opacity = o; c.style.display = text ? 'block' : 'none'; },
    title(o) { $('vtitle').style.opacity = o; },
    capTop(on) { const c = $('vcap'); c.style.bottom = on ? 'auto' : '28px'; c.style.top = on ? '18px' : 'auto'; },
    center(sel) { const e = document.querySelector(sel); if (!e) return null; const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + Math.min(r.height / 2, 40)]; },
    top(sel) { return document.querySelector(sel).getBoundingClientRect().top + scrollY; },
  };
})();
"""

ease = lambda k: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, k)))
clicks_log = []   # (segment, t) for the soundtrack


async def site_page(b):
    pg = await b.new_page(viewport={"width": W, "height": H})
    await pg.clock.install()
    await pg.route("https://cdnjs.cloudflare.com/**", lambda r: r.fulfill(body=THREE, content_type="application/javascript"))
    await pg.route("https://fonts.googleapis.com/**", lambda r: r.fulfill(body=FONT_CSS, content_type="text/css"))
    await pg.route("https://fonts.gstatic.com/x/**", lambda r: r.fulfill(body=(FONTS / r.request.url.rsplit("/", 1)[1]).read_bytes(), content_type="font/woff2"))
    await pg.goto(SITE)
    await pg.clock.run_for(1500)
    await pg.evaluate(HELPERS)
    await pg.evaluate("document.fonts.ready")
    await pg.clock.run_for(500)
    return pg


class Seg:
    """A timeline for one filmed stretch of the website."""
    def __init__(self, name, dur, speed=1.0, setup=None):
        self.name, self.dur, self.speed, self.setup = name, dur, speed, setup
        self.scrolls, self.path, self.clicks, self.caps, self.calls, self.title, self.top = [], [], [], [], [], None, False

    def scroll(self, t0, t1, y0, y1): self.scrolls.append((t0, t1, y0, y1)); return self
    def move(self, t, target): self.path.append((t, target)); return self
    def click(self, t, sel): self.clicks.append([t, sel, None]); return self
    def cap(self, t0, t1, text): self.caps.append((t0, t1, text)); return self
    def call(self, t, js): self.calls.append([t, js, False]); return self


async def resolve(pg, target):
    if isinstance(target, tuple): return target
    p = await pg.evaluate("(s)=>V.center(s)", target)
    return tuple(p) if p else (W / 2, H / 2)


async def y_of(pg, y):
    if isinstance(y, (int, float)): return y
    sel, dy = y
    return await pg.evaluate("(s)=>V.top(s)", sel) + dy


async def shoot(pg, seg, ff, stills=None):
    if seg.setup: await pg.evaluate(seg.setup)
    await pg.evaluate(f"V.capTop({str(seg.top).lower()})")
    sc = []
    for t0, t1, y0, y1 in seg.scrolls: sc.append((t0, t1, await y_of(pg, y0), await y_of(pg, y1)))
    n, acc, ripple = round(seg.dur * FPS), 0.0, None
    for f in range(n):
        t = f / FPS
        for t0, t1, y0, y1 in sc:
            if t0 <= t <= t1 + 1 / FPS: await pg.evaluate(f"scrollTo(0,{y0 + (y1 - y0) * ease((t - t0) / max(1e-3, t1 - t0))})")
        for c in seg.calls:
            if not c[2] and t >= c[0]: await pg.evaluate(c[1]); c[2] = True
        if seg.path:   # pointer: glide between waypoints
            pts = seg.path; i = max([k for k, p in enumerate(pts) if p[0] <= t] or [0])
            a = await resolve(pg, pts[i][1]); bpt = await resolve(pg, pts[min(i + 1, len(pts) - 1)][1])
            span = (pts[i + 1][0] - pts[i][0]) if i + 1 < len(pts) else 1
            k = ease((t - pts[i][0]) / max(0.2, span * 0.8)) if i + 1 < len(pts) and t >= pts[i][0] else (1 if t >= pts[0][0] else 0)
            x, y = a[0] + (bpt[0] - a[0]) * k, a[1] + (bpt[1] - a[1]) * k
            await pg.evaluate(f"V.cur({x},{y},{min(1, max(0, (t - pts[0][0]) / 0.3))})")
        for c in seg.clicks:
            if c[2] is None and t >= c[0]:
                x, y = await resolve(pg, c[1]); await pg.mouse.click(x, y); c[2] = (x, y); ripple = (t, x, y); clicks_log.append((seg.name, t))
        if ripple: await pg.evaluate(f"V.rip({ripple[1]},{ripple[2]},{(t - ripple[0]) / 0.5})")
        text, o = "", 0
        for t0, t1, s in seg.caps:
            if t0 <= t <= t1: text, o = s, min(1, (t - t0) / 0.3, (t1 - t) / 0.3)
        await pg.evaluate(f"V.cap({text!r},{o})")
        if seg.title: await pg.evaluate(f"V.title({seg.title(t)})")
        acc += 1000 / FPS * seg.speed; step = int(acc); acc -= step
        await pg.clock.run_for(step)
        buf = await pg.screenshot(type="jpeg", quality=92)
        if stills is not None:
            if any(abs(t - s) < 0.5 / FPS for s in stills): (OUT / f"still_{seg.name}_{t:04.1f}.jpg").write_bytes(buf)
        else: ff.stdin.write(buf)


def encoder(name, dur):
    tmp = OUT / f"{name}.part.mp4"
    vf = f"fade=t=in:st=0:d=0.3,fade=t=out:st={dur - 0.35:.2f}:d=0.35"
    return subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-", "-vf", vf, *ENC, str(tmp)], stdin=subprocess.PIPE), tmp


def finish(ff, tmp, name):
    ff.stdin.close()
    if ff.wait() == 0: os.replace(tmp, OUT / f"{name}.mp4"); return True
    return False


# ---------------- the segments ----------------
def segments():
    S = {}
    s = Seg("intro", 6.0, setup="scrollTo(0,0)")
    s.title = lambda t: 1 - ease((t - 2.3) / 0.8)
    s.cap(3.1, 6.0, "A website that checks investment offers and phone calls for the warning signs of a scam.")
    S["intro"] = s

    s = Seg("backend", 22.0, speed=1.5, setup="scrollTo(0,96)"); s.top = True
    s.move(0.0, (1000, 660)).move(0.8, '[data-flow="message"]').click(1.0, '[data-flow="message"]')
    s.move(12.6, '[data-flow="message"]').move(13.5, '[data-flow="call"]').click(14.0, '[data-flow="call"]').move(15.2, (1210, 520))
    s.cap(0.3, 6.5, "The home page shows what happens inside the backend when you check something.")
    s.cap(6.6, 13.3, "A data packet moves through six stages: input, extract, checks, official lists, verify and risk engine.")
    s.cap(13.5, 22.0, "Each stage shows what the real checker found. It works the same for payments, websites and phone calls.")
    S["backend"] = s

    s = Seg("checks", 9.0)
    s.scroll(0, 0, ("#how", 60), ("#how", 60)).scroll(0.6, 8.6, ("#how", 60), ("#how", 2080))
    s.cap(0.3, 9.0, "Six checks, each shown in 3D with a real example of a safe and a risky case.")
    S["checks"] = s

    s = Seg("caller", 7.0)
    s.scroll(0, 0, ("#call", 0), ("#call", 0))
    s.cap(0.3, 7.0, "Unknown caller? Where the number is from, the 1600 rule for banks, the name your phone showed, and what they asked for.")
    S["caller"] = s

    msg = "Guaranteed 5% daily returns! Pay Rs 10,000 to rakesh.k8@okaxis and join our VIP group today."
    s = Seg("checker", 22.0, setup="document.getElementById('text').value=''")
    s.scroll(0, 0, ("#check", 70), ("#check", 70))
    for k in range(0, 61):
        s.call(0.9 + k * 0.05, f"(()=>{{const e=document.getElementById('text');e.value={msg[:round(len(msg) * k / 60)]!r};e.dispatchEvent(new Event('input',{{bubbles:true}}))}})()")
    s.move(0.0, (700, 640)).move(0.5, "#text")
    s.scroll(4.2, 5.2, ("#check", 70), ("#check", 470)).move(5.0, "#form .go").click(5.7, "#form .go")
    s.scroll(6.3, 7.3, ("#check", 470), ("#report", -24)).move(7.4, (760, 300))
    s.scroll(13.0, 13.8, ("#report", -24), ("#check", 150)).move(14.0, "#tab-call").click(14.4, "#tab-call")
    s.move(15.1, '[data-cfill="known"]').click(15.6, '[data-cfill="known"]').move(16.6, (1060, 420))
    s.cap(0.3, 5.7, "Paste a message, UPI ID, website or app name, then press Check.")
    s.cap(6.0, 13.2, "The report gives a risk score and lists every warning sign with its points, and what to do next.")
    s.cap(13.6, 22.0, "Someone you know calling from a new number? InvestGuard compares it with the number you saved.")
    s.call(13.55, "V.capTop(true)")
    S["checker"] = s
    return S


CARD_SEGS = {"problem": 7.5, "limits": 8.0, "outro": 5.5}
CLIPS = [(6.3, 11.6), (13.6, 19.0), (21.0, 26.6), (27.3, 31.8), (34.6, 40.2)]
ORDER = ["intro", "problem", "film", "backend", "checks", "caller", "checker", "limits", "outro"]


def make_film_clips():
    parts, labels = [], []
    for i, (a, z) in enumerate(CLIPS):
        d = z - a
        parts.append(f"[0:v]trim={a}:{z},setpts=PTS-STARTPTS,fade=t=in:st=0:d=0.25,fade=t=out:st={d - 0.25:.2f}:d=0.25[v{i}]"); labels.append(f"[v{i}]")
    fc = ";".join(parts) + ";" + "".join(labels) + f"concat=n={len(CLIPS)}:v=1:a=0[out]"
    tmp = OUT / "film.part.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(FILM), "-filter_complex", fc, "-map", "[out]", *ENC, str(tmp)], check=True)
    os.replace(tmp, OUT / "film.mp4"); print("film clips ok", flush=True)


async def main():
    args = sys.argv[1:]
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        S = segments()
        if args and args[0] == "--frames":
            name, stills = args[1], [float(x) for x in args[2:]]
            if name in CARD_SEGS:
                pg = await b.new_page(viewport={"width": W, "height": H}); await pg.goto(CARDS); await pg.wait_for_function("window.ready === true")
                for t in stills:
                    await pg.evaluate(f"renderAt('{name}',{t},{CARD_SEGS[name]})"); (OUT / f"still_{name}_{t:04.1f}.jpg").write_bytes(await pg.screenshot(type="jpeg", quality=92))
            else:
                pg = await site_page(b); await shoot(pg, S[name], None, stills)
            await b.close(); return
        todo = args or ORDER
        for name in todo:
            t0 = time.time()
            if name == "film": make_film_clips(); continue
            if name in CARD_SEGS:
                d = CARD_SEGS[name]; ff, tmp = encoder(name, d)
                pg = await b.new_page(viewport={"width": W, "height": H}); await pg.goto(CARDS); await pg.wait_for_function("window.ready === true")
                for f in range(round(d * FPS)):
                    await pg.evaluate(f"renderAt('{name}',{f / FPS},{d})"); ff.stdin.write(await pg.screenshot(type="jpeg", quality=92))
                await pg.close()
            else:
                pg = await site_page(b); seg = S[name]; ff, tmp = encoder(name, seg.dur)
                await shoot(pg, seg, ff); await pg.close()
            print(name, "ok" if finish(ff, tmp, name) else "FAILED", f"{time.time() - t0:.0f}s", flush=True)
        await b.close()
    if not args:
        (OUT / "list.txt").write_text("".join(f"file '{OUT / n}.mp4'\n" for n in ORDER))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(OUT / "list.txt"), "-c", "copy", str(OUT / "explainer-silent.mp4")], check=True)
        (OUT / "clicks.txt").write_text("\n".join(f"{n} {t:.3f}" for n, t in clicks_log))
        print("joined", flush=True)

asyncio.run(main())
