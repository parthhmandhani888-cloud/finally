"""Tests for cash, positions and trade execution."""

import pytest

from app.db import TradeError, apply_trade, get_cash, get_positions


def trade_count(conn):
    return conn.execute("SELECT COUNT(*) FROM trades").fetchone()[0]


def test_buy_creates_position_and_debits_cash(conn):
    result = apply_trade(conn, "AAPL", "buy", 10, 100.0)
    assert result["cash"] == 9000.0
    assert result["ticker"] == "AAPL" and result["side"] == "buy"
    assert result["quantity"] == 10 and result["price"] == 100.0
    assert result["executed_at"]
    assert get_cash(conn) == 9000.0
    [pos] = get_positions(conn)
    assert (pos["ticker"], pos["quantity"], pos["avg_cost"]) == ("AAPL", 10, 100.0)
    assert trade_count(conn) == 1


def test_second_buy_uses_weighted_avg_cost(conn):
    apply_trade(conn, "AAPL", "buy", 10, 100.0)
    apply_trade(conn, "AAPL", "buy", 30, 200.0)
    [pos] = get_positions(conn)
    assert pos["quantity"] == 40
    assert pos["avg_cost"] == pytest.approx(175.0)


def test_sell_keeps_avg_cost_and_credits_cash(conn):
    apply_trade(conn, "AAPL", "buy", 10, 100.0)
    result = apply_trade(conn, "AAPL", "sell", 4, 80.0)
    assert result["cash"] == pytest.approx(9000.0 + 320.0)
    [pos] = get_positions(conn)
    assert pos["quantity"] == 6
    assert pos["avg_cost"] == 100.0


def test_selling_everything_deletes_position(conn):
    apply_trade(conn, "AAPL", "buy", 0.3, 100.0)
    apply_trade(conn, "AAPL", "sell", 0.1, 100.0)
    apply_trade(conn, "AAPL", "sell", 0.2, 100.0)
    assert get_positions(conn) == []
    assert get_cash(conn) == pytest.approx(10000.0)


def test_fractional_shares(conn):
    apply_trade(conn, "TSLA", "buy", 0.5, 250.0)
    assert get_positions(conn)[0]["quantity"] == 0.5
    assert get_cash(conn) == 9875.0


def test_buy_exact_cash_allowed(conn):
    apply_trade(conn, "AAPL", "buy", 100, 100.0)
    assert get_cash(conn) == 0.0


def test_insufficient_cash_rolls_back(conn):
    with pytest.raises(TradeError, match="Insufficient cash"):
        apply_trade(conn, "AAPL", "buy", 101, 100.0)
    assert get_cash(conn) == 10000.0
    assert get_positions(conn) == []
    assert trade_count(conn) == 0


def test_insufficient_shares_rolls_back(conn):
    apply_trade(conn, "AAPL", "buy", 5, 100.0)
    with pytest.raises(TradeError, match="Insufficient shares"):
        apply_trade(conn, "AAPL", "sell", 6, 100.0)
    assert get_cash(conn) == 9500.0
    assert get_positions(conn)[0]["quantity"] == 5
    assert trade_count(conn) == 1


def test_sell_unowned_ticker_fails(conn):
    with pytest.raises(TradeError, match="Insufficient shares"):
        apply_trade(conn, "MSFT", "sell", 1, 100.0)


def test_connection_usable_after_failed_trade(conn):
    with pytest.raises(TradeError):
        apply_trade(conn, "AAPL", "buy", 1000, 100.0)
    apply_trade(conn, "AAPL", "buy", 1, 100.0)
    assert get_cash(conn) == 9900.0


def test_positions_sorted_by_ticker(conn):
    apply_trade(conn, "MSFT", "buy", 1, 10.0)
    apply_trade(conn, "AAPL", "buy", 1, 10.0)
    assert [p["ticker"] for p in get_positions(conn)] == ["AAPL", "MSFT"]


def test_trade_persists_across_connections(tmp_path):
    from app.db import init_db

    path = tmp_path / "p.db"
    apply_trade(init_db(path), "AAPL", "buy", 1, 100.0)
    conn = init_db(path)
    assert get_cash(conn) == 9900.0
    assert get_positions(conn)[0]["ticker"] == "AAPL"


def test_concurrent_buys_cannot_overspend(tmp_path):
    from concurrent.futures import ThreadPoolExecutor

    from app.db import init_db

    path = tmp_path / "c.db"
    conns = [init_db(path) for _ in range(8)]

    def buy_all(c):
        try:
            apply_trade(c, "AAPL", "buy", 100, 100.0)
            return True
        except TradeError:
            return False

    with ThreadPoolExecutor(8) as pool:
        results = list(pool.map(buy_all, conns))
    assert results.count(True) == 1
    assert get_cash(conns[0]) == 0.0
    assert trade_count(conns[0]) == 1
