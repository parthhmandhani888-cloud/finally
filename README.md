# FinAlly: AI Trading Workstation

FinAlly (Finance Ally) is a Bloomberg-style trading terminal with an AI copilot: live prices, a simulated $10,000 portfolio, and a chat assistant that can analyze positions and place trades. It is built by coding agents as the capstone of an agentic AI coding course.

## Quick start

Requires [Docker](https://www.docker.com/).

```bash
scripts/start_mac.sh            # macOS/Linux (add --build to rebuild the image)
scripts/stop_mac.sh             # stop; your data is kept
```

On Windows: `scripts\start_windows.ps1` (`-Build` to rebuild) and `scripts\stop_windows.ps1`.

Then open http://localhost:8000. The first run copies `.env.example` to `.env`; add your OpenRouter key there for AI chat.

## Environment variables (`.env`)

| Variable | Purpose |
|---|---|
| `OPENROUTER_API_KEY` | AI chat via OpenRouter/Cerebras. Without it, chat returns an error; everything else works |
| `MASSIVE_API_KEY` | Real market data from Massive (Polygon.io). **Paid plan required** (the free tier lacks the snapshot endpoint). Empty = built-in simulator |
| `LLM_MOCK` | `true` for deterministic mock chat replies (testing) |

## Reset

Data lives in the Docker volume `finally-data`. To start over with $10,000:

```bash
scripts/stop_mac.sh && docker volume rm finally-data
```

## Development

Requires [uv](https://docs.astral.sh/uv/) and Node.js 26.

```bash
cd backend && uv sync --extra dev
uv run --env-file ../.env uvicorn app.main:app --port 8000    # API on :8000
uv run --extra dev pytest                                     # backend tests

cd frontend && npm ci && npm run dev                          # UI on :3000, proxies /api to :8000
```

## Project structure

```
backend/     FastAPI uv project (API, SSE, market data, SQLite, LLM)
frontend/    Next.js static export
scripts/     Docker start/stop scripts
test/        Playwright E2E tests
planning/    Specification and agent docs
```

See [planning/PLAN.md](planning/PLAN.md) and [planning/CONTRACTS.md](planning/CONTRACTS.md) for the full specification.

## License

[MIT](LICENSE)
