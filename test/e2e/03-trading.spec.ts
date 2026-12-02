import { expect, test } from "@playwright/test";
import { heldQuantity, moneyAt, openApp, tradeViaUi } from "./helpers";

test("buy shares: cash decreases and position appears", async ({ page, request }) => {
  await openApp(page);
  const cashBefore = await moneyAt(page, "cash-balance");
  const qtyBefore = await heldQuantity(request, "MSFT");

  await tradeViaUi(page, "MSFT", 2, "buy");

  await expect(page.getByTestId("position-row-MSFT")).toBeVisible();
  await expect.poll(() => moneyAt(page, "cash-balance")).toBeLessThan(cashBefore);
  expect(await heldQuantity(request, "MSFT")).toBe(qtyBefore + 2);
});

test("sell shares: cash increases, position updates then disappears", async ({ page, request }) => {
  await openApp(page);
  const qty = await heldQuantity(request, "MSFT");
  expect(qty).toBeGreaterThanOrEqual(2);
  const row = page.getByTestId("position-row-MSFT");

  const cashBefore = await moneyAt(page, "cash-balance");
  await tradeViaUi(page, "MSFT", 1, "sell");
  await expect.poll(() => moneyAt(page, "cash-balance")).toBeGreaterThan(cashBefore);
  await expect.poll(() => heldQuantity(request, "MSFT")).toBe(qty - 1);
  await expect(row).toBeVisible();

  await tradeViaUi(page, "MSFT", qty - 1, "sell");
  await expect(row).toHaveCount(0);
  expect(await heldQuantity(request, "MSFT")).toBe(0);
});

test("selling more than owned is rejected and cash is unchanged", async ({ page, request }) => {
  await openApp(page);
  const cashBefore = (await (await request.get("/api/portfolio")).json()).cash;

  const res = await request.post("/api/portfolio/trade", { data: { ticker: "NFLX", side: "sell", quantity: 999 } });
  expect(res.status()).toBe(400);
  expect((await (await request.get("/api/portfolio")).json()).cash).toBe(cashBefore);
});
