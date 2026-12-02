"""HTTP status codes and response shapes (CONTRACTS §5)."""


def _trade(client, ticker, side, quantity):
    return client.post("/api/portfolio/trade", json={"ticker": ticker, "side": side, "quantity": quantity})


def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_fresh_portfolio(client):
    body = client.get("/api/portfolio").json()
    assert body == {"cash": 10000.0, "total_value": 10000.0, "unrealized_pnl": 0.0, "positions": []}


def test_watchlist_has_defaults_with_prices(client):
    rows = client.get("/api/watchlist").json()
    assert len(rows) == 10
    assert set(rows[0]) == {"ticker", "price", "session_open", "session_change_percent"}
    assert all(r["price"] is not None for r in rows)


def test_buy_then_sell(client):
    r = _trade(client, "aapl", "buy", 2)
    assert r.status_code == 200
    body = r.json()
    assert set(body) == {"ticker", "side", "quantity", "price", "executed_at", "cash"}
    assert body["ticker"] == "AAPL"
    pos = client.get("/api/portfolio").json()["positions"]
    assert [p["ticker"] for p in pos] == ["AAPL"]
    assert set(pos[0]) == {"ticker", "quantity", "avg_cost", "current_price",
                           "market_value", "unrealized_pnl", "pnl_percent"}
    assert _trade(client, "AAPL", "sell", 2).status_code == 200
    assert client.get("/api/portfolio").json()["positions"] == []


def test_trade_business_errors_are_400(client):
    assert _trade(client, "AAPL", "buy", 1_000_000).json() == {"detail": "Insufficient cash"}
    assert _trade(client, "AAPL", "sell", 1).status_code == 400
    assert _trade(client, "AAPL", "buy", 0).status_code == 400
    assert _trade(client, "NOT_A_TICKER", "buy", 1).json() == {"detail": "Invalid ticker"}


def test_trade_malformed_is_422(client):
    assert _trade(client, "AAPL", "hold", 1).status_code == 422
    assert client.post("/api/portfolio/trade", json={"ticker": "AAPL"}).status_code == 422


def test_history_records_trade_snapshot(client):
    before = len(client.get("/api/portfolio/history").json())
    _trade(client, "AAPL", "buy", 1)
    rows = client.get("/api/portfolio/history").json()
    assert len(rows) == before + 1
    assert set(rows[-1]) == {"recorded_at", "total_value"}


def test_watchlist_add_and_remove(client):
    assert client.post("/api/watchlist", json={"ticker": " pypl "}).status_code == 201
    r = client.post("/api/watchlist", json={"ticker": "PYPL"})
    assert (r.status_code, r.json()) == (200, {"ticker": "PYPL"})
    assert "PYPL" in [w["ticker"] for w in client.get("/api/watchlist").json()]
    assert client.delete("/api/watchlist/pypl").status_code == 204
    assert client.delete("/api/watchlist/PYPL").status_code == 404


def test_watchlist_invalid_ticker_is_400(client):
    assert client.post("/api/watchlist", json={"ticker": "12345"}).status_code == 400


def test_stream_route_registered(client):
    paths = [r.path for r in client.app.routes]
    assert paths.count("/api/stream/prices") == 1


def test_static_mount_serves_index_without_shadowing_api(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    import app.main as main

    static = tmp_path / "static"
    static.mkdir()
    (static / "index.html").write_text("<h1>FinAlly</h1>")
    monkeypatch.setattr(main, "STATIC_DIR", static)
    monkeypatch.setenv("FINALLY_DB_PATH", str(tmp_path / "s.db"))
    with TestClient(main.create_app()) as c:
        assert "FinAlly" in c.get("/").text
        assert c.get("/api/health").json() == {"status": "ok"}
