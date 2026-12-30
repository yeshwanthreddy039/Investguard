"""Builds data/ml/messages.csv from two real, openly licensed SMS datasets on GitHub.

  UCI SMS Spam Collection (Almeida & Gomez Hidalgo, 2011), CC BY 4.0: 4,827 legitimate and 747 spam messages.
  "On SMS Phishing Tactics and Infrastructure" (Nahapetyan et al., IEEE S&P 2024), MIT licence: phishing messages
  collected from public SMS gateways and confirmed by VirusTotal and APWG.

Only English messages are kept, links become <URL> and long numbers <NUM> (no live scam links or phone
numbers are stored), and duplicates are removed. Scam campaigns send one template to thousands of people with
a name or amount swapped, so each message gets a template group (its words, minus words that appear fewer than
3 times in the whole set); at most 3 messages per template are kept, and evaluation keeps a group in one fold.
Usage: python -m ml.fetch_data          (raw downloads are cached in data/ml/raw/, which git ignores)"""
import csv, hashlib, json, re, urllib.request
from collections import Counter
from pathlib import Path

from langdetect import DetectorFactory, detect
from ml.pipeline import normalize

DetectorFactory.seed = 0
ROOT = Path(__file__).resolve().parent.parent
RAW, OUT = ROOT / "data" / "ml" / "raw", ROOT / "data" / "ml" / "messages.csv"
SOURCES = {
    "uci_sms_spam": "https://raw.githubusercontent.com/justmarkham/pycon-2016-tutorial/master/data/sms.tsv",
    "ncsu_sms_phishing": "https://raw.githubusercontent.com/wspr-ncsu/sms-phishing/main/phishing_messages.csv",
}
INVEST = re.compile(r"\b(invest\w*|trading|forex|crypto\w*|bitcoin|btc|stock market|share market|profits?|dividends?|portfolio|ipo|mutual funds?|guaranteed returns?|(?:daily|weekly|monthly) returns?|returns? of \d+%|earn (?:\S+ ){0,3}(?:daily|per day|a day|weekly))\b", re.I)


def fetch(name):
    RAW.mkdir(parents=True, exist_ok=True); p = RAW / Path(SOURCES[name]).name
    if not p.exists(): urllib.request.urlretrieve(SOURCES[name], p)
    return p


MAX_PER_TEMPLATE = 3
_LANG_CACHE = RAW / "lang_cache.json"


def english(t, cache):
    k = hashlib.sha1(t.encode()).hexdigest()[:16]
    if k not in cache:
        try: cache[k] = detect(t)
        except Exception: cache[k] = "?"
    return cache[k] == "en"


def words(t):
    return re.sub(r"[^a-z<>]+", " ", normalize(t).replace("0", "o")).split()


def raw_rows():
    """Yields (text, label, source) from the raw files: label 1 = spam or phishing, 0 = legitimate."""
    for line in fetch("uci_sms_spam").read_text(encoding="utf-8", errors="replace").splitlines():
        lab, _, text = line.partition("\t")
        if text.strip(): yield text.strip(), int(lab == "spam"), "uci_sms_spam"
    csv.field_size_limit(10**8)
    with open(fetch("ncsu_sms_phishing"), newline="", encoding="utf-8", errors="replace") as fh:
        for row in csv.DictReader(fh):
            text = (row.get("message") or "").strip()
            if len(text) >= 20: yield text, 1, "ncsu_sms_phishing"


def build():
    cache = json.loads(_LANG_CACHE.read_text()) if _LANG_CACHE.exists() else {}
    seen, rows = set(), []
    for text, label, src in raw_rows():
        if src == "ncsu_sms_phishing" and not english(text, cache): continue
        key = " ".join(words(text))
        if not key or key in seen: continue
        seen.add(key); rows.append((text, label, src, key))
    RAW.mkdir(parents=True, exist_ok=True); _LANG_CACHE.write_text(json.dumps(cache))
    df = Counter(w for *_, key in rows for w in set(key.split()))
    per_group, kept, counts = Counter(), [], Counter()
    for text, label, src, key in rows:
        tmpl = " ".join(w for w in key.split() if df[w] >= 3) or key
        group = hashlib.sha1(tmpl.encode()).hexdigest()[:10]
        if per_group[group] >= MAX_PER_TEMPLATE: continue
        per_group[group] += 1
        kind = "investment_phishing" if src == "ncsu_sms_phishing" and INVEST.search(text) else src
        kept.append((normalize(text, lower=False), label, "en", src, kind, group)); counts[(kind, label)] += 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["text", "label", "lang", "source", "subset", "group"]); w.writerows(kept)
    return {f"{k}:{lab}": n for (k, lab), n in sorted(counts.items())}


if __name__ == "__main__":
    print(build(), "->", OUT)
