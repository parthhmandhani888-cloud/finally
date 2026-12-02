import { expect, test } from "@playwright/test";
import { DEFAULT_TICKERS, moneyAt, openApp } from "./helpers";

/** Requires a fresh database (docker-compose.test.yml provides one). */
test("fresh start shows default watchlist, $10k cash and streaming prices", async ({ page }) => {
  await openApp(page);

  for (const ticker of DEFAULT_TICKERS) {
    await expect(page.getByTestId(`watchlist-row-${ticker}`)).toBeVisible();
  }
  expect(await moneyAt(page, "cash-balance")).toBe(10000);
  expect(await moneyAt(page, "total-value")).toBe(10000);

  const price = page.getByTestId("watchlist-price-AAPL");
  await expect(price).toHaveText(/\d+\.\d{2}/);
  const first = await price.innerText();
  await expect(price).not.toHaveText(first);
});
