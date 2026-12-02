import { expect, test } from "@playwright/test";
import { openApp, tradeViaUi } from "./helpers";

test("heatmap and P&L chart render with data after a trade", async ({ page, request }) => {
  await openApp(page);
  await tradeViaUi(page, "NVDA", 1, "buy");
  await expect(page.getByTestId("position-row-NVDA")).toBeVisible();

  const history = await (await request.get("/api/portfolio/history")).json();
  expect(history.length).toBeGreaterThan(0);

  const heatmap = page.getByTestId("heatmap");
  await expect(heatmap).toBeVisible();
  await expect(heatmap.getByTestId("heatmap-tile-NVDA")).toBeVisible();

  const pnl = page.getByTestId("pnl-chart");
  await expect(pnl).toBeVisible();
  await expect.poll(async () => Number(await pnl.getAttribute("data-points"))).toBeGreaterThan(0);
});
