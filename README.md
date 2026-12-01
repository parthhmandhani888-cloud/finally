# FinAlly: AI Trading Workstation

FinAlly (Finance Ally) is a Bloomberg-style trading terminal with an AI copilot: live prices, a simulated $10,000 portfolio, and a chat assistant that can analyze positions and place trades. It is built by coding agents as the capstone of an agentic AI coding course.

## Status

🚧 In progress. The market data backend is complete; everything else is still to be built.

| Component | Status |
|---|---|
| Market data (simulator, Massive client, price cache, SSE router) | ✅ Done |
| FastAPI app, database, portfolio and watchlist API | Planned |
| AI chat (LiteLLM → OpenRouter/Cerebras) | Planned |
| Next.js frontend | Planned |
| Docker, start/stop scripts, E2E tests | Planned |

## Try it

Requires [uv](https://docs.astral.sh/uv/) and Python 3.12+.

```bash
cd backend
uv sync --extra dev
uv run market_data_demo.py     # live simulated prices in the terminal
uv run --extra dev pytest      # run the tests
```

No API keys are needed for either command.

## Planned architecture

One Docker container on port 8000: FastAPI serves the REST API, the SSE price stream, and a static Next.js frontend, with data stored in SQLite.

## Project structure

```
backend/     FastAPI uv project (market data in app/market/)
planning/    Specification and agent docs
```

## Documentation

- [planning/PLAN.md](planning/PLAN.md): full specification
- [planning/MARKET_DATA_SUMMARY.md](planning/MARKET_DATA_SUMMARY.md): market data design
- [backend/CLAUDE.md](backend/CLAUDE.md): backend developer guide

## License

[MIT](LICENSE)
