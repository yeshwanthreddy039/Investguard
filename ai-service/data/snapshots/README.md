# List snapshots

These CSV files are the official lists InvestGuard matches against. Each row keeps the
date and the official page it came from.

| File | Contents now | How to refresh |
| --- | --- | --- |
| rbi_alert_list.csv | PARTIAL: only the 7 platforms added by RBI on 19 Nov 2025 (the full list has 95) | Download the current Alert List from rbi.org.in and convert to CSV |
| nse_cautions.csv | PARTIAL: a sample of NSE caution notices from 2026 | Download the consolidated caution list from nseindia.com/static/invest/advisory-for-investors |
| sebi_registered.csv | EMPTY until SEBI's own files are imported: we never invent registrations | Download the lists from SEBI's Recognised Intermediaries page and run `python -m ml.import_sebi --as-of <date> <files…>` (keeps name, reg_no, type only) |

Admins upload refreshed files through the admin dashboard; each upload becomes a dated snapshot.
Until the full lists are loaded, the report says which snapshot is partial.
