"""Text classifier for scam messages: character and word n-grams with logistic regression.
Character n-grams work across English, Hindi and Telugu without a tokenizer."""
from __future__ import annotations

import csv, hashlib, json, re
from datetime import datetime, timezone
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, Pipeline

REQUIRED = ("text", "label")
_TLDS = "com|in|net|org|co|ly|me|io|xyz|top|info|uk|vc|cc|link|site|online|app|ga|tk|ml|cf|gq|ru|cn|biz|us|ca|de|fr|au|ws|pw|club|shop|live|vip|icu|cyou|sbs|buzz|life|cloud|store"
_URL = re.compile(r"(?:https?://|www\.)\S+|\b[\w-]{2,}(?:\.[\w-]+)*\.[a-z]{2,6}/\S*|\b[\w-]{2,}(?:\.[\w-]+)*\.(?:" + _TLDS + r")\b", re.I)
_NUM = re.compile(r"\+?\d[\d\s-]{6,}\d")


def normalize(text: str, lower: bool = True) -> str:
    """Links become <URL> and long numbers <NUM>, in training data and at prediction time alike."""
    t = _NUM.sub(" <NUM> ", _URL.sub(" <URL> ", text or ""))
    t = re.sub(r"\s+", " ", t).strip()
    return t.lower() if lower else t


def load_csv(path: str | Path) -> tuple[list[str], list[int], list[dict]]:
    """Reads text,label[,lang,source]. label is 1 for scam, 0 for not a scam."""
    texts, labels, rows = [], [], []
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        missing = [c for c in REQUIRED if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"missing columns: {missing}")
        for i, row in enumerate(reader, start=2):
            text = (row.get("text") or "").strip()
            if not text:
                continue
            if row["label"] not in ("0", "1"):
                raise ValueError(f"line {i}: label must be 0 or 1")
            texts.append(text); labels.append(int(row["label"])); rows.append(row)
    if len(set(labels)) < 2:
        raise ValueError("need examples of both classes")
    return texts, labels, rows


def build() -> Pipeline:
    feats = FeatureUnion([
        ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=2, max_features=150_000, sublinear_tf=True, preprocessor=normalize)),
        ("word", TfidfVectorizer(analyzer="word", ngram_range=(1, 2), min_df=2, max_features=60_000, sublinear_tf=True, token_pattern=r"(?u)<?\b\w+\b>?", preprocessor=normalize)),
    ])
    return Pipeline([("features", feats), ("clf", LogisticRegression(max_iter=2000, class_weight="balanced", C=4.0))])


def data_hash(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]


def metadata(path: str | Path, n: int, sources: set[str], metrics: dict | None, languages: set[str] | None = None) -> dict:
    synthetic = sources <= {"synthetic-demo"}
    return {
        "trained_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "data_file": Path(path).name, "data_sha256_16": data_hash(path), "examples": n,
        "sources": sorted(sources), "languages": sorted(languages or []), "synthetic_only": synthetic,
        "note": "Trained only on synthetic demo examples: use for testing the pipeline, never report its numbers." if synthetic else "",
        "cv_metrics": metrics,
    }
