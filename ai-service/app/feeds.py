"""Public phishing lists, checked live for links in a message.

Lists used (all free):
- OpenPhish community feed: phishing URLs, refreshed by OpenPhish about every 12 hours.
  https://openphish.com/feed.txt
- Phishing.Database active domains (MIT licence): domains its tests found serving phishing.
  https://phish.co.za/latest/phishing-domains-ACTIVE.txt
- URLhaus (abuse.ch): malware-download URLs. Only used when URLHAUS_AUTH_KEY is set, because
  abuse.ch requires a free Auth-Key for every API call since 30 June 2025.

A copy of each list is kept in memory for six hours and on disk as a fallback. A list that
cannot be loaded is reported as "failed": the report then says the link was not checked
against it, instead of implying the link is clean.
"""
from __future__ import annotations

import os
import re
import time
from pathlib import Path
from urllib.parse import urlsplit

import httpx

from .lookalike import registrable

FEEDS = (
    {"id": "openphish", "name": "OpenPhish", "url": "https://openphish.com/feed.txt", "kind": "url"},
    {"id": "phishing_database", "name": "Phishing.Database", "url": "https://phish.co.za/latest/phishing-domains-ACTIVE.txt", "kind": "domain"},
)
URLHAUS_URL = "https://urlhaus-api.abuse.ch/v1/url/"
REFRESH_S = 6 * 3600
STALE_OK_S = 48 * 3600
TIMEOUT_S = 8.0
MAX_BYTES = 40_000_000
CACHE_DIR = Path(__file__).resolve().parent.parent / "data" / "feeds"

_cache: dict[str, dict] = {}
# A line that is not a link or a domain (an HTML error page served as the list, say) is ignored.
DOMAIN_LINE = re.compile(r"^[a-z0-9-]+(?:\.[a-z0-9-]+)*\.[a-z]{2,63}$")


def norm_url(u: str) -> str:
    """Lower-case scheme and host, drop the fragment and a trailing slash, keep path and query."""
    try:
        p = urlsplit(u.strip())
    except ValueError:
        return ""
    host = (p.hostname or "").lower().removeprefix("www.")
    if not host:
        return ""
    path = p.path.rstrip("/")
    return f"{host}{path}" + (f"?{p.query}" if p.query else "")


def _parse(feed: dict, text: str) -> set[str]:
    out = set()
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if feed["kind"] == "url":
            if re.match(r"^https?://\S+$", line, re.IGNORECASE):
                n = norm_url(line)
                if n:
                    out.add(n)
        else:
            d = line.lower().removeprefix("www.").rstrip(".")
            if DOMAIN_LINE.match(d):
                out.add(d)
    return out


def _load(feed: dict, client: httpx.Client, now: float) -> dict:
    entry = _cache.get(feed["id"])
    if entry and now - entry["at"] < REFRESH_S and entry["items"]:
        return entry
    path = CACHE_DIR / f"{feed['id']}.txt"
    try:
        resp = client.get(feed["url"], timeout=TIMEOUT_S, follow_redirects=True)
        resp.raise_for_status()
        text = resp.text[:MAX_BYTES]
        items = _parse(feed, text)
        if not items:
            raise ValueError("empty list")
        try:
            CACHE_DIR.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        except OSError:
            pass
        entry = {"at": now, "items": items, "status": "ok"}
    except (httpx.HTTPError, ValueError):
        if entry and entry["items"]:
            entry = {**entry, "status": "ok (earlier copy)"}
        elif path.exists() and now - path.stat().st_mtime < STALE_OK_S:
            entry = {"at": path.stat().st_mtime, "items": _parse(feed, path.read_text(encoding="utf-8")), "status": "ok (saved copy)"}
        else:
            entry = {"at": now - REFRESH_S + 600, "items": set(), "status": "failed"}  # retry in 10 minutes
    _cache[feed["id"]] = entry
    return entry


def _host_candidates(host: str) -> list[str]:
    """The host and its parent domains, but never above the registrable domain (so never 'github.io' or 'co.in')."""
    host = host.lower().removeprefix("www.")
    _, reg = registrable(host)
    out, h = [], host
    while h and len(h) >= len(reg):
        out.append(h)
        if h == reg or "." not in h:
            break
        h = h.split(".", 1)[1]
    return out


def _urlhaus(url: str, client: httpx.Client, key: str) -> tuple[dict | None, str]:
    try:
        resp = client.post(URLHAUS_URL, data={"url": url}, headers={"Auth-Key": key}, timeout=TIMEOUT_S)
        data = resp.json()
    except (httpx.HTTPError, ValueError):
        return None, "lookup failed"
    if data.get("query_status") == "ok":
        return {"feed": "URLhaus", "match": "url", "detail": data.get("threat") or "malware_download", "source": data.get("urlhaus_reference") or "https://urlhaus.abuse.ch/"}, "ok"
    return None, "ok" if data.get("query_status") == "no_results" else f"answered {data.get('query_status')}"


def check(urls: list[str], genuine: set[str] | None = None, client: httpx.Client | None = None, now: float | None = None) -> tuple[list[dict], dict]:
    """Check one or more URLs (for example the link and where it redirects) against every list.
    Returns (matches, status by list). A genuine domain is never reported as a match."""
    now = now or time.time()
    own = client is None
    client = client or httpx.Client(headers={"User-Agent": "InvestGuard-checker/0.1 (+academic project)"})
    matches: list[dict] = []
    status: dict[str, str] = {}
    try:
        for feed in FEEDS:
            entry = _load(feed, client, now)
            status[feed["name"]] = entry["status"]
            if not entry["items"]:
                continue
            for u in urls:
                n = norm_url(u)
                host = n.split("/", 1)[0].split("?", 1)[0]
                if not host or (genuine and registrable(host)[1] in genuine):
                    continue
                hit = None
                if feed["kind"] == "url":
                    if n in entry["items"]:
                        hit = "url"
                else:
                    if any(h in entry["items"] for h in _host_candidates(host)):
                        hit = "domain"
                if hit and not any(m["feed"] == feed["name"] for m in matches):
                    matches.append({"feed": feed["name"], "match": hit, "source": feed["url"]})
        key = os.environ.get("URLHAUS_AUTH_KEY", "")
        if key:
            for u in urls[:2]:
                m, st = _urlhaus(u, client, key)
                status["URLhaus"] = st
                if m and not any(x["feed"] == "URLhaus" for x in matches):
                    matches.append(m)
        else:
            status["URLhaus"] = "not configured"
    finally:
        if own:
            client.close()
    return matches, status
