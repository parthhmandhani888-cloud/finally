import { expect, test } from "@playwright/test";
import { openApp } from "./helpers";

test("add and remove a watchlist ticker", async ({ page }) => {
  await openApp(page);
  const row = page.getByTestId("watchlist-row-IBM");
  await expect(row).toHaveCount(0);

  await page.getByTestId("watchlist-add-input").fill("ibm");
  await page.getByTestId("watchlist-add-button").click();
  await expect(row).toBeVisible();
  await expect(page.getByTestId("watchlist-price-IBM")).toHaveText(/\d+\.\d{2}/);

  await page.getByTestId("watchlist-remove-IBM").click();
  await expect(row).toHaveCount(0);

  await page.reload();
  await expect(page.getByTestId("watchlist-row-AAPL")).toBeVisible();
  await expect(row).toHaveCount(0);
});
