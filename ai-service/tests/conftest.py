import pytest


@pytest.fixture(autouse=True)
def no_trained_model(tmp_path, monkeypatch):
    """Tests run on rules alone unless a test trains its own model, so a model.joblib on disk cannot change results."""
    import app.model as model
    monkeypatch.setattr(model, "MODEL_PATH", tmp_path / "absent.joblib")
    model._load.cache_clear()
    yield
    model._load.cache_clear()
