"""Ticker validation and market-data tracking (watchlist ∪ held positions)."""

import re

from app import db
from app.state import AppState

TICKER_RE = re.compile(r"[A-Z]{1,5}(\.[A-Z])?")


def normalize_ticker(ticker: str) -> str:
    """Trim and uppercase a ticker; raise ValueError if it is not a valid symbol."""
    t = ticker.strip().upper()
    if not TICKER_RE.fullmatch(t):
        raise ValueError("Invalid ticker")
    return t


def tracked_tickers(state: AppState) -> list[str]:
    """Tickers that need prices: the watchlist plus any held positions."""
    held = {p["ticker"] for p in db.get_positions(state.db)}
    return sorted(set(db.get_watchlist(state.db)) | held)


async def ensure_tracked(state: AppState, ticker: str) -> None:
    """Start streaming prices for a ticker if the market source isn't already."""
    if ticker not in state.source.get_tickers():
        await state.source.add_ticker(ticker)


async def untrack_if_unused(state: AppState, ticker: str) -> None:
    """Stop streaming a ticker once it is neither watched nor held."""
    if ticker not in tracked_tickers(state):
        await state.source.remove_ticker(ticker)
