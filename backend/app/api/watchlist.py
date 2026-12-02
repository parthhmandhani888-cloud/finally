"""Watchlist routes."""

from fastapi import APIRouter, HTTPException, Response, status
from pydantic import BaseModel

from app import services

from .deps import State

router = APIRouter(prefix="/api/watchlist", tags=["watchlist"])


class WatchlistAdd(BaseModel):
    """Ticker to add."""

    ticker: str


@router.get("")
def list_watchlist(state: State) -> list[dict]:
    """Watched tickers with latest price and session change."""
    return services.get_watchlist_prices(state)


@router.post("", status_code=status.HTTP_201_CREATED)
async def add(body: WatchlistAdd, state: State, response: Response) -> dict:
    """Add a ticker: 201 if new, 200 if already watched."""
    if not await services.add_watchlist_ticker(state, body.ticker):
        response.status_code = status.HTTP_200_OK
    return {"ticker": services.normalize_ticker(body.ticker)}


@router.delete("/{ticker}", status_code=status.HTTP_204_NO_CONTENT)
async def remove(ticker: str, state: State) -> None:
    """Remove a ticker; 404 if it is not watched."""
    if not await services.remove_watchlist_ticker(state, ticker):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Not in watchlist")
