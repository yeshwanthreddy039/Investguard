"""SEBI register checks with a small fixture taken from SEBI's public Investment Adviser list (30 Dec 2026).
A quoted number that is not on a loaded list is a warning; a real number under another name is a warning;
a number from a list that is not loaded is never called missing."""
import shutil

import pytest

from app import lists
from app.analyzer import AnalysisInput, analyze

SRC = "https://www.sebi.gov.in/sebiweb/other/OtherAction.do?doRecognisedFpi=yes&intmId=13"
ROWS = f"""name,reg_no,type,website,as_of,source
1 FINANCE PRIVATE LIMITED,INA000017523,investment_adviser,,2026-12-30,{SRC}
29K INVESTMENT ADVISERS PRIVATE LTD,INA200000365,investment_adviser,,2026-12-30,{SRC}
"""


@pytest.fixture
def sebi_loaded(tmp_path, monkeypatch):
    for f in ("rbi_alert_list.csv", "nse_cautions.csv"):
        shutil.copy(lists.SNAPSHOT_DIR / f, tmp_path / f)
    (tmp_path / "sebi_registered.csv").write_text(ROWS, encoding="utf-8")
    monkeypatch.setattr(lists, "SNAPSHOT_DIR", tmp_path)
    lists.reload()
    yield
    lists.reload()


def ev(r):
    return {e["code"]: e for e in r["evidence"]}


def test_unknown_number_is_a_warning(sebi_loaded):
    r = analyze(AnalysisInput(text="SEBI registered adviser INA000099999. Guaranteed 5% daily returns."))
    e = ev(r)
    assert e["SEBI_REG_NO_NOT_FOUND"]["weight"] == 25 and "INA000099999" in e["SEBI_REG_NO_NOT_FOUND"]["label"]["en"]
    assert r["module_totals"]["registry"] == 25 and r["category"] == "high"


def test_number_from_a_list_that_is_not_loaded_is_never_called_missing(sebi_loaded):
    r = analyze(AnalysisInput(text="Research analyst INH000012345 shares sure-shot tips"))
    assert "SEBI_REG_NO_NOT_FOUND" not in ev(r)


def test_real_number_under_another_name(sebi_loaded):
    r = analyze(AnalysisInput(text="Our SEBI number is INA000017523, pay the fee now", advisor_name="Rajesh Stock Tips"))
    e = ev(r)
    assert "SEBI_REG_NO_NAME_MISMATCH" in e and "1 FINANCE PRIVATE LIMITED" in e["SEBI_REG_NO_NAME_MISMATCH"]["label"]["en"]
    assert "SEBI_REGISTERED_MATCH" in e


def test_real_number_with_its_own_name(sebi_loaded):
    r = analyze(AnalysisInput(text="Advice from INA000017523", advisor_name="1 Finance Pvt Ltd"))
    e = ev(r)
    assert "SEBI_REG_NO_NAME_MISMATCH" not in e and "SEBI_REGISTERED_MATCH" in e and "SEBI_REG_NO_NOT_FOUND" not in e


def test_empty_list_says_not_loaded():
    lists.reload()
    r = analyze(AnalysisInput(text="SEBI registered INA000099999"))
    assert "SEBI_LIST_NOT_LOADED" in ev(r) and "SEBI_REG_NO_NOT_FOUND" not in ev(r)
