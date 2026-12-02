import type { PriceMap } from "./types";

export const MAX_POINTS = 240;

/** Append each ticker's latest price to its history, keeping the last MAX_POINTS. */
export function appendHistory(history: Record<string, number[]>, prices: PriceMap) {
  const next = { ...history };
  for (const [ticker, update] of Object.entries(prices)) {
    next[ticker] = [...(next[ticker] ?? []), update.price].slice(-MAX_POINTS);
  }
  return next;
}
