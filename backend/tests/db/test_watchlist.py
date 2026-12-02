"""Tests for watchlist storage."""

from app.db import DEFAULT_TICKERS, add_watchlist, get_watchlist, remove_watchlist


def test_add_new_ticker(conn):
    assert add_watchlist(conn, "PYPL") is True
    assert get_watchlist(conn)[-1] == "PYPL"


def test_add_existing_ticker_returns_false(conn):
    assert add_watchlist(conn, "AAPL") is False
    assert get_watchlist(conn).count("AAPL") == 1


def test_remove_ticker(conn):
    assert remove_watchlist(conn, "AAPL") is True
    assert "AAPL" not in get_watchlist(conn)
    assert len(get_watchlist(conn)) == len(DEFAULT_TICKERS) - 1


def test_remove_missing_ticker_returns_false(conn):
    assert remove_watchlist(conn, "ZZZZ") is False
