import pytest
from pydantic import ValidationError

from app.llm.schema import ChatResponse


def test_full_response_parses():
    raw = (
        '{"message": "ok", "trades": [{"ticker": "AAPL", "side": "buy", "quantity": 10}],'
        ' "watchlist_changes": [{"ticker": "PYPL", "action": "add"}]}'
    )
    r = ChatResponse.model_validate_json(raw)
    assert r.trades[0].quantity == 10
    assert r.watchlist_changes[0].action == "add"


def test_message_only_defaults_empty_lists():
    r = ChatResponse.model_validate_json('{"message": "hi"}')
    assert r.trades == [] and r.watchlist_changes == []


@pytest.mark.parametrize(
    "raw",
    [
        "not json",
        '{"trades": []}',
        '{"message": "x", "trades": [{"ticker": "A", "side": "short", "quantity": 1}]}',
    ],
)
def test_malformed_rejected(raw):
    with pytest.raises(ValidationError):
        ChatResponse.model_validate_json(raw)
