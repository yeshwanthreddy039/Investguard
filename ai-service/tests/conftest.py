import pytest


@pytest.fixture(autouse=True)
def no_trained_model(tmp_path, monkeypatch):
    """Tests run on rules alone unless a test trains its own model, so a model.joblib on disk cannot change results."""
    import app.model as model
    monkeypatch.setattr(model, "MODEL_PATH", tmp_path / "absent.joblib")
    model._load.cache_clear()
    yield
    model._load.cache_clear()


@pytest.fixture(autouse=True)
def fresh_feeds(tmp_path, monkeypatch):
    """Each test starts with empty phishing-list caches in a private folder, so no list leaks between tests."""
    import app.feeds as feeds
    monkeypatch.setattr(feeds, "CACHE_DIR", tmp_path / "feeds")
    monkeypatch.delenv("URLHAUS_AUTH_KEY", raising=False)
    feeds._cache.clear()
    yield
    feeds._cache.clear()
