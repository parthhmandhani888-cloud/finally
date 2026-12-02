import { expect, type APIRequestContext, type Page } from "@playwright/test";

export const DEFAULT_TICKERS = ["AAPL", "GOOGL", "MSFT", "AMZN", "TSLA", "NVDA", "META", "JPM", "V", "NFLX"];

/** Parse a displayed money string like "$10,000.00" into a number. */
export function parseMoney(text: string): number {
  return Number(text.replace(/[^0-9.-]/g, ""));
}

/** Read a money value shown in the element with the given testid. */
export async function moneyAt(page: Page, testId: string): Promise<number> {
  return parseMoney(await page.getByTestId(testId).innerText());
}

/** Open the app and wait until the SSE connection is live. */
export async function openApp(page: Page): Promise<void> {
  await page.goto("/");
  await expect(page.getByTestId("connection-status")).toHaveAttribute("data-status", "connected");
}

/** Fetch the portfolio JSON from the API. */
export async function getPortfolio(request: APIRequestContext) {
  const res = await request.get("/api/portfolio");
  expect(res.ok()).toBeTruthy();
  return res.json();
}

/** Quantity held for a ticker (0 if no position). */
export async function heldQuantity(request: APIRequestContext, ticker: string): Promise<number> {
  const { positions } = await getPortfolio(request);
  return positions.find((p: { ticker: string }) => p.ticker === ticker)?.quantity ?? 0;
}

/** Submit a trade through the trade bar. */
export async function tradeViaUi(page: Page, ticker: string, quantity: number, side: "buy" | "sell") {
  await page.getByTestId("trade-ticker").fill(ticker);
  await page.getByTestId("trade-quantity").fill(String(quantity));
  await page.getByTestId(`trade-${side}`).click();
}
