"""Tests for database initialisation and seeding."""

from app.db import DEFAULT_TICKERS, add_watchlist, db_path, get_cash, get_watchlist, init_db


def test_seeds_cash_and_watchlist(conn):
    assert get_cash(conn) == 10000.0
    assert get_watchlist(conn) == DEFAULT_TICKERS


def test_init_is_idempotent(tmp_path):
    path = tmp_path / "test.db"
    add_watchlist(init_db(path), "PYPL")
    conn = init_db(path)
    assert get_watchlist(conn) == DEFAULT_TICKERS + ["PYPL"]
    assert conn.execute("SELECT COUNT(*) FROM users_profile").fetchone()[0] == 1


def test_creates_parent_dir(tmp_path):
    path = tmp_path / "nested" / "dir" / "test.db"
    init_db(path)
    assert path.exists()


def test_db_path_from_env(monkeypatch, tmp_path):
    monkeypatch.setenv("FINALLY_DB_PATH", str(tmp_path / "x.db"))
    assert db_path() == tmp_path / "x.db"


def test_db_path_default(monkeypatch):
    monkeypatch.delenv("FINALLY_DB_PATH", raising=False)
    assert db_path().parts[-2:] == ("db", "finally.db")
    assert (db_path().parent.parent / "backend").is_dir()
