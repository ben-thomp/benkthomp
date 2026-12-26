"""Pytest configuration and fixtures."""

import pytest

from benkthomp.app import create_app


@pytest.fixture(autouse=True)
def enclosure_db(tmp_path, monkeypatch):
    """Point enclosure storage at a throwaway DB with a known ingest token."""
    monkeypatch.setenv("ENCLOSURE_DB_PATH", str(tmp_path / "enclosures.db"))
    monkeypatch.setenv("ENCLOSURE_INGEST_TOKEN", "test-token")


@pytest.fixture(autouse=True)
def no_network_github(monkeypatch):
    """Keep GitHub-backed pages off the network and cache-free."""
    import benkthomp.github as gh

    gh.clear_cache()
    monkeypatch.delenv("PROJECTS_LOCAL_DIR", raising=False)
    monkeypatch.setattr(gh, "_fetch_text", lambda repo, path: None)
    monkeypatch.setattr(gh, "_fetch_tree", lambda repo: None)
    yield
    gh.clear_cache()


@pytest.fixture(autouse=True)
def no_network_pypi(monkeypatch):
    """Keep PyPI-backed sections off the network."""
    import benkthomp.pypi as pypi

    monkeypatch.setattr(pypi, "_fetch", lambda name: None)


@pytest.fixture
def app():
    """Create and configure a test Flask app instance."""
    app = create_app(config={"TESTING": True, "SECRET_KEY": "test-secret-key"})
    yield app


@pytest.fixture
def client(app):
    """Create a test client for the Flask app."""
    return app.test_client()
