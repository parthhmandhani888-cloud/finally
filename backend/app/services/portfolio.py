"""Portfolio valuation and trade execution."""

import math

from app import db
from app.db import TradeError
from app.state import AppState

from .tickers import ensure_tracked, normalize_ticker, untrack_if_unused


def _value_position(p: dict, price: float | None) -> dict:
    """Value one position; with no live price it is valued at avg_cost with zero P&L."""
    mark = price if price is not None else p["avg_cost"]
    market_value = p["quantity"] * mark
    pnl = market_value - p["quantity"] * p["avg_cost"]
    return {
        "ticker": p["ticker"],
        "quantity": p["quantity"],
        "avg_cost": round(p["avg_cost"], 4),
        "current_price": price,
        "market_value": round(market_value, 2),
        "unrealized_pnl": round(pnl, 2),
        "pnl_percent": round((mark / p["avg_cost"] - 1) * 100, 2),
    }


def get_portfolio(state: AppState) -> dict:
    """Cash, positions valued at live prices, total value and unrealized P&L."""
    cash = db.get_cash(state.db)
    positions = [
        _value_position(p, state.cache.get_price(p["ticker"]))
        for p in db.get_positions(state.db)
    ]
    holdings = sum(p["market_value"] for p in positions)
    return {
        "cash": round(cash, 2),
        "total_value": round(cash + holdings, 2),
        "unrealized_pnl": round(sum(p["unrealized_pnl"] for p in positions), 2),
        "positions": positions,
    }


def record_snapshot(state: AppState) -> None:
    """Store the current total portfolio value."""
    db.add_snapshot(state.db, get_portfolio(state)["total_value"])


def _validate_order(side: str, quantity: float) -> None:
    """Raise ValueError for an unknown side or a non-positive / non-finite quantity."""
    if side not in ("buy", "sell"):
        raise ValueError("Side must be 'buy' or 'sell'")
    if not math.isfinite(quantity) or quantity <= 0:
        raise ValueError("Quantity must be a positive number")


async def execute_trade(state: AppState, ticker: str, side: str, quantity: float) -> dict:
    """Execute a market order at the cached price, then snapshot the portfolio.

    Buying an untracked ticker starts tracking it (not the watchlist).
    Raises ValueError for bad input and TradeError for business-rule failures.
    """
    t = normalize_ticker(ticker)
    _validate_order(side, quantity)
    if side == "buy":
        await ensure_tracked(state, t)
    price = state.cache.get_price(t)
    if price is None:
        raise TradeError(f"No price available for {t}")
    result = db.apply_trade(state.db, t, side, quantity, price)
    if side == "sell":
        await untrack_if_unused(state, t)
    record_snapshot(state)
    return result
