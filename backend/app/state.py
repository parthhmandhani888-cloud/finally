"""Shared application state."""

import sqlite3
from dataclasses import dataclass

from app.market import MarketDataSource, PriceCache


@dataclass
class AppState:
    """Everything request handlers and services need; stored on `app.state.finally_state`."""

    db: sqlite3.Connection
    cache: PriceCache
    source: MarketDataSource
