"""Official-list snapshots (SEBI, RBI, NSE) and matching.

Snapshots are CSV files in data/snapshots. Matching is exact on registration
numbers and domains, and fuzzy (normalised similarity >= 0.88) on names.
"""
from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from difflib import SequenceMatcher
from functools import lru_cache
from pathlib import Path

SNAPSHOT_DIR = Path(__file__).resolve().parent.parent / "data" / "snapshots"
FILES = {"rbi": "rbi_alert_list.csv", "nse": "nse_cautions.csv", "sebi": "sebi_registered.csv"}
NAME_THRESHOLD = 0.88
STOP = {"pvt", "ltd", "private", "limited", "the", "llp", "india", "co", "company"}


def norm_name(s: str) -> str:
    words = re.findall(r"[a-z0-9]+", s.lower())
    return " ".join(w for w in words if w not in STOP)


def norm_site(s: str) -> str:
    s = s.lower().strip()
    s = re.sub(r"^https?://", "", s).removeprefix("www.")
    return s.rstrip("/")


@dataclass
class Snapshot:
    source: str
    rows: list[dict]
    as_of: str | None
    partial: bool


@lru_cache(maxsize=None)
def load(source: str) -> Snapshot:
    path = SNAPSHOT_DIR / FILES[source]
    rows: list[dict] = []
    if path.exists():
        with path.open(encoding="utf-8") as f:
            rows = [r for r in csv.DictReader(f) if (r.get("name") or "").strip()]
    as_of = max((r.get("as_of") or "" for r in rows), default="") or None
    # Our bundled RBI and NSE files hold only part of each official list.
    partial = source in ("rbi", "nse")
    return Snapshot(source, rows, as_of, partial)


def reload() -> None:
    load.cache_clear()


@dataclass
class Match:
    source: str
    name: str
    match_type: str
    similarity: float
    as_of: str | None
    source_url: str | None
    reg_no: str | None = None
    kind: str | None = None

    def to_dict(self) -> dict:
        return self.__dict__.copy()


def last10(s: str) -> str:
    d = re.sub(r"\D", "", s or "")
    return d[-10:] if len(d) >= 10 else ""


def match(names: list[str], sites: list[str], reg_nos: list[str], source: str, phones: list[str] | None = None) -> list[Match]:
    snap = load(source)
    out: list[Match] = []
    seen: set[str] = set()
    n_names = [(n, norm_name(n)) for n in names if norm_name(n)]
    n_sites = [norm_site(s) for s in sites if s]
    regs = {r.upper() for r in reg_nos}
    tels = {last10(p) for p in (phones or []) if last10(p)}
    for row in snap.rows:
        key = row["name"]
        if key in seen:
            continue
        site = norm_site(row.get("website") or "")
        reg = (row.get("reg_no") or "").upper()
        hit: Match | None = None
        tel = last10(row.get("phone") or "")
        if tel and tel in tels:
            hit = Match(source, key, "phone", 1.0, row.get("as_of"), row.get("source"), reg or None, row.get("type"))
        elif reg and reg in regs:
            hit = Match(source, key, "registration_number", 1.0, row.get("as_of"), row.get("source"), reg, row.get("type"))
        elif site and any(s == site or s.startswith(site + "/") or s.endswith("." + site) for s in n_sites):
            hit = Match(source, key, "website", 1.0, row.get("as_of"), row.get("source"), reg or None, row.get("type"))
        else:
            row_n = norm_name(key)
            for _raw, n in n_names:
                sim = SequenceMatcher(None, n, row_n).ratio()
                if sim >= NAME_THRESHOLD or (len(row_n) >= 6 and row_n in n):
                    hit = Match(source, key, "name", round(sim, 2), row.get("as_of"), row.get("source"), reg or None, row.get("type"))
                    break
        if hit:
            seen.add(key)
            out.append(hit)
    return out


# Which SEBI list a registration number belongs to, by its prefix. A number is only called "not found" when that
# list is loaded, so a missing list never turns into a false warning.
REG_PREFIX_TYPE = {"INA": "investment_adviser", "INH": "research_analyst", "INZ": "stock_broker", "INP": "portfolio_manager"}


def sebi_covers(reg_no: str) -> bool:
    kind = REG_PREFIX_TYPE.get((reg_no or "")[:3].upper())
    return bool(kind) and any(r.get("type") == kind for r in load("sebi").rows)


def same_entity(a: str, b: str) -> bool:
    x, y = norm_name(a), norm_name(b)
    return bool(x and y) and (SequenceMatcher(None, x, y).ratio() >= NAME_THRESHOLD or (len(y) >= 6 and y in x) or (len(x) >= 6 and x in y))
