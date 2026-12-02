from types import SimpleNamespace

import pytest

from app.llm import client
from app.llm.client import LLMError, call_llm
from app.llm.mock import ACTION_TEXT, DEFAULT_TEXT, mock_response


@pytest.mark.parametrize(
    "msg,side,qty,ticker",
    [
        ("buy 1 AAPL", "buy", 1, "AAPL"),
        ("Please BUY 2.5 nvda now", "buy", 2.5, "nvda"),
        ("sell 3 TSLA", "sell", 3, "TSLA"),
    ],
)
def test_mock_trades(msg, side, qty, ticker):
    r = mock_response(msg)
    assert r.message == ACTION_TEXT and r.watchlist_changes == []
    assert (r.trades[0].side, r.trades[0].quantity, r.trades[0].ticker) == (side, qty, ticker)


@pytest.mark.parametrize("msg,action", [("add PYPL", "add"), ("Remove pypl", "remove")])
def test_mock_watchlist(msg, action):
    r = mock_response(msg)
    assert r.trades == [] and r.watchlist_changes[0].action == action
    assert r.watchlist_changes[0].ticker.upper() == "PYPL"


def test_mock_default():
    r = mock_response("how is my portfolio?")
    assert r.message == DEFAULT_TEXT and r.trades == [] and r.watchlist_changes == []


async def test_call_llm_uses_mock(monkeypatch):
    monkeypatch.setenv("LLM_MOCK", "true")
    r = await call_llm([{"role": "user", "content": "buy 1 AAPL"}])
    assert r.trades[0].ticker == "AAPL"


async def test_missing_key_raises(monkeypatch):
    monkeypatch.delenv("LLM_MOCK", raising=False)
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    with pytest.raises(LLMError, match="OPENROUTER_API_KEY"):
        await call_llm([{"role": "user", "content": "hi"}])


def fake_completion(content=None, exc=None):
    async def _fake(**kwargs):
        if exc:
            raise exc
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))])

    return _fake


@pytest.fixture
def live(monkeypatch):
    monkeypatch.delenv("LLM_MOCK", raising=False)
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    return monkeypatch


async def test_live_parses_structured_output(live):
    live.setattr(client, "acompletion", fake_completion('{"message": "hi", "trades": []}'))
    assert (await call_llm([{"role": "user", "content": "hi"}])).message == "hi"


async def test_live_malformed_json_raises(live):
    live.setattr(client, "acompletion", fake_completion("not json"))
    with pytest.raises(LLMError):
        await call_llm([{"role": "user", "content": "hi"}])


async def test_live_timeout_raises(live):
    live.setattr(client, "acompletion", fake_completion(exc=TimeoutError("timed out")))
    with pytest.raises(LLMError, match="timed out"):
        await call_llm([{"role": "user", "content": "hi"}])
