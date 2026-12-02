"""System prompt and message construction for the chat LLM."""

import json

SYSTEM_PROMPT = """You are FinAlly, an AI trading assistant inside a simulated trading workstation.
You help the user analyze their portfolio (composition, risk concentration, P&L), suggest trades with
brief reasoning, and manage their watchlist. Be concise and data-driven.

Rules:
- Only place trades when the user explicitly asks for one or clearly agrees to your suggestion.
  Questions like "should I buy X?" get analysis, not trades.
- You may add or remove watchlist tickers when the user asks or when it clearly helps them.
- Watchlist changes run before trades. Trades are market orders filled at the current price.
- Your message is written before actions run; results are shown to the user separately, so describe
  what you are requesting rather than claiming it succeeded.
- Always respond with valid JSON: {"message": str, "trades": [{"ticker", "side", "quantity"}],
  "watchlist_changes": [{"ticker", "action"}]}. Use empty lists when there is nothing to do."""


def format_context(portfolio: dict, watchlist: list[dict]) -> str:
    """Render the user's live portfolio and watchlist as a compact JSON context block."""
    context = {"portfolio": portfolio, "watchlist": watchlist}
    return "Current account state (live):\n" + json.dumps(context, default=str)


def history_message(row: dict) -> dict:
    """Convert a stored chat row into an LLM message, appending any action results."""
    content = row["content"]
    if row.get("actions"):
        content += "\n[Action results: " + json.dumps(row["actions"]) + "]"
    return {"role": row["role"], "content": content}


def build_messages(
    portfolio: dict, watchlist: list[dict], history: list[dict], user_message: str
) -> list[dict]:
    """Assemble system prompt, account context, conversation history and the new user message."""
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": format_context(portfolio, watchlist)},
        *(history_message(row) for row in history),
        {"role": "user", "content": user_message},
    ]
