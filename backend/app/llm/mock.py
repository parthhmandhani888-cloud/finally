"""Deterministic mock LLM replies for tests and keyless development (LLM_MOCK=true)."""

import re

from app.llm.schema import ChatResponse, TradeRequest, WatchlistChange

TRADE_RE = re.compile(r"\b(buy|sell)\s+(\d+(?:\.\d+)?)\s+([A-Za-z.]+)", re.IGNORECASE)
WATCH_RE = re.compile(r"\b(add|remove)\s+([A-Za-z.]+)", re.IGNORECASE)
ACTION_TEXT = "Mock: executing your request."
DEFAULT_TEXT = "Mock response: I received your message."


def mock_response(message: str) -> ChatResponse:
    """Return a fixed reply, with one trade or watchlist action if the message matches a trigger."""
    if m := TRADE_RE.search(message):
        side, qty, ticker = m.groups()
        trade = TradeRequest(ticker=ticker, side=side.lower(), quantity=float(qty))
        return ChatResponse(message=ACTION_TEXT, trades=[trade])
    if m := WATCH_RE.search(message):
        action, ticker = m.groups()
        change = WatchlistChange(ticker=ticker, action=action.lower())
        return ChatResponse(message=ACTION_TEXT, watchlist_changes=[change])
    return ChatResponse(message=DEFAULT_TEXT)
