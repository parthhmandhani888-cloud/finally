"""Service fixtures: real DB + cache + a started simulator (no background loop needed)."""

import pytest

from app import db
from app.market import PriceCache
from app.market.simulator import SimulatorDataSource
from app.state import AppState


@pytest.fixture
async def state(tmp_path):
    """AppState tracking the default watchlist."""
    cache = PriceCache()
    source = SimulatorDataSource(price_cache=cache, update_interval=60)
    s = AppState(db=db.init_db(tmp_path / "t.db"), cache=cache, source=source)
    await source.start(db.get_watchlist(s.db))
    yield s
    await source.stop()
    s.db.close()
