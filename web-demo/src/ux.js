
// Phone layout: bottom action bar, paste button, collapsible details, share result, table labels.
const moreFields = $("moreFields");
const wide = matchMedia("(min-width: 701px)");
if (moreFields && wide.matches) moreFields.open = true;
const openMore = () => { if (moreFields && ["upi", "url", "app", "pub", "adv"].some((id) => $(id).value.trim())) moreFields.open = true; };
const fillBase = fill;
fill = function (key) { fillBase(key); openMore(); };
openMore();

if (navigator.clipboard && navigator.clipboard.readText) {
  $("pasteBtn").hidden = false;
  $("pasteBtn").addEventListener("click", async () => {
    try {
      const txt = await navigator.clipboard.readText();
      if (txt && txt.trim()) { $("text").value = txt.slice(0, 5000); $("formErr").textContent = ""; $("text").focus(); }
    } catch (e) { $("formErr").textContent = T[lang].paste_err; }
  });
}

document.querySelectorAll("[data-go]").forEach((a) => a.addEventListener("click", () => setMode(a.dataset.go)));
const bbItems = { check: $("bbCheck"), story: $("bbLearn"), help: $("bbHelp") };
const markBar = (id) => document.querySelectorAll(".bbar a").forEach((a) => a.setAttribute("aria-current", String(a === id)));
if ("IntersectionObserver" in window) {
  const io = new IntersectionObserver((es) => es.forEach((e) => {
    if (!e.isIntersecting) return;
    if (e.target.id === "check") markBar(mode === "call" ? $("bbCall") : bbItems.check);
    else if (e.target.id === "story") markBar(bbItems.story);
    else if (e.target.id === "help") markBar($("bbAcct").hidden ? bbItems.help : null);
    else markBar(null);
  }), { rootMargin: "-40% 0px -50% 0px" });
  ["top", "story", "how", "call", "check", "new", "status", "help"].forEach((id) => $(id) && io.observe($(id)));
}
document.querySelectorAll(".bbar a").forEach((a) => a.addEventListener("click", () => markBar(a)));

// The on-screen keyboard pushes fixed bars up over the form: hide the bar while typing.
addEventListener("focusin", (e) => { if (e.target.matches("input, textarea, select")) document.documentElement.classList.add("kbd"); });
addEventListener("focusout", () => setTimeout(() => { if (!document.activeElement || !document.activeElement.matches("input, textarea, select")) document.documentElement.classList.remove("kbd"); }, 120));

// On phones, show the report from its top after a check.
["form", "callForm"].forEach((id) => $(id).addEventListener("submit", () => { if (!wide.matches) setTimeout(() => $("report").scrollIntoView({ block: "start" }), 60); }));

$("report").addEventListener("click", async (e) => {
  const b = e.target.closest("#shareRes"); if (!b || !last) return;
  const t = T[lang], r = last;
  const signs = r.evidence.filter((x) => x.kind === "warning" || x.kind === "official_match").slice(0, 4).map((x) => "- " + x.label[lang]).join("\n");
  const text = `${t.share_lead}: ${t.cats[r.category]} (${r.score}/100)\n${r.summary[lang]}${signs ? "\n" + signs : ""}`;
  const url = /^https?:$/.test(location.protocol) ? location.origin + location.pathname : undefined;
  if (navigator.share) { try { await navigator.share({ title: "InvestGuard", text, url }); return; } catch (err) { if (err && err.name === "AbortError") return; } }
  try { await navigator.clipboard.writeText(text + (url ? "\n" + url : "")); b.textContent = t.copied; setTimeout(() => { b.textContent = T[lang].share; }, 1800); } catch (err) {}
});

// Labels for the comparison table, shown on phones where the header row is hidden.
document.querySelectorAll("#new table").forEach((tb) => {
  const hs = [...tb.querySelectorAll("thead th")].map((th) => th.textContent.trim());
  tb.querySelectorAll("tbody tr").forEach((tr) => [...tr.children].forEach((td, i) => { if (i) td.dataset.label = hs[i]; }));
});
