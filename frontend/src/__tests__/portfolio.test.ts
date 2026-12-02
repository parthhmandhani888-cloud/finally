import { describe, expect, it } from "vitest";
import { pnlColor } from "@/lib/heat";
import { livePortfolio } from "@/lib/portfolio";
import type { Portfolio, PriceUpdate } from "@/lib/types";

const tick = (ticker: string, price: number): PriceUpdate => ({
  ticker, price, previous_price: price, timestamp: 0, change: 0, change_percent: 0,
  direction: "flat", session_open: price, session_change_percent: 0,
});

const portfolio: Portfolio = {
  cash: 1000,
  total_value: 0,
  unrealized_pnl: 0,
  positions: [
    { ticker: "AAPL", quantity: 10, avg_cost: 100, current_price: 100, market_value: 1000, unrealized_pnl: 0, pnl_percent: 0 },
    { ticker: "ZZZ", quantity: 2, avg_cost: 50, current_price: null, market_value: 100, unrealized_pnl: 0, pnl_percent: 0 },
  ],
};

describe("livePortfolio", () => {
  it("revalues positions at live prices and sums totals", () => {
    const live = livePortfolio(portfolio, { AAPL: tick("AAPL", 110) });
    const aapl = live.positions[0];
    expect(aapl.market_value).toBe(1100);
    expect(aapl.unrealized_pnl).toBe(100);
    expect(aapl.pnl_percent).toBeCloseTo(10);
    expect(live.total_value).toBe(1000 + 1100 + 100);
    expect(live.unrealized_pnl).toBe(100);
  });

  it("values a position without a price at avg cost", () => {
    const zzz = livePortfolio(portfolio, {}).positions[1];
    expect(zzz.current_price).toBeNull();
    expect(zzz.market_value).toBe(100);
    expect(zzz.unrealized_pnl).toBe(0);
  });

  it("handles losses", () => {
    const aapl = livePortfolio(portfolio, { AAPL: tick("AAPL", 90) }).positions[0];
    expect(aapl.unrealized_pnl).toBe(-100);
    expect(aapl.pnl_percent).toBeCloseTo(-10);
  });
});

describe("pnlColor", () => {
  it("is neutral at zero and saturates at the extremes", () => {
    expect(pnlColor(0)).toBe("rgb(38, 48, 64)");
    expect(pnlColor(10)).toBe("rgb(47, 191, 113)");
    expect(pnlColor(-10)).toBe("rgb(229, 72, 77)");
  });
});
