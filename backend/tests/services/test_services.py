"""Trade rules, ticker validation and the watchlist ∪ held tracking rule."""

import math

import pytest

from app import db
from app.db import TradeError
from app.services import (
    add_watchlist_ticker,
    execute_trade,
    get_portfolio,
    normalize_ticker,
    remove_watchlist_ticker,
)


@pytest.mark.parametrize("raw,expected", [(" aapl ", "AAPL"), ("brk.b", "BRK.B"), ("V", "V")])
def test_normalize_ticker_valid(raw, expected):
    assert normalize_ticker(raw) == expected


@pytest.mark.parametrize("raw", ["", "TOOLONG", "AB1", "BRK.BB", "A-B"])
def test_normalize_ticker_invalid(raw):
    with pytest.raises(ValueError, match="Invalid ticker"):
        normalize_ticker(raw)


@pytest.mark.parametrize("side,qty", [("hold", 1), ("buy", 0), ("buy", -1), ("buy", math.nan), ("buy", math.inf)])
async def test_execute_trade_rejects_bad_input(state, side, qty):
    with pytest.raises(ValueError):
        await execute_trade(state, "AAPL", side, qty)


async def test_buy_uses_cached_price_and_snapshots(state):
    price = state.cache.get_price("AAPL")
    result = await execute_trade(state, "aapl", "buy", 2)
    assert result["price"] == price
    assert result["cash"] == pytest.approx(10000 - 2 * price)
    assert len(db.get_snapshots(state.db)) == 1


async def test_insufficient_shares(state):
    with pytest.raises(TradeError, match="Insufficient shares"):
        await execute_trade(state, "AAPL", "sell", 1)


async def test_buy_untracked_ticker_tracks_without_watching(state):
    await execute_trade(state, "PYPL", "buy", 1)
    assert "PYPL" in state.source.get_tickers()
    assert "PYPL" not in db.get_watchlist(state.db)


async def test_selling_all_of_unwatched_ticker_untracks_it(state):
    await execute_trade(state, "PYPL", "buy", 1)
    await execute_trade(state, "PYPL", "sell", 1)
    assert "PYPL" not in state.source.get_tickers()
    assert "PYPL" not in state.cache


async def test_sell_unpriced_ticker_reports_no_price(state):
    with pytest.raises(TradeError, match="No price available for ZZZZ"):
        await execute_trade(state, "ZZZZ", "sell", 1)


async def test_remove_watched_but_held_ticker_stays_tracked(state):
    await execute_trade(state, "AAPL", "buy", 1)
    assert await remove_watchlist_ticker(state, "AAPL") is True
    assert "AAPL" in state.source.get_tickers()


async def test_remove_unheld_ticker_untracks_it(state):
    assert await remove_watchlist_ticker(state, "msft") is True
    assert "MSFT" not in state.source.get_tickers()
    assert await remove_watchlist_ticker(state, "MSFT") is False


async def test_add_watchlist_ticker_tracks_and_dedupes(state):
    assert await add_watchlist_ticker(state, "pypl") is True
    assert await add_watchlist_ticker(state, "PYPL") is False
    assert state.cache.get_price("PYPL") is not None


async def test_portfolio_values_unpriced_position_at_cost(state):
    await execute_trade(state, "AAPL", "buy", 2)
    cost = db.get_positions(state.db)[0]["avg_cost"]
    state.cache.remove("AAPL")
    p = get_portfolio(state)["positions"][0]
    assert p["current_price"] is None
    assert p["market_value"] == round(2 * cost, 2)
    assert p["unrealized_pnl"] == 0.0


async def test_portfolio_pnl(state):
    await execute_trade(state, "AAPL", "buy", 10)
    cost = db.get_positions(state.db)[0]["avg_cost"]
    state.cache.update("AAPL", cost + 1)
    body = get_portfolio(state)
    assert body["unrealized_pnl"] == pytest.approx(10.0, abs=0.01)
    assert body["total_value"] == pytest.approx(10000 + 10.0, abs=0.01)
