"""Portfolio, trade and history routes."""

from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

from app import db, services

from .deps import State

router = APIRouter(prefix="/api/portfolio", tags=["portfolio"])


class TradeRequest(BaseModel):
    """A market order."""

    ticker: str
    side: Literal["buy", "sell"]
    quantity: float


@router.get("")
def get_portfolio(state: State) -> dict:
    """Cash, valued positions, total value and unrealized P&L."""
    return services.get_portfolio(state)


@router.post("/trade")
async def trade(body: TradeRequest, state: State) -> dict:
    """Execute a market order at the current price."""
    return await services.execute_trade(state, body.ticker, body.side, body.quantity)


@router.get("/history")
def history(state: State) -> list[dict]:
    """Portfolio value snapshots, oldest first (last 500)."""
    return db.get_snapshots(state.db)
