import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app import db
from app.api import chat
from app.llm import client
from app.llm.schema import ChatResponse, TradeRequest, WatchlistChange
from app.llm.service import handle_chat, run_actions
from app.market.cache import PriceCache
from app.state import AppState


class FakeSource:
    """Market source stub recording tracked tickers."""

    def __init__(self):
        self.tickers = set()

    async def add_ticker(self, ticker):
        self.tickers.add(ticker)

    async def remove_ticker(self, ticker):
        self.tickers.discard(ticker)

    def get_tickers(self):
        return list(self.tickers)


@pytest.fixture
def state(tmp_path, monkeypatch):
    monkeypatch.setenv("LLM_MOCK", "true")
    cache = PriceCache()
    for t, p in {"AAPL": 100.0, "PYPL": 50.0}.items():
        cache.update(t, p)
    return AppState(db=db.init_db(tmp_path / "t.db"), cache=cache, source=FakeSource())


async def test_mock_buy_executes_and_stores(state):
    out = await handle_chat(state, "buy 2 AAPL")
    assert out["actions"] == [
        {
            "type": "trade",
            "ticker": "AAPL",
            "side": "buy",
            "quantity": 2.0,
            "status": "ok",
            "price": 100.0,
        }
    ]
    assert db.get_cash(state.db) == pytest.approx(9800.0)
    rows = db.get_chat_messages(state.db)
    assert [r["role"] for r in rows] == ["user", "assistant"]
    assert rows[1]["actions"] == out["actions"]


async def test_watchlist_before_trades_and_independent_failures(state):
    reply = ChatResponse(
        message="x",
        trades=[
            TradeRequest(ticker="AAPL", side="sell", quantity=5),
            TradeRequest(ticker="pypl", side="buy", quantity=1),
        ],
        watchlist_changes=[
            WatchlistChange(ticker="ZZZZ", action="remove"),
            WatchlistChange(ticker="pypl", action="add"),
        ],
    )
    actions = await run_actions(state, reply)
    assert [(a["type"], a["ticker"], a["status"]) for a in actions] == [
        ("watchlist", "ZZZZ", "error"),
        ("watchlist", "PYPL", "ok"),
        ("trade", "AAPL", "error"),
        ("trade", "PYPL", "ok"),
    ]
    assert actions[0]["error"] == "Not in watchlist"
    assert "PYPL" in db.get_watchlist(state.db)


async def test_invalid_ticker_reported(state):
    reply = ChatResponse(
        message="x", watchlist_changes=[WatchlistChange(ticker="123!", action="add")]
    )
    [action] = await run_actions(state, reply)
    assert action["status"] == "error" and action["error"] == "Invalid ticker"


async def test_llm_failure_runs_nothing(state, monkeypatch):
    monkeypatch.setenv("LLM_MOCK", "false")
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    with pytest.raises(client.LLMError):
        await handle_chat(state, "buy 1 AAPL")
    assert db.get_chat_messages(state.db) == []
    assert db.get_cash(state.db) == 10000.0


def make_client(state):
    app = FastAPI()
    app.include_router(chat.router)
    app.state.finally_state = state
    return TestClient(app)


def test_routes(state):
    c = make_client(state)
    r = c.post("/api/chat", json={"message": "hello"})
    assert r.status_code == 200
    assert r.json() == {"message": "Mock response: I received your message.", "actions": []}
    history = c.get("/api/chat").json()
    assert [m["role"] for m in history] == ["user", "assistant"]
    assert set(history[0]) == {"id", "role", "content", "actions", "created_at"}


def test_route_502_on_llm_failure(state, monkeypatch):
    async def boom(**kwargs):
        raise TimeoutError("timed out")

    monkeypatch.setenv("LLM_MOCK", "false")
    monkeypatch.setenv("OPENROUTER_API_KEY", "k")
    monkeypatch.setattr(client, "acompletion", boom)
    r = make_client(state).post("/api/chat", json={"message": "buy 1 AAPL"})
    assert r.status_code == 502 and "timed out" in r.json()["detail"]
