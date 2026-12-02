import type { ChatMessage, ChatReply, Portfolio, Side, Snapshot, TradeResult, WatchlistItem } from "./types";

/** Fetch JSON from the same-origin API, throwing the backend's `detail` on failure. */
async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(path, {
    ...init,
    headers: init?.body ? { "Content-Type": "application/json" } : undefined,
  });
  if (!res.ok) {
    const body = await res.json().catch(() => null);
    throw new Error(typeof body?.detail === "string" ? body.detail : `Request failed (${res.status})`);
  }
  return res.status === 204 ? (undefined as T) : res.json();
}

const post = (body: unknown): RequestInit => ({ method: "POST", body: JSON.stringify(body) });

export const api = {
  portfolio: () => request<Portfolio>("/api/portfolio"),
  history: () => request<Snapshot[]>("/api/portfolio/history"),
  trade: (ticker: string, side: Side, quantity: number) =>
    request<TradeResult>("/api/portfolio/trade", post({ ticker, side, quantity })),
  watchlist: () => request<WatchlistItem[]>("/api/watchlist"),
  addTicker: (ticker: string) => request<{ ticker: string }>("/api/watchlist", post({ ticker })),
  removeTicker: (ticker: string) =>
    request<void>(`/api/watchlist/${encodeURIComponent(ticker)}`, { method: "DELETE" }),
  chatHistory: () => request<ChatMessage[]>("/api/chat"),
  chat: (message: string) => request<ChatReply>("/api/chat", post({ message })),
};
