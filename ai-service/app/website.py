"""Network checks for a website: domain age by RDAP, Google Safe Browsing, and a
safe fetch for HTTPS, redirects and page text. Each check reports its own status
so the report can say exactly what could and could not be checked.
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

import httpx

from . import feeds
from .lookalike import _genuine, registrable
from .net import TIMEOUT_S, safe_fetch
from .rules import run_rules

BOOTSTRAP_URL = "https://data.iana.org/rdap/dns.json"
BOOTSTRAP_CACHE = Path(__file__).resolve().parent.parent / "data" / "rdap_dns.json"
SAFE_BROWSING_URL = "https://safebrowsing.googleapis.com/v4/threatMatches:find"
THREATS = ["MALWARE", "SOCIAL_ENGINEERING", "UNWANTED_SOFTWARE", "POTENTIALLY_HARMFUL_APPLICATION"]


def rdap_base_for(domain: str, bootstrap: dict) -> str | None:
    tld = domain.rsplit(".", 1)[-1].lower()
    for tlds, urls in bootstrap.get("services", []):
        if tld in tlds and urls:
            https = [u for u in urls if u.startswith("https://")]
            return (https or urls)[0]
    return None


def load_bootstrap(client: httpx.Client) -> dict:
    try:
        data = client.get(BOOTSTRAP_URL, timeout=TIMEOUT_S).json()
        BOOTSTRAP_CACHE.write_text(json.dumps(data), encoding="utf-8")
        return data
    except (httpx.HTTPError, ValueError, OSError):
        if BOOTSTRAP_CACHE.exists():
            return json.loads(BOOTSTRAP_CACHE.read_text(encoding="utf-8"))
        return {}


def registration_date(rdap_json: dict) -> datetime | None:
    for ev in rdap_json.get("events", []):
        if ev.get("eventAction") == "registration" and ev.get("eventDate"):
            return datetime.fromisoformat(ev["eventDate"].replace("Z", "+00:00"))
    return None


def domain_age_days(domain: str, client: httpx.Client, now: datetime | None = None) -> tuple[int | None, str]:
    _, reg = registrable(domain)
    base = rdap_base_for(reg, load_bootstrap(client))
    if not base:
        return None, "no RDAP service for this domain ending"
    try:
        resp = client.get(base.rstrip("/") + "/domain/" + reg, timeout=TIMEOUT_S, headers={"Accept": "application/rdap+json"})
        if resp.status_code != 200:
            return None, f"RDAP answered {resp.status_code}"
        when = registration_date(resp.json())
    except (httpx.HTTPError, ValueError):
        return None, "RDAP lookup failed"
    if not when:
        return None, "RDAP record has no registration date"
    now = now or datetime.now(timezone.utc)
    return max(0, (now - when).days), "ok"


def safe_browsing(url: str, client: httpx.Client, api_key: str | None = None) -> tuple[str | None, str]:
    key = api_key if api_key is not None else os.environ.get("SAFE_BROWSING_API_KEY", "")
    if not key:
        return None, "not configured"
    body = {
        "client": {"clientId": "investguard-academic", "clientVersion": "0.1"},
        "threatInfo": {"threatTypes": THREATS, "platformTypes": ["ANY_PLATFORM"], "threatEntryTypes": ["URL"], "threatEntries": [{"url": url}]},
    }
    try:
        resp = client.post(SAFE_BROWSING_URL, params={"key": key}, json=body, timeout=TIMEOUT_S)
        resp.raise_for_status()
        matches = resp.json().get("matches", [])
    except (httpx.HTTPError, ValueError):
        return None, "lookup failed"
    return (matches[0].get("threatType") if matches else None), "ok"


def gather_facts(url: str, domain: str, client: httpx.Client | None = None, resolver=None) -> dict:
    own = client is None
    client = client or httpx.Client(follow_redirects=False)
    try:
        fetched = safe_fetch(url, client=client, **({"resolver": resolver} if resolver else {}))
        # After a redirect to another domain (a link shortener, say) the age that matters is where the link lands.
        age_domain = fetched.final_domain if not fetched.error and fetched.final_domain and fetched.final_domain != domain and not fetched.final_domain.endswith("." + domain) else domain
        age, age_status = domain_age_days(age_domain, client)
        threat, sb_status = safe_browsing(url, client)
        checked = [url] + ([fetched.final_url] if fetched.final_url and fetched.final_url != url else [])
        feed_matches, feed_status = feeds.check(checked, set(_genuine()[0]), client)
    finally:
        if own:
            client.close()
    page_signs = sorted({h.code for h in run_rules(fetched.text) if h.weight}) if fetched.text else []
    facts: dict = {"age_days": age, "age_domain": age_domain, "safe_browsing_threat": threat, "page_signs": page_signs, "feed_matches": feed_matches, "redirects": fetched.redirects[:5]}
    if not fetched.error:
        facts["https"] = fetched.https
        facts["final_domain"] = fetched.final_domain
    facts["status"] = {"fetch": fetched.error or "ok", "rdap": age_status, "safe_browsing": sb_status, "feeds": feed_status}
    return facts
