"""Export the AI service's rules, texts, lists and scoring constants to JSON, so the
browser demo uses exactly the same data as the Python service."""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "ai-service"
sys.path.insert(0, str(ROOT))

from app import analyzer, explain, lookalike, phone, risk, rules, threat, upi  # noqa: E402

genuine = json.loads((ROOT / "data" / "genuine_domains.json").read_text(encoding="utf-8"))


def rows(name):
    with (ROOT / "data" / "snapshots" / name).open(encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if r.get("name")]


config = {
    "rules": [{"code": r.code, "weight": r.weight, "patterns": list(r.patterns)} for r in rules.RULES],
    "callRules": [{"code": r.code, "weight": r.weight, "patterns": list(r.patterns)} for r in rules.CALL_RULES],
    "phone": json.loads((ROOT / "data" / "phone_data.json").read_text(encoding="utf-8")),
    "claims": explain.CLAIMS,
    "orgWords": phone.ORG_WORDS.pattern,
    "rulesVersion": rules.RULES_VERSION,
    "engineVersion": risk.ENGINE_VERSION,
    "caps": risk.CAPS,
    "floor": risk.OFFICIAL_FLOOR,
    "labels": explain.LABELS,
    "summary": explain.SUMMARY,
    "nextSteps": explain.NEXT_STEPS,
    "disclaimer": explain.DISCLAIMER,
    "genuineDomains": genuine["domains"],
    "brands": genuine["brands"],
    "regulatorTokens": lookalike.REGULATOR_TOKENS,
    "secondLevel": sorted(lookalike.SECOND_LEVEL),
    "homoglyphs": {chr(k): v for k, v in lookalike.HOMOGLYPHS.items()},
    "lists": {"rbi": rows("rbi_alert_list.csv"), "nse": rows("nse_cautions.csv")},
    "sebiListUrl": analyzer.SEBI_LIST_URL,
    "shorteners": sorted(analyzer.SHORTENERS),
    "receiveWords": upi.RECEIVE_WORDS.pattern,
    "threat": {
        "threatOf": threat.THREAT_OF, "threatOfMessage": threat.THREAT_OF_MESSAGE, "tacticsOf": {k: list(v) for k, v in threat.TACTICS_OF.items()},
        "threatOrder": list(threat.THREAT_ORDER), "tacticOrder": list(threat.TACTIC_ORDER), "specific": sorted(threat.SPECIFIC),
        "officialWeight": threat.OFFICIAL_WEIGHT, "minPrimary": threat.MIN_PRIMARY,
        "labels": {"threat": explain.THREAT_LABELS, "tactic": explain.TACTIC_LABELS, "vector": explain.VECTOR_LABELS, "indicator": explain.INDICATOR_LABELS},
    },
}
# SEBI's register is large, so the browser loads it on demand from sebi.json instead of inside the page.
sebi_rows = rows("sebi_registered.csv")
sebi_out = Path(__file__).resolve().parent / "sebi.json"
if sebi_rows:
    sources = sorted({r.get("source") or "" for r in sebi_rows})
    sebi_out.write_text(json.dumps({"as_of": max(r.get("as_of") or "" for r in sebi_rows), "sources": sources,
        "rows": [[r["name"], r.get("reg_no", ""), r.get("type", ""), r.get("as_of", ""), sources.index(r.get("source") or "")] for r in sebi_rows]},
        ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    config["sebiFile"] = {"path": "sebi.json", "rows": len(sebi_rows)}
    print(f"wrote {sebi_out} ({len(sebi_rows)} SEBI rows, {sebi_out.stat().st_size} bytes)")
elif sebi_out.exists():
    sebi_out.unlink()
out = Path(__file__).resolve().parent / "config.json"
out.write_text(json.dumps(config, ensure_ascii=False), encoding="utf-8")
print(f"wrote {out} ({out.stat().st_size} bytes)")
