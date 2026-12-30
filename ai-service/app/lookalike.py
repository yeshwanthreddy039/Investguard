"""Lookalike-domain and brand-impersonation detection, all local.

Techniques: punycode decoding, a homoglyph "skeleton", Levenshtein distance on
the registrable label, and brand-name-plus-extra-words patterns such as
zerodha-support-desk.com.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "genuine_domains.json"

REGULATOR_TOKENS = {"sebi": "sebi.gov.in", "rbi": "rbi.org.in", "nse": "nseindia.com", "bse": "bseindia.com", "nseindia": "nseindia.com", "bseindia": "bseindia.com"}

SECOND_LEVEL = {"co.in", "gov.in", "org.in", "net.in", "ac.in", "firm.in", "gen.in", "ind.in", "co.uk"}

# Characters scammers swap in. Cyrillic and Greek lookalikes map to Latin.
HOMOGLYPHS = str.maketrans(
    {
        "0": "o", "1": "l", "3": "e", "5": "s", "7": "t", "@": "a", "$": "s",
        "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "х": "x", "у": "y", "і": "i", "ј": "j",
        "ο": "o", "α": "a", "ν": "v", "τ": "t", "ι": "i",
    }
)


@lru_cache(maxsize=1)
def _genuine() -> tuple[tuple[str, ...], tuple[str, ...]]:
    raw = json.loads(DATA.read_text(encoding="utf-8"))
    return tuple(d.lower() for d in raw["domains"]), tuple(b.lower() for b in raw["brands"])


def decode_idn(domain: str) -> str:
    try:
        return domain.encode("ascii").decode("idna") if "xn--" in domain else domain
    except UnicodeError:
        return domain


def skeleton(s: str) -> str:
    s = s.lower().translate(HOMOGLYPHS)
    return s.replace("rn", "m").replace("vv", "w").replace("-", "").replace("_", "").replace(" ", "")


def registrable(domain: str) -> tuple[str, str]:
    """Return (label, registrable_domain): ('zerodha', 'zerodha.com')."""
    parts = domain.lower().strip(".").split(".")
    if len(parts) >= 3 and ".".join(parts[-2:]) in SECOND_LEVEL:
        return parts[-3], ".".join(parts[-3:])
    if len(parts) >= 2:
        return parts[-2], ".".join(parts[-2:])
    return domain, domain


def levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


@dataclass
class LookalikeResult:
    domain: str
    is_genuine: bool
    lookalike_of: str | None
    reason: str | None

    def to_dict(self) -> dict:
        return self.__dict__.copy()


def check_domain(domain: str) -> LookalikeResult:
    domain = decode_idn(domain.lower().removeprefix("www."))
    genuine_domains, _ = _genuine()
    label, reg = registrable(domain)

    for g in genuine_domains:
        if reg == g or domain.endswith("." + g):
            return LookalikeResult(domain, True, None, None)

    # Regulator names inside someone else's domain (sebi-help-desk.com) are
    # always suspicious: only the regulator's own domain is genuine.
    tokens = set(re.split(r"[-_.]", label.lower()))
    for reg_token, reg_domain in REGULATOR_TOKENS.items():
        if reg_token in tokens:
            return LookalikeResult(domain, False, reg_domain, "uses a regulator's name in another domain")

    sk = skeleton(label)
    for g in genuine_domains:
        g_label, _ = registrable(g)
        g_sk = skeleton(g_label)
        if len(g_label) < 4:
            continue
        if sk == g_sk:
            return LookalikeResult(domain, False, g, "swaps look-alike characters")
        max_edits = 2 if len(g_label) >= 8 else 1
        if len(g_label) >= 5 and levenshtein(sk, g_sk) <= max_edits:
            return LookalikeResult(domain, False, g, "differs by one or two letters")
        if len(g_label) >= 5 and g_sk in sk:
            return LookalikeResult(domain, False, g, "adds words to a real brand name")
    return LookalikeResult(domain, False, None, None)


def brand_in(text: str) -> str | None:
    """Return the first well-known brand named in an app or company name.

    Short brands (3 letters, such as NSE) must appear as a whole word, so that
    'license' does not match 'nse'.
    """
    _, brands = _genuine()
    sk = skeleton(text)
    words = set(re.findall(r"[a-z0-9]+", text.lower().translate(HOMOGLYPHS)))
    for b in sorted(brands, key=len, reverse=True):
        if len(b) <= 3:
            if b in words:
                return b
        elif skeleton(b) in sk:
            return b
    return None
