# Review of changes since `14550e1`

Reviewed 2026-12-01. Scope: `planning/PLAN.md` (+97 lines, new §13), `.claude/agents/change-reviewer.md` (new), `.claude/commands/doc-review.md` (new). No application code changed; the 73 existing backend tests pass.

**Verdict:** §13 is useful and its factual claims mostly hold up. Fix the High items before agents build from it: two recommendations would cause bugs if followed as written, one decision never reaches the contracts, and the plan now contradicts itself.

## High

### H1. Sync chat route conflicts with the async market source: `PLAN.md:511`
§13.3.8 offers "a plain `def` route or `acompletion()`" as equivalent. They are not. The same request applies watchlist changes, and `add_ticker()` / `remove_ticker()` are coroutines (`backend/app/market/interface.py`, confirmed by inspection). A `def` route runs in a worker thread, where it cannot await them, and bridging with `asyncio.run()` would mutate the unlocked `GBMSimulator` (`simulator.py:120-134`) while the event loop is in `step()` (`simulator.py:93`).
**Fix:** recommend only `async def` + `acompletion()`.

### H2. "One transaction, with checks inside" is not enough for SQLite: `PLAN.md:507`
Python's `sqlite3` does not open a transaction for a `SELECT`, even inside `with conn:`. Reproduced with two connections: both read $100 and both spent $80, leaving **-$60** (the same check-then-write order §13.3.4 intends to prevent).
**Fix:** require `BEGIN IMMEDIATE` before the checks, or a guarded `UPDATE ... SET cash_balance = cash_balance - ? WHERE cash_balance >= ?` with a rowcount check.

### H3. The daily-change fix never reaches the contracts: `PLAN.md:467`, `PLAN.md:498`
§13.1.2 prefers a backend-held baseline, but the `GET /api/watchlist` shape is `[{ticker, price|null}]` and the SSE shape (`PLAN.md:468`, `models.py:39-49`) has no baseline either. Following the contract makes the recommendation impossible to implement.
Also, "there is no data source" is true only of the simulator: Massive's `TickerSnapshot` has `todays_change_percent` and `prev_day`, which `massive_client.py:99-109` discards.
**Fix:** choose one option and add `baseline_price` or `change_percent` to the contract. Avoid reusing the name `change_percent`, which already means per-tick change.

### H4. The plan contradicts itself, and agents load all of it: `PLAN.md:462`
"Sections 1-12 are unchanged", but `CLAUDE.md` includes the whole file in each agent's context. Agents see both Node 20 (§11) and Node 24, `backend/db/` and `backend/app/db/`, free-tier polling and "won't work". Nothing says which wins. §13 is also about a third of the file by word count (1,654 of 4,799).
**Fix:** once decided, edit §§1-12, then delete §13 or move it to `planning/archive/`. Until then, state that §13 is advisory.

## Medium

### M1. Auto-adding to the watchlist has wrong side effects: `PLAN.md:480`
"Add it to the watchlist automatically, then trade" applies to sells too. Selling a held ticker the user deliberately unwatched (the case `PLAN.md:477` supports) re-adds it. A rejected buy or a 409 also leaves the watchlist changed.
**Fix:** start tracking on a buy; don't touch the watchlist on sells; say what happens on failure.

### M2. "Add PYPL and buy 5" always fails with Massive: `PLAN.md:480-481`
§13.2.5 requires "a price available", but a newly added Massive ticker has none until the next poll (`massive_client.py:66-70`). Add-then-buy in one response therefore hits the 409.
**Fix:** poll on add, or accept and document it as a failed action.

### M3. Normalising at the API boundary misses LLM actions: `PLAN.md:479`
LLM trades and watchlist changes do not come through an HTTP body, so `aapl` from the model would bypass it and create a separate simulator ticker (confirmed: `AAPL` and `aapl` coexist).
**Fix:** normalise in the shared service functions. Use `fullmatch` and `^[A-Z]{1,5}(\.[A-Z])?$` or similar: the proposed pattern accepts `A...`, and with Python's `re.match` a trailing newline (trim removes that if done first). Unknown symbols under Massive are still unanswered in an item marked [Decide].

### M4. Removal fix is incomplete: `PLAN.md:522`
Bumping `version` in `remove()` does not fix the stated example. `stream.py:80` skips empty dicts, so removing the last ticker sends nothing. Verified: no event even with the version bumped manually.
**Fix:** also drop the `if prices:` guard, or have the frontend remove the row when its DELETE succeeds (simplest).

### M5. Chat and other contracts remain incomplete: `PLAN.md:490-505`
- Chat actions are `{type, ..., status}`: the `...` is the part the frontend and tests need.
- Nothing specifies a `GET /api/chat` shape, though it is recommended at 505.
- 506 says business failures are 400, but 480 uses 409.
- 508 doesn't say whether `current_price` is null or `avg_cost` when no price exists.
- SSE uses Unix seconds; `recorded_at` / `executed_at` are ISO. State this.
- SSE will include held-but-unwatched tickers, so the watchlist must come from `/api/watchlist`, not from SSE keys (§6 says they are equivalent).

