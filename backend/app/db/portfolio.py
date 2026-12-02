"""Cash, positions and atomic trade execution."""

import sqlite3

from .connection import new_id, now_iso
from .schema import DEFAULT_USER

EPSILON = 1e-9


class TradeError(Exception):
    """A trade violated a business rule (insufficient cash or shares)."""


def get_cash(conn: sqlite3.Connection, user_id: str = DEFAULT_USER) -> float:
    """Current cash balance."""
    row = conn.execute("SELECT cash_balance FROM users_profile WHERE id = ?", (user_id,))
    return row.fetchone()[0]


def get_positions(conn: sqlite3.Connection, user_id: str = DEFAULT_USER) -> list[dict]:
    """All positions as dicts {ticker, quantity, avg_cost, updated_at}, ordered by ticker."""
    rows = conn.execute(
        "SELECT ticker, quantity, avg_cost, updated_at FROM positions "
        "WHERE user_id = ? ORDER BY ticker",
        (user_id,),
    )
    return [dict(r) for r in rows]


def apply_trade(
    conn: sqlite3.Connection,
    ticker: str,
    side: str,
    quantity: float,
    price: float,
    user_id: str = DEFAULT_USER,
) -> dict:
    """Atomically execute a market order at `price`; raise TradeError if not allowed.

    Returns {ticker, side, quantity, price, executed_at, cash}.
    """
    conn.execute("BEGIN IMMEDIATE")
    try:
        cash = _apply(conn, user_id, ticker, side, quantity, price)
        executed_at = now_iso()
        conn.execute(
            "INSERT INTO trades (id, user_id, ticker, side, quantity, price, executed_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (new_id(), user_id, ticker, side, quantity, price, executed_at),
        )
        conn.execute("COMMIT")
    except BaseException:
        conn.execute("ROLLBACK")
        raise
    return {"ticker": ticker, "side": side, "quantity": quantity, "price": price,
            "executed_at": executed_at, "cash": cash}


def _apply(conn, user_id, ticker, side, quantity, price) -> float:
    """Update cash and position inside the open transaction; return new cash."""
    cash = get_cash(conn, user_id)
    row = conn.execute(
        "SELECT quantity, avg_cost FROM positions WHERE user_id = ? AND ticker = ?",
        (user_id, ticker),
    ).fetchone()
    held, avg_cost = (row["quantity"], row["avg_cost"]) if row else (0.0, 0.0)
    cost = quantity * price
    if side == "buy":
        if cost > cash + EPSILON:
            raise TradeError("Insufficient cash")
        new_qty = held + quantity
        avg_cost = (held * avg_cost + cost) / new_qty
        cash -= cost
    else:
        if quantity > held + EPSILON:
            raise TradeError("Insufficient shares")
        new_qty = held - quantity
        cash += cost
    conn.execute("UPDATE users_profile SET cash_balance = ? WHERE id = ?", (cash, user_id))
    _save_position(conn, user_id, ticker, new_qty, avg_cost)
    return cash


def _save_position(conn, user_id, ticker, quantity, avg_cost) -> None:
    """Upsert a position, or delete it when the quantity is effectively zero."""
    if quantity < EPSILON:
        conn.execute("DELETE FROM positions WHERE user_id = ? AND ticker = ?", (user_id, ticker))
        return
    conn.execute(
        "INSERT INTO positions (id, user_id, ticker, quantity, avg_cost, updated_at) "
        "VALUES (?, ?, ?, ?, ?, ?) "
        "ON CONFLICT (user_id, ticker) DO UPDATE SET "
        "quantity = excluded.quantity, avg_cost = excluded.avg_cost, updated_at = excluded.updated_at",
        (new_id(), user_id, ticker, quantity, avg_cost, now_iso()),
    )
