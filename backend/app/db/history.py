"""Portfolio snapshots and chat messages."""

import json
import sqlite3

from .connection import new_id, now_iso
from .schema import DEFAULT_USER


def add_snapshot(conn: sqlite3.Connection, total_value: float, user_id: str = DEFAULT_USER) -> None:
    """Record the portfolio's total value now."""
    conn.execute(
        "INSERT INTO portfolio_snapshots (id, user_id, total_value, recorded_at) "
        "VALUES (?, ?, ?, ?)",
        (new_id(), user_id, total_value, now_iso()),
    )


def get_snapshots(
    conn: sqlite3.Connection, limit: int = 500, user_id: str = DEFAULT_USER
) -> list[dict]:
    """Latest `limit` snapshots as [{recorded_at, total_value}], oldest first."""
    rows = conn.execute(
        "SELECT recorded_at, total_value FROM portfolio_snapshots WHERE user_id = ? "
        "ORDER BY recorded_at DESC, rowid DESC LIMIT ?",
        (user_id, limit),
    )
    return [dict(r) for r in rows][::-1]


def add_chat_message(
    conn: sqlite3.Connection,
    role: str,
    content: str,
    actions: list | None = None,
    user_id: str = DEFAULT_USER,
) -> dict:
    """Store a chat message; `actions` is JSON-encoded. Returns the stored message."""
    msg = {"id": new_id(), "role": role, "content": content, "actions": actions,
           "created_at": now_iso()}
    conn.execute(
        "INSERT INTO chat_messages (id, user_id, role, content, actions, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (msg["id"], user_id, role, content,
         None if actions is None else json.dumps(actions), msg["created_at"]),
    )
    return msg


def get_chat_messages(
    conn: sqlite3.Connection, limit: int = 50, user_id: str = DEFAULT_USER
) -> list[dict]:
    """Latest `limit` messages as [{id, role, content, actions, created_at}], oldest first."""
    rows = conn.execute(
        "SELECT id, role, content, actions, created_at FROM chat_messages WHERE user_id = ? "
        "ORDER BY created_at DESC, rowid DESC LIMIT ?",
        (user_id, limit),
    )
    msgs = [dict(r) for r in rows][::-1]
    for m in msgs:
        m["actions"] = None if m["actions"] is None else json.loads(m["actions"])
    return msgs
