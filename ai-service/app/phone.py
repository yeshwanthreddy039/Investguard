"""Coarse origin of a phone number: country, number type, and the city of an
Indian landline. Never the owner's name or a person's location.

Sources for the special series: TRAI Direction of 19 Nov 2025 reserves the
1600 series for service and transactional calls by government and BFSI
entities (banks, mutual funds, stockbrokers and others).
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "phone_data.json"


@lru_cache(maxsize=1)
def _data() -> dict:
    return json.loads(DATA.read_text(encoding="utf-8"))


def digits_only(raw: str) -> str:
    return re.sub(r"[^\d+]", "", raw or "")


def analyze_number(raw: str) -> dict:
    d = _data()
    # A leading 0, an STD code and then a space or dash ("0870 2345678",
    # "040-23456789") marks a landline. Without the separator, a 0 + 10 digit
    # number starting 6-9 is read as a mobile, which is how most people write them.
    m = re.match(r"^\s*(?:\+91[\s-]?|0)(\d{2,4})[\s-]", raw or "")
    if m and m.group(1) in d["std_codes"]:
        nat = re.sub(r"\D", "", raw)[-10:]
        return {"kind": "indian_landline", "country": "India", "country_code": "+91", "region": d["std_codes"][m.group(1)], "national": nat}
    s = digits_only(raw)
    if not s or len(re.sub(r"\D", "", s)) < 3:
        return {"kind": "invalid", "country": None, "region": None, "national": None}
    international = s.startswith("+") or s.startswith("00")
    s = s.lstrip("+")
    if s.startswith("00"):
        s = s[2:]
    if not international:
        # Indian domestic forms: 10-digit mobile, 0 + STD + number, 1600xxxxxx, 1800xxxxxxx
        if s.startswith("0"):
            s = "91" + s[1:]
        elif len(s) == 10 and s[0] in "6789":
            s = "91" + s
        elif s.startswith(("1600", "1800")):
            s = "91" + s
        elif len(s) == 12 and s.startswith("91"):
            pass
        else:
            s = "91" + s
    for size in (3, 2, 1):
        cc = s[:size]
        if cc in d["countries"]:
            break
    else:
        return {"kind": "international", "country": "Unknown country", "region": None, "national": s}
    national = s[len(cc):]
    if cc != "91":
        return {"kind": "international", "country": d["countries"][cc], "country_code": "+" + cc, "region": None, "national": national}
    if national.startswith("1600"):
        return {"kind": "bfsi_service", "country": "India", "country_code": "+91", "region": None, "national": national}
    if national.startswith("1800"):
        return {"kind": "toll_free", "country": "India", "country_code": "+91", "region": None, "national": national}
    if len(national) == 10 and national[0] in "6789":
        return {"kind": "indian_mobile", "country": "India", "country_code": "+91", "region": None, "national": national}
    for size in (4, 3, 2):
        if national[:size] in d["std_codes"]:
            return {"kind": "indian_landline", "country": "India", "country_code": "+91", "region": d["std_codes"][national[:size]], "national": national}
    return {"kind": "indian_other", "country": "India", "country_code": "+91", "region": None, "national": national}


ORG_WORDS = re.compile(
    r"bank|ltd|limited|pvt|private|securities|broking|finance|financial|insurance|mutual|fund|capital|police|govt|government|sebi|rbi|"
    r"nse|bse|customs|telecom|courier|services|solutions|technologies|corp|inc|llp|bureau|department|ministry",
    re.IGNORECASE,
)


def looks_like_person(name: str) -> bool:
    """True when a CNAP name has no organisation words, so it is probably a person's own SIM."""
    name = (name or "").strip()
    return bool(name) and not ORG_WORDS.search(name)
