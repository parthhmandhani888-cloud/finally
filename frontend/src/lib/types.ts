/** Shapes shared with the backend; see planning/CONTRACTS.md §5–6. */

export type Direction = "up" | "down" | "flat";

export interface PriceUpdate {
  ticker: string;
  price: number;
  previous_price: number;
  timestamp: number;
  change: number;
  change_percent: number;
  direction: Direction;
  session_open: number | null;
  session_change_percent: number | null;
}

export type PriceMap = Record<string, PriceUpdate>;

export interface Position {
  ticker: string;
  quantity: number;
  avg_cost: number;
  current_price: number | null;
  market_value: number;
  unrealized_pnl: number;
  pnl_percent: number;
}

export interface Portfolio {
  cash: number;
  total_value: number;
  unrealized_pnl: number;
  positions: Position[];
}

export interface Snapshot {
  recorded_at: string;
  total_value: number;
}

export interface WatchlistItem {
  ticker: string;
  price: number | null;
  session_open: number | null;
  session_change_percent: number | null;
}

export type Side = "buy" | "sell";

export interface TradeResult {
  ticker: string;
  side: Side;
  quantity: number;
  price: number;
  executed_at: string;
  cash: number;
}

export type Action =
  | { type: "trade"; ticker: string; side: Side; quantity: number; status: "ok" | "error"; price?: number; error?: string }
  | { type: "watchlist"; ticker: string; action: "add" | "remove"; status: "ok" | "error"; error?: string };

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  actions: Action[] | null;
  created_at: string;
}

export interface ChatReply {
  message: string;
  actions: Action[];
}

export type ConnectionStatus = "connected" | "reconnecting" | "disconnected";
