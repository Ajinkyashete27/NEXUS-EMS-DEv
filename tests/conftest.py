import pytest


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    """Point every test at its own throwaway SQLite file."""
    monkeypatch.setenv("NEXUS_DB_PATH", str(tmp_path / "test.db"))
