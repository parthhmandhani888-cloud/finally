# FinAlly — Team Contracts (authoritative)

Decided 2026-12-02 by the team lead. **Where this file conflicts with PLAN.md (§§1–13) or REVIEW.md, this file wins.** Agents: read it fully before writing code. If you must change a contract, message the lead and affected teammates first, then update this file.

## 1. Ownership

| Owner | Files |
|---|---|
| Database Engineer (`db-engineer`) | `backend/app/db/**`, `backend/tests/db/**` |
| Backend API Engineer (`backend-engineer`) | `backend/app/main.py`, `backend/app/state.py`, `backend/app/api/**` (except `chat.py`), `backend/app/services/**`, `backend/app/market/**`, `backend/tests/{api,services,market}/**` |
| LLM Engineer (`llm-engineer`) | `backend/app/llm/**`, `backend/app/api/chat.py`, `backend/tests/llm/**` |
| Frontend Engineer (`frontend-engineer`) | `frontend/**` |
| DevOps Engineer (`devops-engineer`) | `Dockerfile`, `.dockerignore`, `scripts/**`, `README.md`, `.env.example` |
| Integration Tester (`integration-tester`) | `test/**` |

Only edit files you own. Need a change elsewhere? Message the owner. `backend/pyproject.toml`: add deps with `uv add` only (LLM engineer adds `litellm`; others ask first if adding anything).

## 2. Decisions on the open items

- **Massive**: requires a paid plan (full-market snapshot). Free tier unsupported; document it. Simulator is the default.
- **Daily change**: backend-held baseline. `PriceCache` records `session_open` = first price seen for a ticker since backend start. Exposed as `session_open` and `session_change_percent` (SSE + watchlist). Resets on restart — accepted.
- **Tracked tickers** = union of watchlist and held positions. Removing a watched ticker that is still held keeps it tracked. Applied at startup too.
- **Prices reset on restart**: accepted. Unseeded tickers get a deterministic seed price from the ticker name (e.g. `50 + (crc32(ticker) % 25000)/100`), not random.
- **Ticker validation**: in the shared service layer (so LLM actions are covered too): `ticker.strip().upper()`, then `re.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?", t)`, else `ValueError("Invalid ticker")`. Unknown symbols are accepted in simulator mode.
- **Buying an untracked ticker**: the service starts tracking it (market source only, *not* the watchlist), then trades. No price → 400 `"No price available for X"`. Sells never touch the watchlist.
- **LLM actions**: watchlist changes first, then trades, in order. Each fails independently, reported per action. No second LLM call. Model trades only on explicit request/agreement.
- **Reset**: out of scope; document `docker volume rm finally-data`.
- **P&L**: `unrealized_pnl` only (per position and total). P&L chart plots `total_value` over time.
- **Charts**: Recharts for the main chart, P&L line, and treemap. Sparklines are a plain SVG `<polyline>`.
- **Node**: `node:26-slim` (current LTS). `npm ci`.
- **No docker-compose.yml** at root (scripts only). Windows scripts included.

## 3. Data layer (`app/db`) — owned by db-engineer

- DB path: env `FINALLY_DB_PATH`, default `<repo root>/db/finally.db`. Create parent dir if missing.
- `init_db(path) -> sqlite3.Connection`: open (`check_same_thread=False`, `row_factory=sqlite3.Row`), `CREATE TABLE IF NOT EXISTS` all tables from PLAN.md §7, seed default user ($10,000) and 10 watchlist tickers only when empty. Called once at startup.
- Times stored as ISO-8601 UTC strings. IDs UUID4 strings. `user_id="default"` everywhere (parameter default).
- Plain functions taking `conn` first. Suggested set (db-engineer finalises names in `app/db/__init__.py` and messages backend + llm engineers):
  - `get_cash(conn)`, `get_positions(conn) -> list[dict]`, `get_watchlist(conn) -> list[str]`
  - `add_watchlist(conn, ticker) -> bool` (False if existed), `remove_watchlist(conn, ticker) -> bool`
  - `apply_trade(conn, ticker, side, quantity, price) -> dict` — **atomic**: `BEGIN IMMEDIATE`, check cash (buy) / shares (sell), update cash, upsert position (weighted avg cost on buy; unchanged on sell; delete row when qty < 1e-9), insert trade, commit. Raises `TradeError(msg)` (defined in `app/db`) on insufficient cash/shares. Returns `{ticker, side, quantity, price, executed_at, cash}`.
  - `add_snapshot(conn, total_value)`, `get_snapshots(conn, limit=500)` oldest-first
  - `add_chat_message(conn, role, content, actions=None)`, `get_chat_messages(conn, limit)` oldest-first, `actions` decoded from JSON.

## 4. Services (`app/services`) — owned by backend-engineer

`app/state.py`: `@dataclass AppState(db: sqlite3.Connection, cache: PriceCache, source: MarketDataSource)`, stored on `app.state.finally_state`.

Shared async functions the LLM engineer calls:
- `normalize_ticker(t) -> str` (raises `ValueError`)
- `async execute_trade(state, ticker, side, quantity) -> dict` — validates `side in {"buy","sell"}`, quantity finite and > 0; raises `TradeError` / `ValueError`. Records a snapshot after success.
- `async add_watchlist_ticker(state, ticker) -> bool`, `async remove_watchlist_ticker(state, ticker) -> bool`
- `get_portfolio(state) -> dict` (shape below)

Position with no live price: `current_price: null`, valued at `avg_cost`, pnl 0.

## 5. HTTP API

All JSON. Errors: `{"detail": "..."}`. Business-rule failures (insufficient cash/shares, invalid ticker, no price) → **400**. Malformed body → 422 (FastAPI default). Timestamps in REST are ISO strings; SSE timestamps are Unix seconds.

