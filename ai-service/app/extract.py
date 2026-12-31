"""Entity extraction: UPI IDs, URLs, phone numbers, SEBI registration numbers, app hints.

Everything here is pattern-based and deterministic, so each extracted item can be
shown to the user with the exact text it came from.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from urllib.parse import urlparse

# UPI IDs look like name@handle. Emails also contain "@", so we exclude anything
# whose handle has a dot followed by a TLD-like suffix (gmail.com, example.in).
UPI_RE = re.compile(r"\b([a-zA-Z0-9][a-zA-Z0-9.\-_]{1,255})@([a-zA-Z][a-zA-Z0-9]{1,63})\b(?!\.[a-zA-Z])")

URL_RE = re.compile(
    r"\b((?:https?://|www\.)[^\s<>\"']+|(?:bit\.ly|is\.gd|t\.ly|cutt\.ly|rb\.gy|s\.id|v\.gd|u\.to|t\.co|lnkd\.in|surl\.li|clck\.ru|ow\.ly|tiny\.cc|goo\.gl|rebrand\.ly)/[^\s<>\"']+|(?:[a-z0-9-]+\.)+(?:com|in|net|org|io|co|app|xyz|top|online|site|info|live|life|world|vip|club|pro|biz|me|cc)(?:/[^\s<>\"']*)?)",
    re.IGNORECASE,
)

# Indian mobile numbers: optional +91 or 0, then 10 digits starting 6-9.
PHONE_RE = re.compile(r"(?<!\d)(?:\+91[\s-]?|0)?([6-9]\d{4}[\s-]?\d{5})(?!\d)")

# SEBI registration number prefixes we recognise. INA: investment adviser,
# INH: research analyst, INZ: stock broker, INP: portfolio manager.
SEBI_REG_RE = re.compile(r"\b(IN[AHZP])\s?-?\s?(\d{9})\b", re.IGNORECASE)
SEBI_PREFIX = {"INA": "investment_adviser", "INH": "research_analyst", "INZ": "stock_broker", "INP": "portfolio_manager"}

APK_RE = re.compile(r"\.apk\b|download\s+(?:the\s+)?apk|apk\s+download", re.IGNORECASE)
APP_HINT_RE = re.compile(
    r"(?:download|install|use)\s+(?:our\s+|the\s+)?(?:app\s+)?[\"']?([A-Z][A-Za-z0-9 ]{2,30}?)[\"']?\s+(?:app|application)\b"
)

# Claims of SEBI registration or approval, in English, Hindi and Telugu.
SEBI_CLAIM_RE = re.compile(
    r"sebi\s*(?:-|\s)?(?:registered|regd|approved|certified|authori[sz]ed|licensed)|"
    r"सेबी\s*(?:पंजीकृत|रजिस्टर्ड|मान्यता)|సెబీ\s*(?:రిజిస్టర్డ్|నమోదిత|ఆమోదం)",
    re.IGNORECASE,
)

# Payment links and app intents: upi://pay?pa=...&pn=...&am=..., also PhonePe, Paytm, GPay and BHIM schemes.
UPI_LINK_RE = re.compile(r"(?:upi|phonepe|paytmmp|gpay|tez|bhim)://[^\s<>\"']+", re.IGNORECASE)

# Rupee amounts: ₹5,000, Rs. 5000, INR 5000, 5000 rupees, Hindi रु/रुपये, Telugu రూ/రూపాయలు.
AMOUNT_RE = re.compile(
    r"(?:₹|(?<![a-z])rs\.?|(?<![a-z])inr|रु\.?|రూ\.?)\s*(\d[\d,]*(?:\.\d{1,2})?)|(\d[\d,]*(?:\.\d{1,2})?)\s*(?:rupees|/-|रुपये|రూపాయలు)",
    re.IGNORECASE,
)

EMAIL_DOMAINS = {"gmail", "yahoo", "outlook", "hotmail", "rediffmail", "icloud", "proton"}


@dataclass
class Span:
    text: str
    start: int
    end: int


@dataclass
class Entities:
    upi_ids: list[Span] = field(default_factory=list)
    urls: list[Span] = field(default_factory=list)
    phones: list[Span] = field(default_factory=list)
    sebi_reg_nos: list[dict] = field(default_factory=list)
    apk_links: list[Span] = field(default_factory=list)
    app_names: list[Span] = field(default_factory=list)
    sebi_claims: list[Span] = field(default_factory=list)
    upi_links: list[Span] = field(default_factory=list)
    amounts: list[Span] = field(default_factory=list)

    def to_dict(self) -> dict:
        span = lambda s: {"text": s.text, "start": s.start, "end": s.end}  # noqa: E731
        return {
            "upi_ids": [span(s) for s in self.upi_ids],
            "urls": [span(s) for s in self.urls],
            "phones": [span(s) for s in self.phones],
            "sebi_reg_nos": self.sebi_reg_nos,
            "apk_links": [span(s) for s in self.apk_links],
            "app_names": [span(s) for s in self.app_names],
            "sebi_claims": [span(s) for s in self.sebi_claims],
            "upi_links": [span(s) for s in self.upi_links],
            "amounts": [span(s) for s in self.amounts],
        }


def _dedupe(spans: list[Span]) -> list[Span]:
    seen, out = set(), []
    for s in spans:
        key = s.text.lower()
        if key not in seen:
            seen.add(key)
            out.append(s)
    return out


def normalise_url(raw: str) -> str:
    raw = raw.strip().rstrip(".,);]")
    if not re.match(r"^https?://", raw, re.IGNORECASE):
        raw = "http://" + raw
    return raw


def domain_of(url: str) -> str:
    host = urlparse(normalise_url(url)).hostname or ""
    return host.lower().removeprefix("www.")


def extract(text: str) -> Entities:
    ents = Entities()
    if not text:
        return ents

    for m in UPI_RE.finditer(text):
        handle = m.group(2).lower()
        if handle in EMAIL_DOMAINS:
            continue
        ents.upi_ids.append(Span(m.group(0), m.start(), m.end()))

    for m in UPI_LINK_RE.finditer(text):
        ents.upi_links.append(Span(m.group(0).rstrip(".,);]"), m.start(), m.end()))
    link_spans = [(s.start, s.end) for s in ents.upi_links]

    upi_spans = [(s.start, s.end) for s in ents.upi_ids]
    for m in URL_RE.finditer(text):
        # A UPI ID like abc.brk@validhdfc must not also count as a URL, nor may text inside a upi:// link.
        if any(a <= m.start() < b for a, b in upi_spans + link_spans):
            continue
        ents.urls.append(Span(m.group(0).rstrip(".,);]"), m.start(), m.end()))

    for m in PHONE_RE.finditer(text):
        ents.phones.append(Span(m.group(0).strip(), m.start(), m.end()))

    for m in SEBI_REG_RE.finditer(text):
        prefix = m.group(1).upper()
        ents.sebi_reg_nos.append(
            {"text": m.group(0), "reg_no": prefix + m.group(2), "type": SEBI_PREFIX[prefix], "start": m.start(), "end": m.end()}
        )

    for m in APK_RE.finditer(text):
        ents.apk_links.append(Span(m.group(0), m.start(), m.end()))
    for u in ents.urls:
        if u.text.lower().split("?")[0].endswith(".apk"):
            ents.apk_links.append(u)

    for m in APP_HINT_RE.finditer(text):
        ents.app_names.append(Span(m.group(1).strip(), m.start(1), m.end(1)))

    for m in AMOUNT_RE.finditer(text):
        ents.amounts.append(Span(m.group(1) or m.group(2), m.start(), m.end()))

    for m in SEBI_CLAIM_RE.finditer(text):
        ents.sebi_claims.append(Span(m.group(0), m.start(), m.end()))

    ents.upi_ids = _dedupe(ents.upi_ids)
    ents.urls = _dedupe(ents.urls)
    ents.phones = _dedupe(ents.phones)
    ents.apk_links = _dedupe(ents.apk_links)
    ents.app_names = _dedupe(ents.app_names)
    ents.upi_links = _dedupe(ents.upi_links)
    ents.amounts = _dedupe(ents.amounts)
    return ents
