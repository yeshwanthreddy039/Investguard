"""Trains the classifier on all data and saves it. Usage: python -m ml.train data/ml/messages.csv
The AI service loads ml/model.joblib if it exists and adds its probability as evidence (MODEL_HIGH)."""
import argparse, json
from pathlib import Path

import joblib

from ml.evaluate import evaluate
from ml.pipeline import build, load_csv, metadata

MODEL = Path(__file__).parent / "model.joblib"


def train(path, out=MODEL, with_cv=True):
    texts, labels, rows = load_csv(path)
    model = build().fit(texts, labels)
    meta = evaluate(path) if with_cv else metadata(path, len(texts), {r.get("source") or "unknown" for r in rows}, None, {r.get("lang") or "?" for r in rows})
    joblib.dump({"model": model, "meta": meta}, out)
    return meta


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("data"); ap.add_argument("--out", default=str(MODEL)); a = ap.parse_args()
    meta = train(a.data, a.out); print(json.dumps({k: meta[k] for k in ("examples", "synthetic_only", "cv_metrics")}, ensure_ascii=False))
    if meta["note"]: print(meta["note"])


if __name__ == "__main__":
    main()
