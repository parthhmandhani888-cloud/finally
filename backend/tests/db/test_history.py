"""Tests for portfolio snapshots and chat messages."""

from app.db import add_chat_message, add_snapshot, get_chat_messages, get_snapshots


def test_snapshots_oldest_first(conn):
    for v in (1.0, 2.0, 3.0):
        add_snapshot(conn, v)
    snaps = get_snapshots(conn)
    assert [s["total_value"] for s in snaps] == [1.0, 2.0, 3.0]
    assert set(snaps[0]) == {"recorded_at", "total_value"}


def test_snapshots_limit_keeps_latest(conn):
    for v in range(10):
        add_snapshot(conn, float(v))
    assert [s["total_value"] for s in get_snapshots(conn, limit=3)] == [7.0, 8.0, 9.0]


def test_snapshots_empty(conn):
    assert get_snapshots(conn) == []


def test_chat_message_roundtrip_with_actions(conn):
    actions = [{"type": "trade", "ticker": "AAPL", "side": "buy", "quantity": 1,
                "status": "ok", "price": 190.0}]
    add_chat_message(conn, "user", "buy 1 AAPL")
    stored = add_chat_message(conn, "assistant", "Done", actions)
    msgs = get_chat_messages(conn, limit=50)
    assert [m["role"] for m in msgs] == ["user", "assistant"]
    assert msgs[0]["actions"] is None
    assert msgs[1]["actions"] == actions
    assert msgs[1] == stored
    assert set(msgs[0]) == {"id", "role", "content", "actions", "created_at"}


def test_chat_messages_limit_keeps_latest(conn):
    for i in range(5):
        add_chat_message(conn, "user", f"m{i}")
    assert [m["content"] for m in get_chat_messages(conn, limit=2)] == ["m3", "m4"]


def test_empty_actions_list_preserved(conn):
    add_chat_message(conn, "assistant", "hi", [])
    assert get_chat_messages(conn)[0]["actions"] == []
