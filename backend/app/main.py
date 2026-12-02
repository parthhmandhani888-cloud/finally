"""FastAPI application: lifespan wiring, routers and static frontend."""

import asyncio
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app import db, services
from app.api import chat, health, portfolio, watchlist
from app.market import PriceCache, create_market_data_source, create_stream_router
from app.state import AppState

logger = logging.getLogger(__name__)

SNAPSHOT_SECONDS = 30
STATIC_DIR = Path(os.environ.get("STATIC_DIR") or Path(__file__).parents[1] / "static")


async def _snapshot_loop(state: AppState) -> None:
    """Record a portfolio snapshot now and every SNAPSHOT_SECONDS."""
    while True:
        services.record_snapshot(state)
        await asyncio.sleep(SNAPSHOT_SECONDS)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Open the DB, start market data for watched ∪ held tickers, run snapshots."""
    conn = db.init_db()
    cache = app.state.price_cache
    source = create_market_data_source(cache)
    state = AppState(db=conn, cache=cache, source=source)
    await source.start(services.tracked_tickers(state))
    app.state.finally_state = state
    task = asyncio.create_task(_snapshot_loop(state))
    yield
    task.cancel()
    await source.stop()
    conn.close()


def _bad_request(request: Request, exc: Exception) -> JSONResponse:
    """Business-rule and validation failures from services → 400."""
    return JSONResponse({"detail": str(exc)}, status_code=400)


def create_app() -> FastAPI:
    """Build the app: API routers first, then the static frontend at `/`."""
    app = FastAPI(title="FinAlly", lifespan=lifespan)
    app.state.price_cache = PriceCache()
    app.add_exception_handler(db.TradeError, _bad_request)
    app.add_exception_handler(ValueError, _bad_request)
    for module in (health, portfolio, watchlist, chat):
        app.include_router(module.router)
    app.include_router(create_stream_router(app.state.price_cache))
    if STATIC_DIR.is_dir():
        app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
    return app


app = create_app()
