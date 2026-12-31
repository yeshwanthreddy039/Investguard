// InvestGuard service worker: makes the site installable, opens it offline, and receives
// "Share to InvestGuard" from other apps. A share is kept only until the page picks it up.
const SHELL = "ig-shell-v4", SHARE = "ig-share";
const FILES = ["./", "index.html", "app.html", "manifest.webmanifest", "icons/icon-192.png", "icons/icon-512.png"];

self.addEventListener("install", (e) => { e.waitUntil(caches.open(SHELL).then((c) => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((keys) => Promise.all(keys.filter((k) => k.startsWith("ig-shell-") && k !== SHELL).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});

async function takeShare(request) {
  const form = await request.formData();
  const text = ["title", "text", "url"].map((k) => form.get(k)).filter((v) => typeof v === "string" && v.trim()).join("\n").slice(0, 5000);
  const image = form.get("image");
  const hasImage = image instanceof File && image.size > 0 && image.size <= 5 * 1024 * 1024;
  const cache = await caches.open(SHARE);
  if (hasImage) await cache.put("shared-image", new Response(image, { headers: { "content-type": image.type || "image/png" } }));
  await cache.put("shared", new Response(JSON.stringify({ text, image: hasImage, at: Date.now() }), { headers: { "content-type": "application/json" } }));
  return Response.redirect(new URL("./?shared=1#check", self.registration.scope).href, 303);
}

self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  if (url.origin !== location.origin) return;
  if (e.request.method === "POST" && url.pathname === new URL("./share", self.registration.scope).pathname) { e.respondWith(takeShare(e.request)); return; }
  if (e.request.method !== "GET" || url.pathname.includes("/api/") || url.pathname.includes("/media/")) return;
  if (e.request.mode === "navigate" || url.pathname.includes("/vendor/") || url.pathname.endsWith("/sebi.json") || FILES.some((f) => url.pathname === new URL(f, self.registration.scope).pathname)) {
    // Network first, so a new version shows at once; the saved copy only when offline.
    e.respondWith(fetch(e.request).then((r) => { if (r.ok) { const copy = r.clone(); caches.open(SHELL).then((c) => c.put(e.request, copy)); } return r; })
      .catch(() => caches.match(e.request, { ignoreSearch: true }).then((r) => r || caches.match("index.html"))));
  }
});
