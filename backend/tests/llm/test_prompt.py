from app.llm.prompt import build_messages, history_message


def test_build_messages_order_and_context():
    portfolio = {"cash": 5000.0, "total_value": 10000.0, "positions": [{"ticker": "AAPL"}]}
    watchlist = [{"ticker": "AAPL", "price": 190.0}]
    history = [
        {"role": "user", "content": "hi", "actions": None},
        {"role": "assistant", "content": "hello", "actions": None},
    ]
    msgs = build_messages(portfolio, watchlist, history, "buy 1 AAPL")
    assert [m["role"] for m in msgs] == ["system", "system", "user", "assistant", "user"]
    assert "FinAlly" in msgs[0]["content"]
    assert '"cash": 5000.0' in msgs[1]["content"] and '"price": 190.0' in msgs[1]["content"]
    assert msgs[-1]["content"] == "buy 1 AAPL"


def test_history_includes_action_results():
    row = {
        "role": "assistant",
        "content": "Done",
        "actions": [{"type": "trade", "status": "error", "error": "Insufficient cash"}],
    }
    assert "Insufficient cash" in history_message(row)["content"]
