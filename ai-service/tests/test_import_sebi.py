"""The SEBI importer reads Excel, CSV and HTML-saved-as-.xls files, keeps only name, number and type,
and drops contact details."""
import csv

import pandas as pd

from ml import import_sebi


def test_reads_three_formats_and_drops_contact_details(tmp_path):
    html = tmp_path / "ia.xls"
    html.write_text("<html><table><tr><th>Name</th><th>Registration No.</th><th>E-mail</th><th>Telephone</th></tr>"
                    "<tr><td>1 FINANCE PRIVATE LIMITED</td><td>INA000017523</td><td>x@example.com</td><td>00007738942481</td></tr>"
                    "<tr><td>AAVISHKAAR INVESTMENT ADVISERS IFSC PRIVATE LIMITED</td><td>INAIFSC10001</td><td>y@example.com</td><td>1</td></tr></table></html>", encoding="utf-8")
    xlsx = tmp_path / "ra.xlsx"
    df = pd.DataFrame([["Research Analyst list as on Dec 30, 2026", None, None], ["Name", "Registration No.", "Address"],
                       ["EXAMPLE RESEARCH LLP", "INH000001234", "Somewhere"], ["EXAMPLE RESEARCH LLP", "INH000001234", "Duplicate row"]])
    df.to_excel(xlsx, index=False, header=False)
    csvf = tmp_path / "pms.csv"
    csvf.write_text("Portfolio Manager Name,Registration Number,Contact Person\nEXAMPLE PMS LIMITED,INP000005678,Someone\n", encoding="utf-8")
    out = tmp_path / "sebi.csv"
    assert import_sebi.main([str(html), str(xlsx), str(csvf), "--as-of", "2026-12-30", "--out", str(out)]) == 0
    rows = list(csv.DictReader(out.open(encoding="utf-8")))
    assert [(r["reg_no"], r["type"]) for r in rows] == [("INA000017523", "investment_adviser"), ("INAIFSC10001", "investment_adviser"),
                                                          ("INP000005678", "portfolio_manager"), ("INH000001234", "research_analyst")]
    assert set(rows[0]) == {"name", "reg_no", "type", "website", "as_of", "source"}
    assert all("@" not in v for r in rows for v in r.values()) and rows[0]["source"].endswith("intmId=13")