### M6. Open SSE connections block shutdown: missing from §13.3.10 / §13.3.12
Reproduced: with one SSE client, uvicorn was still running 12s after SIGTERM and lifespan cleanup ran only once the client was killed. Docker's default is to SIGKILL after 10s, so `docker stop` would be slow and skip cleanup.
**Fix:** run with `--timeout-graceful-shutdown 3` or similar, and re-test.

### M7. Placeholder key defeats the missing-key check: `PLAN.md:473`, `PLAN.md:510`
Auto-copying `.env.example` with §5's `your-openrouter-api-key-here` gives a non-empty key, so chat fails with a provider auth error instead of the "missing key" message.
**Fix:** leave the value empty in the example. Also note that §9's "There is an OPENROUTER_API_KEY in the .env" is not true in this checkout (no `.env` exists).

### M8. Dev-rewrite advice contradicts the Next.js docs: `PLAN.md:515`
The [static export guide](https://nextjs.org/docs/app/guides/static-exports) lists rewrites as unsupported and says using unsupported features in `next dev` errors.
**Fix:** set `output: 'export'` only for production builds, with rewrites only in dev. Check that SSE is not buffered through the proxy (not tested here).

### M9. The change-reviewer agent is under-specified: `.claude/agents/change-reviewer.md:1-6`
The body only names the output file. It never says to include untracked files (a plain `git diff` would miss two of this change's three files), to verify claims, or to rank findings. It has no `tools:` list, so a reviewer gets every tool, including unrestricted edit access. It silently overwrites `REVIEW.md`, which then appears as a change in the next review.
**Fix:** add 4-5 lines of instructions and a `tools:` list such as `Read, Grep, Glob, Bash, Write`; exclude `planning/REVIEW.md` from scope.

## Low

- **`PLAN.md:471` Node:** EOL date is right per the [release schedule](https://raw.githubusercontent.com/nodejs/Release/main/schedule.json), but Node 24 entered maintenance on 2026-10-20 and Node 26 became LTS on 2026-10-28. Given the "use LATEST" rule, recommend 26. My fetch of the cited EOL page did not show the date, so cite the schedule.
- **`PLAN.md:466` Massive:** confirmed. Also mention that Starter/Developer data is 15 minutes delayed and that snapshots clear at 3:30 AM EST, so even paid users may see missing prices before the market data refills.
- **`PLAN.md:462` [Decide] coverage:** only five items are tagged, yet 467, 505, 514 and 537 are also open choices. 514 gives no recommendation, despite "each item ends with a recommendation".
- **`PLAN.md:533-534`:** "one dependency covers all four visuals" conflicts with the next row, which hand-draws sparklines. State that they combine as Recharts + SVG polyline.
- **`PLAN.md:513` heartbeat:** comments keep proxies open but are invisible to `EventSource`, so they cannot drive the status dot. A non-200 response sets `CLOSED` permanently with no retry; plan a manual reconnect. With the simulator the stream is rarely idle, so this mainly matters for Massive.
- **`PLAN.md:509` retention:** deleting snapshots older than 24h gives an empty P&L chart after a day's downtime; downsampling or `LIMIT` would avoid it.
- **`PLAN.md:525` flat ticks:** confirmed (18.9% of 200k), but it varies widely: 4% for NVDA to 33% for JPM.
- **`PLAN.md:511` provider:** `allow_fallbacks: false` is right, but structured outputs also need `require_parameters: true`; otherwise response format is only a soft preference.
- **`PLAN.md:546-551` order:** step 2's API needs a running market source, which is wired in step 3. Swap them or do a health-check skeleton first. `.dockerignore` is not mentioned anywhere.
- **`.claude/commands/doc-review.md:1`:** stray trailing backtick; "oppurtinities" -> "opportunities"; no `description` frontmatter; no trailing newline. Re-running adds another section each time: say to replace an existing review section.
- **`.claude/agents/change-reviewer.md:3`:** stray space before the full stop; no trailing newline.

## Claims verified as correct

| Claim | Evidence |
|---|---|
| `.gitignore` gaps (469) | `git check-ignore`: `lib/` matches line 17; DB, `node_modules`, `.next`, `out` not ignored |
| SSE shape (468), no dotenv (472), wheel packages only `app` (470) | `stream.py:81`, `factory.py:24`, `pyproject.toml:27-28` |
| `remove_ticker()` clears price (477); random seeds (478) | `simulator.py:251-254`, `:151` |
| Simulator accepts `aapl`, `NOTREAL` (479) | Ran it |
| Duplicate routes (524) | Two calls return the same router with 2 routes |
| Massive poll race (521) | By reading `massive_client.py:72-108`; not reproduced |
| Free plan excluded (466) | Massive docs |

## Suggested order

1. Correct H1-H3 in §13.
2. Settle [Decide] items and M1-M5, merge into §§1-12 and archive §13 (H4).
3. Tidy the agent and command files (M9, Low).
4. Commit.
