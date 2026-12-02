"""Database path resolution, connection, schema creation and seeding."""

import os
import sqlite3
import uuid
from datetime import UTC, datetime
from pathlib import Path

from .schema import DEFAULT_CASH, DEFAULT_TICKERS, DEFAULT_USER, SCHEMA

REPO_ROOT = Path(__file__).resolve().parents[3]


def now_iso() -> str:
    """Current UTC time as an ISO-8601 string."""
    return datetime.now(UTC).isoformat()


def new_id() -> str:
    """New UUID4 string id."""
    return str(uuid.uuid4())


def db_path() -> Path:
    """DB file path from FINALLY_DB_PATH, defaulting to <repo root>/db/finally.db."""
    return Path(os.environ.get("FINALLY_DB_PATH") or REPO_ROOT / "db" / "finally.db")


def init_db(path: str | Path | None = None) -> sqlite3.Connection:
    """Open the database, create missing tables and seed defaults when empty.

    The connection is in autocommit mode; `apply_trade` opens explicit transactions.
    """
    path = Path(path or db_path())
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    _seed(conn)
    return conn


def _seed(conn: sqlite3.Connection) -> None:
    """Insert the default user and watchlist if the tables are empty."""
    now = now_iso()
    if conn.execute("SELECT COUNT(*) FROM users_profile").fetchone()[0] == 0:
        conn.execute(
            "INSERT INTO users_profile (id, cash_balance, created_at) VALUES (?, ?, ?)",
            (DEFAULT_USER, DEFAULT_CASH, now),
        )
    if conn.execute("SELECT COUNT(*) FROM watchlist").fetchone()[0] == 0:
        conn.executemany(
            "INSERT INTO watchlist (id, user_id, ticker, added_at) VALUES (?, ?, ?, ?)",
            [(new_id(), DEFAULT_USER, t, now) for t in DEFAULT_TICKERS],
        )
