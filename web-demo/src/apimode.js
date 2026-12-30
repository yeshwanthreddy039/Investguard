
// When this site is served by the InvestGuard API, checks run on the server too (adding domain age
// and Google Safe Browsing) and are saved for signed-in users. On its own the page works without it.
let apiOn = false;
const apiToken = () => { try { return localStorage.getItem("ig-token"); } catch (e) { return null; } };
if (/^https?:$/.test(location.protocol)) fetch("/api/health").then((r) => (r.ok ? r.json() : null)).then((h) => { if (h && h.status === "ok") { apiOn = true; $("acctLink").hidden = false; $("bbAcct").hidden = false; $("bbHelp").hidden = true; } }).catch(() => {});
const localRun = run;
run = function (quiet) {
  localRun(quiet);
  if (!apiOn || quiet || !lastInput) return;
  const sent = lastInput, t = apiToken();
  fetch("/api/analyze", { method: "POST", headers: { "content-type": "application/json", ...(t ? { authorization: "Bearer " + t } : {}) },
    body: JSON.stringify({ ...sent, language: lang, user_checks: Object.entries(checks).map(([portal, result]) => ({ portal, result })) }) })
    .then((r) => (r.ok ? r.json() : null))
    .then((r) => { if (!r || r.error || lastInput !== sent) return; last = r; render(r); if (customInfo) customInfo.r = r; });
};
