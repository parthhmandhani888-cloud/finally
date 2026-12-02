"""Tests for session baseline, cache removal signalling and the SSE generator."""

import json
from unittest.mock import AsyncMock, MagicMock

from fastapi import FastAPI

from app.market.cache import PriceCache
from app.market.simulator import SimulatorDataSource
from app.market.stream import _generate_events, create_stream_router


def test_session_open_is_first_price():
    cache = PriceCache()
    cache.update("AAPL", 100.0)
    update = cache.update("AAPL", 110.0)
    assert update.session_open == 100.0
    assert update.session_change_percent == 10.0
    assert update.to_dict()["session_change_percent"] == 10.0


def test_session_open_survives_remove():
    cache = PriceCache()
    cache.update("AAPL", 100.0)
    cache.remove("AAPL")
    assert cache.update("AAPL", 90.0).session_open == 100.0


def test_remove_bumps_version():
    cache = PriceCache()
    cache.update("AAPL", 100.0)
    v = cache.version
    cache.remove("AAPL")
    assert cache.version == v + 1


def test_stream_router_factory_is_idempotent():
    cache = PriceCache()
    create_stream_router(cache)
    app = FastAPI()
    app.include_router(create_stream_router(cache))
    paths = [r.path for r in app.routes if r.path == "/api/stream/prices"]
    assert paths == ["/api/stream/prices"]


def _request(disconnect_after: int) -> MagicMock:
    request = MagicMock()
    request.is_disconnected = AsyncMock(side_effect=[False] * disconnect_after + [True])
    return request


async def test_stream_sends_empty_dict():
    events = [e async for e in _generate_events(PriceCache(), _request(1), interval=0)]
    assert events == ["retry: 1000\n\n", "data: {}\n\n"]


async def test_stream_sends_prices_then_heartbeat():
    cache = PriceCache()
    cache.update("AAPL", 100.0)
    events = [e async for e in _generate_events(cache, _request(2), interval=0, heartbeat=0)]
    assert json.loads(events[1].removeprefix("data: "))["AAPL"]["session_open"] == 100.0
    assert events[2] == ": ping\n\n"


async def test_simulator_normalises_ticker_case():
    cache = PriceCache()
    source = SimulatorDataSource(price_cache=cache)
    await source.start([])
    await source.add_ticker(" pypl ")
    assert source.get_tickers() == ["PYPL"]
    await source.remove_ticker("pypl")
    assert source.get_tickers() == []
    await source.stop()
