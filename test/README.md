# FinAlly E2E tests

Playwright tests against the running app. Specs run serially and share one database; `01-fresh-start` needs a fresh DB.

**In Docker (fresh DB, `LLM_MOCK=true`)** — from the repo root:

```bash
docker compose -f test/docker-compose.test.yml up --build --abort-on-container-exit --exit-code-from playwright
docker compose -f test/docker-compose.test.yml down -v
```

**Against an already-running app** (start it with `LLM_MOCK=true`):

```bash
cd test && npm ci && npx playwright install chromium
BASE_URL=http://localhost:8000 npx playwright test
```

Report: `npx playwright show-report`.
