"""Watchlist operations that keep market-data tracking in sync."""

from app import db
from app.state import AppState

from .tickers import ensure_tracked, normalize_ticker, untrack_if_unused


async def add_watchlist_ticker(state: AppState, ticker: str) -> bool:
    """Add a ticker to the watchlist and track it. Returns False if already present."""
    t = normalize_ticker(ticker)
    added = db.add_watchlist(state.db, t)
    await ensure_tracked(state, t)
    return added


async def remove_watchlist_ticker(state: AppState, ticker: str) -> bool:
    """Remove a ticker from the watchlist; keep tracking it if still held.

    Returns False if it was not in the watchlist.
    """
    t = normalize_ticker(ticker)
    removed = db.remove_watchlist(state.db, t)
    if removed:
        await untrack_if_unused(state, t)
    return removed


def get_watchlist_prices(state: AppState) -> list[dict]:
    """Watchlist rows with latest price and session change (None when unpriced)."""
    rows = []
    for t in db.get_watchlist(state.db):
        u = state.cache.get(t)
        rows.append({
            "ticker": t,
            "price": u.price if u else None,
            "session_open": u.session_open if u else None,
            "session_change_percent": u.session_change_percent if u else None,
        })
    return rows
