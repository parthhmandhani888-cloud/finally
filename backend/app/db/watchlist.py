"""Watchlist storage."""

import sqlite3

from .connection import new_id, now_iso
from .schema import DEFAULT_USER


def get_watchlist(conn: sqlite3.Connection, user_id: str = DEFAULT_USER) -> list[str]:
    """Watched tickers in the order they were added."""
    rows = conn.execute(
        "SELECT ticker FROM watchlist WHERE user_id = ? ORDER BY added_at, rowid", (user_id,)
    )
    return [r[0] for r in rows]


def add_watchlist(conn: sqlite3.Connection, ticker: str, user_id: str = DEFAULT_USER) -> bool:
    """Add a ticker; return False if it was already watched."""
    cur = conn.execute(
        "INSERT OR IGNORE INTO watchlist (id, user_id, ticker, added_at) VALUES (?, ?, ?, ?)",
        (new_id(), user_id, ticker, now_iso()),
    )
    return cur.rowcount == 1


def remove_watchlist(conn: sqlite3.Connection, ticker: str, user_id: str = DEFAULT_USER) -> bool:
    """Remove a ticker; return False if it was not watched."""
    cur = conn.execute(
        "DELETE FROM watchlist WHERE user_id = ? AND ticker = ?", (user_id, ticker)
    )
    return cur.rowcount == 1
