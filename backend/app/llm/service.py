"""Chat orchestration: build context, call the LLM, run actions, store the exchange."""

from app import db, services
from app.llm.client import call_llm
from app.llm.prompt import build_messages
from app.llm.schema import ChatResponse, TradeRequest, WatchlistChange
from app.state import AppState

HISTORY_LIMIT = 20


async def run_watchlist_change(state: AppState, change: WatchlistChange) -> dict:
    """Apply one watchlist change and describe the outcome as an Action."""
    action = {"type": "watchlist", "ticker": change.ticker, "action": change.action}
    try:
        action["ticker"] = services.normalize_ticker(change.ticker)
        if change.action == "add":
            await services.add_watchlist_ticker(state, change.ticker)
        elif not await services.remove_watchlist_ticker(state, change.ticker):
            return {**action, "status": "error", "error": "Not in watchlist"}
    except ValueError as e:
        return {**action, "status": "error", "error": str(e)}
    return {**action, "status": "ok"}


async def run_trade(state: AppState, trade: TradeRequest) -> dict:
    """Execute one trade and describe the outcome as an Action."""
    action = {
        "type": "trade",
        "ticker": trade.ticker,
        "side": trade.side,
        "quantity": trade.quantity,
    }
    try:
        action["ticker"] = services.normalize_ticker(trade.ticker)
        result = await services.execute_trade(state, trade.ticker, trade.side, trade.quantity)
    except (db.TradeError, ValueError) as e:
        return {**action, "status": "error", "error": str(e)}
    return {**action, "status": "ok", "price": result["price"]}


async def run_actions(state: AppState, reply: ChatResponse) -> list[dict]:
    """Run watchlist changes then trades, in order; each fails independently."""
    actions = [await run_watchlist_change(state, c) for c in reply.watchlist_changes]
    return actions + [await run_trade(state, t) for t in reply.trades]


async def handle_chat(state: AppState, message: str) -> dict:
    """Process a user message end to end; raises LLMError before anything is stored or run."""
    history = db.get_chat_messages(state.db, limit=HISTORY_LIMIT)
    messages = build_messages(
        services.get_portfolio(state), services.get_watchlist_prices(state), history, message
    )
    reply = await call_llm(messages)
    actions = await run_actions(state, reply)
    db.add_chat_message(state.db, "user", message)
    db.add_chat_message(state.db, "assistant", reply.message, actions)
    return {"message": reply.message, "actions": actions}
