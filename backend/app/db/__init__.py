"""SQLite data layer for FinAlly. Plain functions taking a connection first."""

from .connection import db_path, init_db
from .history import add_chat_message, add_snapshot, get_chat_messages, get_snapshots
from .portfolio import TradeError, apply_trade, get_cash, get_positions
from .schema import DEFAULT_CASH, DEFAULT_TICKERS
from .watchlist import add_watchlist, get_watchlist, remove_watchlist

__all__ = [
    "DEFAULT_CASH",
    "DEFAULT_TICKERS",
    "TradeError",
    "add_chat_message",
    "add_snapshot",
    "add_watchlist",
    "apply_trade",
    "db_path",
    "get_cash",
    "get_chat_messages",
    "get_positions",
    "get_snapshots",
    "get_watchlist",
    "init_db",
    "remove_watchlist",
]
