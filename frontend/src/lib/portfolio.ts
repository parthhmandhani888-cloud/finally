import type { Portfolio, Position, PriceMap } from "./types";

/** Re-value a position at the live SSE price (falls back to the backend's price, then avg cost). */
export function livePosition(p: Position, prices: PriceMap): Position {
  const current = prices[p.ticker]?.price ?? p.current_price;
  const mark = current ?? p.avg_cost;
  const cost = p.quantity * p.avg_cost;
  const market_value = p.quantity * mark;
  const unrealized_pnl = market_value - cost;
  return {
    ...p,
    current_price: current,
    market_value,
    unrealized_pnl,
    pnl_percent: cost ? (unrealized_pnl / cost) * 100 : 0,
  };
}

/** Portfolio with positions and totals recomputed from live prices. */
export function livePortfolio(portfolio: Portfolio, prices: PriceMap): Portfolio {
  const positions = portfolio.positions.map((p) => livePosition(p, prices));
  const invested = positions.reduce((sum, p) => sum + p.market_value, 0);
  const unrealized_pnl = positions.reduce((sum, p) => sum + p.unrealized_pnl, 0);
  return { ...portfolio, positions, total_value: portfolio.cash + invested, unrealized_pnl };
}
