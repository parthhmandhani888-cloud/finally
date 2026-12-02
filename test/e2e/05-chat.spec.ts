import { expect, test } from "@playwright/test";
import { heldQuantity, openApp } from "./helpers";

/** Requires LLM_MOCK=true (CONTRACTS §7). */
async function send(page: import("@playwright/test").Page, text: string) {
  await page.getByTestId("chat-input").fill(text);
  await page.getByTestId("chat-send").click();
}

test("plain message gets the mock reply", async ({ page }) => {
  await openApp(page);
  await send(page, "hello there");
  await expect(page.getByTestId("chat-message").filter({ hasText: "Mock response: I received your message." })).toBeVisible();
});

test("buy 1 AAPL executes a trade shown inline", async ({ page, request }) => {
  await openApp(page);
  const before = await heldQuantity(request, "AAPL");
  await send(page, "buy 1 AAPL");
  await expect(page.getByTestId("chat-action").filter({ hasText: "AAPL" }).last()).toHaveAttribute("data-status", "ok");
  await expect(page.getByTestId("position-row-AAPL")).toBeVisible();
  expect(await heldQuantity(request, "AAPL")).toBe(before + 1);
});

test("add PYPL updates the watchlist via chat", async ({ page }) => {
  await openApp(page);
  await send(page, "add PYPL");
  await expect(page.getByTestId("chat-action").filter({ hasText: "PYPL" }).last()).toHaveAttribute("data-status", "ok");
  await expect(page.getByTestId("watchlist-row-PYPL")).toBeVisible();
});
