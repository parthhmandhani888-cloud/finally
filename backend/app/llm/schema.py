"""Structured output schema the LLM must return."""

from typing import Literal

from pydantic import BaseModel, Field


class TradeRequest(BaseModel):
    """A trade the assistant wants to execute."""

    ticker: str
    side: Literal["buy", "sell"]
    quantity: float


class WatchlistChange(BaseModel):
    """A watchlist modification the assistant wants to make."""

    ticker: str
    action: Literal["add", "remove"]


class ChatResponse(BaseModel):
    """Complete structured reply from the assistant."""

    message: str
    trades: list[TradeRequest] = Field(default_factory=list)
    watchlist_changes: list[WatchlistChange] = Field(default_factory=list)