```text
GET  /api/health              {"status": "ok"}
GET  /api/portfolio           {cash, total_value, unrealized_pnl,
                               positions: [{ticker, quantity, avg_cost, current_price|null,
                                            market_value, unrealized_pnl, pnl_percent}]}
POST /api/portfolio/trade     body {ticker, side: "buy"|"sell", quantity}
                              -> {ticker, side, quantity, price, executed_at, cash}
GET  /api/portfolio/history   [{recorded_at, total_value}]          oldest first, last 500
GET  /api/watchlist           [{ticker, price|null, session_open|null, session_change_percent|null}]
POST /api/watchlist           body {ticker} -> 201 {ticker}; already present -> 200 {ticker}
DELETE /api/watchlist/{t}     204; not in watchlist -> 404
GET  /api/chat                [{id, role, content, actions|null, created_at}]   last 50, oldest first
POST /api/chat                body {message} -> {message, actions: [Action]}
                              LLM failure/timeout(30s)/missing key -> 502 {detail}, no actions run
```

`Action` (what the frontend renders inline and tests assert):
```json
{"type": "trade", "ticker": "AAPL", "side": "buy", "quantity": 10, "status": "ok", "price": 190.12}
{"type": "trade", "ticker": "AAPL", "side": "sell", "quantity": 999, "status": "error", "error": "Insufficient shares"}
{"type": "watchlist", "ticker": "PYPL", "action": "add", "status": "ok"}
{"type": "watchlist", "ticker": "ZZZZ", "action": "remove", "status": "error", "error": "Not in watchlist"}
```
The assistant chat row stores `actions` as this list. Past action results are included in LLM history.

## 6. SSE — `GET /api/stream/prices`

- One event per change: `data: {"AAPL": {ticker, price, previous_price, timestamp, change, change_percent, direction, session_open, session_change_percent}, ...}`. `change_percent` is per-tick.
- Send even when the dict is empty (drop the `if prices:` guard). `PriceCache.remove()` bumps `version`.
- Heartbeat comment `: ping\n\n` every 15s. Router created inside `create_stream_router()`.
- Keys include held-but-unwatched tickers: the **watchlist UI comes from `/api/watchlist`**, prices from SSE.
- Frontend status dot: green after `onopen`, yellow while `readyState === CONNECTING`, red when `CLOSED` (then retry manually every 3s).
- Flash only when `direction !== "flat"`.

## 7. LLM (`app/llm`) — owned by llm-engineer

- `async def` route, `litellm.acompletion`, model `openrouter/openai/gpt-oss-120b`, provider `{"order": ["cerebras"], "allow_fallbacks": false, "require_parameters": true}`, Pydantic structured output per PLAN.md §9. Timeout 30s. Use the cerebras-inference skill.
- Context: cash, positions with P&L, watchlist with prices, total value; last 20 chat messages.
- `LLM_MOCK=true` triggers (case-insensitive, checked in order):
  - message contains `buy` and matches `buy <qty> <TICKER>` → trade buy
  - matches `sell <qty> <TICKER>` → trade sell
  - matches `add <TICKER>` → watchlist add; `remove <TICKER>` → watchlist remove
  - otherwise → message `"Mock response: I received your message."`, no actions
  Mock reply text for actions: `"Mock: executing your request."`

## 8. App wiring & serving (backend-engineer)

- Lifespan: `init_db` → `PriceCache` → `create_market_data_source` → `start(watchlist ∪ held)` → snapshot task (every 30s) → yield → stop.
- Routers registered first; then, if `STATIC_DIR` (env, default `backend/static`) exists, mount `StaticFiles(directory, html=True)` at `/`.
- Run: `uv run --env-file ../.env uvicorn app.main:app --port 8000` (dev). Docker: `--timeout-graceful-shutdown 3`.

## 9. Frontend dev

- `next.config.ts`: `output: 'export'` only when `NODE_ENV === 'production'`; in dev, `rewrites` `/api/:path*` → `http://localhost:8000/api/:path*`. Verify SSE isn't buffered through the proxy; if it is, connect EventSource directly to `NEXT_PUBLIC_API_BASE` in dev.
- Build output `frontend/out/` → copied to `backend/static/` in Docker.
- Add `data-testid` on: watchlist rows (`watchlist-row-<TICKER>`), price cells (`watchlist-price-<TICKER>`), cash (`cash-balance`), total (`total-value`), connection dot (`connection-status` with `data-status` = `connected` | `reconnecting` | `disconnected`), trade inputs/buttons (`trade-ticker`, `trade-quantity`, `trade-buy`, `trade-sell`), positions rows (`position-row-<TICKER>`), chat input/send/messages (`chat-input`, `chat-send`, `chat-message`), chat actions (`chat-action`), heatmap (`heatmap`), P&L chart (`pnl-chart`), watchlist add input/button (`watchlist-add-input`, `watchlist-add-button`), remove buttons (`watchlist-remove-<TICKER>`).

## 10. Docker

- Stage 1 `node:26-slim`: `npm ci && npm run build`. Stage 2 `python:3.12-slim` + uv: `uv sync --frozen --no-dev`, copy `frontend/out` → `/app/backend/static`. `ENV FINALLY_DB_PATH=/app/db/finally.db`. `EXPOSE 8000`. CMD uvicorn with `--host 0.0.0.0 --port 8000 --timeout-graceful-shutdown 3`.
- Run: `docker run -d --name finally -v finally-data:/app/db -p 8000:8000 --env-file .env finally`. Start scripts copy `.env.example` → `.env` if missing.
- Docker needs to run outside the Claude sandbox (socket is blocked); request that when needed.
