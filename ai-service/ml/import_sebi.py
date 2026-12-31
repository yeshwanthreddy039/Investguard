"""Build data/snapshots/sebi_registered.csv from SEBI's own downloads.

Download the lists from SEBI's Recognised Intermediaries page
(https://www.sebi.gov.in/sebiweb/other/OtherAction.do?doRecognised=yes) with the Download link on each row:
Investment Adviser, Research Analyst, Registered Portfolio Managers and Registered Stock Brokers in equity
segment. Then run, from ai-service/:

    python -m ml.import_sebi --as-of 2026-12-30 path/to/file1.xls path/to/file2.xlsx ...

Only the name, registration number and list type are kept, with the list date and SEBI's page as the source.
E-mail addresses, phone numbers and street addresses in SEBI's files are dropped: the check never needs them.
The files may be real Excel files, CSV, or HTML tables saved with an .xls name; all three are read.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from datetime import date
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parent.parent / "data" / "snapshots" / "sebi_registered.csv"
TYPE_OF_PREFIX = {"INA": "investment_adviser", "INH": "research_analyst", "INZ": "stock_broker", "INP": "portfolio_manager"}
LIST_PAGE = {  # SEBI's own page for each list (intmId as linked from Recognised Intermediaries)
    "investment_adviser": "https://www.sebi.gov.in/sebiweb/other/OtherAction.do?doRecognisedFpi=yes&intmId=13",
    "research_analyst": "https://www.sebi.gov.in/sebiweb/other/OtherAction.do?doRecognisedFpi=yes&intmId=14",
    "stock_broker": "https://www.sebi.gov.in/sebiweb/other/OtherAction.do?doRecognisedFpi=yes&intmId=30",
    "portfolio_manager": "https://www.sebi.gov.in/sebiweb/other/OtherAction.do?doRecognisedFpi=yes&intmId=33",
}
REG_RE = re.compile(r"\b(IN[AHZP])\s?-?\s?(\d{9}|IFSC\d{5})\b", re.IGNORECASE)


def read_any(path: Path) -> list[pd.DataFrame]:
    raw = path.read_bytes()
    head = raw[:2048].lower()
    if b"<table" in head or b"<html" in head or b"<!doctype" in head:
        return pd.read_html(path, flavor="lxml")
    if path.suffix.lower() == ".csv":
        return [pd.read_csv(path, dtype=str)]
    try:
        return list(pd.read_excel(path, sheet_name=None, dtype=str).values())
    except Exception:  # some servers send HTML with an Excel name and no tags in the first 2 KB
        return pd.read_html(path, flavor="lxml")


def header_row(df: pd.DataFrame) -> pd.DataFrame:
    """SEBI files sometimes start with a title row; use the first row that names a registration column as the header."""
    if any("regist" in str(c).lower() for c in df.columns):
        return df
    for i in range(min(10, len(df))):
        cells = [str(x) for x in df.iloc[i].tolist()]
        if any("regist" in c.lower() for c in cells):
            out = df.iloc[i + 1:].copy()
            out.columns = cells
            return out
    return df


def rows_from(df: pd.DataFrame) -> list[tuple[str, str]]:
    df = header_row(df)
    cols = {str(c).strip().lower(): c for c in df.columns}
    reg_col = next((c for k, c in cols.items() if "regist" in k and ("no" in k or "number" in k or "code" in k)), None) or next((c for k, c in cols.items() if "regist" in k), None)
    name_col = next((c for k, c in cols.items() if "name" in k and "contact" not in k and "trade" not in k), None) or next((c for k, c in cols.items() if "name" in k), None)
    out = []
    if reg_col is not None and name_col is not None:
        for name, reg in zip(df[name_col].fillna(""), df[reg_col].fillna("")):
            m = REG_RE.search(str(reg))
            if m and str(name).strip():
                out.append((re.sub(r"\s+", " ", str(name)).strip(), (m.group(1) + m.group(2)).upper()))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("files", nargs="+", type=Path)
    ap.add_argument("--as-of", default=date.today().isoformat(), help="the date SEBI's page shows for the lists (YYYY-MM-DD)")
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args(argv)
    seen, rows, per = set(), [], {}
    for f in a.files:
        got = [r for df in read_any(f) for r in rows_from(df)]
        if not got:
            print(f"{f.name}: no name and registration-number columns found", file=sys.stderr)
        for name, reg in got:
            kind = TYPE_OF_PREFIX.get(reg[:3])
            if not kind or reg in seen:
                continue
            seen.add(reg)
            rows.append({"name": name, "reg_no": reg, "type": kind, "website": "", "as_of": a.as_of, "source": LIST_PAGE[kind]})
            per[kind] = per.get(kind, 0) + 1
        print(f"{f.name}: {len(got)} rows read")
    rows.sort(key=lambda r: (r["type"], r["name"].lower()))
    with a.out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["name", "reg_no", "type", "website", "as_of", "source"])
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {a.out} with {len(rows)} registrations: " + ", ".join(f"{k} {v}" for k, v in sorted(per.items())))
    return 0 if rows else 1


if __name__ == "__main__":
    raise SystemExit(main())
