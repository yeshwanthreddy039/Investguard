"""Loads the trained classifier if one exists. Without it the service runs on rules alone."""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

MODEL_PATH = Path(os.environ.get("MODEL_PATH", Path(__file__).parent.parent / "ml" / "model.joblib"))


@lru_cache(maxsize=1)
def _load():
    if not MODEL_PATH.exists():
        return None
    import joblib
    return joblib.load(MODEL_PATH)


def info() -> dict | None:
    m = _load()
    return None if m is None else {k: m["meta"].get(k) for k in ("trained_at", "examples", "sources", "languages", "synthetic_only", "note")}


def probability(text: str) -> float | None:
    m = _load()
    if m is None or not (text or "").strip():
        return None
    return float(m["model"].predict_proba([text])[0][1])
