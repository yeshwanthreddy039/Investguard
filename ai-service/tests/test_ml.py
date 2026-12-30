"""Classifier pipeline: trains, evaluates and plugs into /analyze. Uses the synthetic demo set,
so these tests check that the pipeline works, not how accurate it is."""
import importlib
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from ml.evaluate import evaluate
from ml.pipeline import load_csv
from ml.train import train

DEMO = Path(__file__).parent.parent / "data" / "ml" / "demo_messages.csv"


def test_loader_checks_columns(tmp_path):
    bad = tmp_path / "bad.csv"; bad.write_text("message,label\nhi,1\n")
    with pytest.raises(ValueError):
        load_csv(bad)
    texts, labels, _ = load_csv(DEMO)
    assert len(texts) == 60 and set(labels) == {0, 1}


def test_evaluate_marks_synthetic_data():
    rep = evaluate(DEMO, folds=5)
    assert rep["synthetic_only"] is True and "never report" in rep["note"]
    assert set(rep["cv_metrics"]) >= {"precision", "recall", "f1", "roc_auc", "confusion"}


def test_model_feeds_analyze_only_when_allowed(tmp_path, monkeypatch):
    out = tmp_path / "model.joblib"; train(DEMO, out, with_cv=False)
    import app.model as model
    import app.main as main
    monkeypatch.setattr(model, "MODEL_PATH", out); model._load.cache_clear()
    try:
        assert main.health()["model"]["synthetic_only"] is True
        c = TestClient(main.app)
        body = {"text": "Guaranteed 5% daily returns, join our VIP group, no risk"}
        r1 = c.post("/analyze", json=body).json()
        assert not any(e["code"] == "MODEL_HIGH" for e in r1["evidence"])          # synthetic model is ignored
        monkeypatch.setenv("ALLOW_SYNTHETIC_MODEL", "1")
        r2 = c.post("/analyze", json={**body, "model_probability": None}).json()
        p = main._model_probability(body["text"])
        assert p is not None and 0 <= p <= 1
        from app.analyzer import MODEL_HIGH_THRESHOLD
        assert any(e["code"] == "MODEL_HIGH" for e in r2["evidence"]) == (p >= MODEL_HIGH_THRESHOLD)
    finally:
        model._load.cache_clear()


def test_normalize_masks_links_and_numbers():
    from ml.pipeline import normalize
    assert normalize("Claim at bit.ly/x9 or www.sbi-kyc.top now, call 09061701461") == "claim at <url> or <url> now, call <num>"
    assert normalize("Meet at 5 p.m. e.g. near U.S. embassy", lower=False) == "Meet at 5 p.m. e.g. near U.S. embassy"


def test_model_alone_stays_below_caution():
    from app.analyzer import AnalysisInput, analyze
    r = analyze(AnalysisInput(text="See you at the station at six", model_probability=0.99))
    assert any(e["code"] == "MODEL_HIGH" for e in r["evidence"]) and r["score"] == 10 and r["category"] == "low"


def test_model_only_scores_languages_it_was_trained_on(tmp_path, monkeypatch):
    rows = DEMO.read_text(encoding="utf-8").splitlines()
    en = tmp_path / "en.csv"; en.write_text("\n".join([rows[0]] + [r for r in rows[1:] if ",en," in r]) + "\n", encoding="utf-8")
    out = tmp_path / "model.joblib"; meta = train(en, out, with_cv=False)
    assert meta["languages"] == ["en"]
    import app.model as model
    import app.main as main
    monkeypatch.setattr(model, "MODEL_PATH", out); model._load.cache_clear(); monkeypatch.setenv("ALLOW_SYNTHETIC_MODEL", "1")
    try:
        assert main._model_probability("Guaranteed 5% daily returns, join now") is not None
        assert main._model_probability("రోజుకు 5% లాభం గ్యారంటీ, ఇప్పుడే చేరండి") is None
        assert main._model_probability("रोज़ 5% मुनाफ़ा गारंटी") is None
    finally:
        model._load.cache_clear()
