import { expect, test } from "@playwright/test";

/**
 * Stretch: the stream is unreachable, then comes back; the client must reconnect.
 * Note: context.setOffline() does not cut an already-open SSE stream in Chromium,
 * so the outage is simulated by aborting stream requests with page.route.
 */
test("SSE reconnects after the stream becomes reachable again", async ({ page }) => {
  await page.route("**/api/stream/prices", (route) => route.abort());
  await page.goto("/");
  const status = page.getByTestId("connection-status");
  await expect(status).not.toHaveAttribute("data-status", "connected");
  await expect(status).toHaveAttribute("data-status", /reconnecting|disconnected/);

  await page.unroute("**/api/stream/prices");
  await expect(status).toHaveAttribute("data-status", "connected", { timeout: 20_000 });
  const price = page.getByTestId("watchlist-price-AAPL");
  await expect(price).toHaveText(/\d+\.\d{2}/);
  const first = await price.innerText();
  await expect(price).not.toHaveText(first);
});
