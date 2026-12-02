"use client";

import { useState, type FormEvent } from "react";
import { signedPct, tone } from "@/lib/format";
import type { PriceMap, WatchlistItem } from "@/lib/types";
import { Panel } from "./Panel";
import { PriceCell } from "./PriceCell";
import { Sparkline } from "./Sparkline";

interface Props {
  items: WatchlistItem[];
  prices: PriceMap;
  history: Record<string, number[]>;
  selected: string | null;
  onSelect: (ticker: string) => void;
  onAdd: (ticker: string) => Promise<void>;
  onRemove: (ticker: string) => Promise<void>;
}

/** Watched tickers with live price, session change and sparkline; add/remove controls. */
export function Watchlist({ items, prices, history, selected, onSelect, onAdd, onRemove }: Props) {
  return (
    <Panel title="Watchlist" aside={<span className="text-xs text-muted">{items.length} symbols</span>} className="h-full">
      <div className="flex h-full flex-col">
        <ul className="min-h-0 flex-1 overflow-y-auto">
          {items.map((item) => (
            <Row
              key={item.ticker}
              item={item}
              prices={prices}
              points={history[item.ticker] ?? []}
              active={item.ticker === selected}
              onSelect={onSelect}
              onRemove={onRemove}
            />
          ))}
        </ul>
        <AddTicker onAdd={onAdd} />
      </div>
    </Panel>
  );
}

interface RowProps {
  item: WatchlistItem;
  prices: PriceMap;
  points: number[];
  active: boolean;
  onSelect: (ticker: string) => void;
  onRemove: (ticker: string) => Promise<void>;
}

function Row({ item, prices, points, active, onSelect, onRemove }: RowProps) {
  const update = prices[item.ticker];
  const change = update?.session_change_percent ?? item.session_change_percent;
  return (
    <li
      data-testid={`watchlist-row-${item.ticker}`}
      onClick={() => onSelect(item.ticker)}
      className={`group grid cursor-pointer grid-cols-[3.5rem_1fr_4.5rem_4rem_1rem] items-center gap-2 border-b border-line/60 px-3 py-1.5 text-sm hover:bg-raised ${
        active ? "bg-raised shadow-[inset_2px_0_0_var(--color-accent)]" : ""
      }`}
    >
      <span className="font-medium">{item.ticker}</span>
      <Sparkline points={points} />
      <PriceCell update={update} testId={`watchlist-price-${item.ticker}`} />
      <span className={`num text-right text-xs ${tone(change)}`}>{signedPct(change)}</span>
      <button
        data-testid={`watchlist-remove-${item.ticker}`}
        aria-label={`Remove ${item.ticker}`}
        onClick={(e) => {
          e.stopPropagation();
          onRemove(item.ticker);
        }}
        className="text-muted opacity-0 hover:text-down focus:opacity-100 group-hover:opacity-100"
      >
        ×
      </button>
    </li>
  );
}

function AddTicker({ onAdd }: { onAdd: (ticker: string) => Promise<void> }) {
  const [value, setValue] = useState("");
  const [error, setError] = useState<string | null>(null);

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    const ticker = value.trim().toUpperCase();
    if (!ticker) return;
    try {
      await onAdd(ticker);
      setValue("");
      setError(null);
    } catch (err) {
      setError((err as Error).message);
    }
  };

  return (
    <form onSubmit={submit} className="border-t border-line p-2">
      <div className="flex gap-2">
        <input
          data-testid="watchlist-add-input"
          value={value}
          onChange={(e) => setValue(e.target.value)}
          placeholder="Add symbol"
          aria-label="Symbol to add"
          className="min-w-0 flex-1 border border-line bg-ink px-2 py-1 text-sm uppercase placeholder:normal-case placeholder:text-muted"
        />
        <button data-testid="watchlist-add-button" type="submit" className="border border-primary px-3 text-sm text-primary hover:bg-primary/10">
          Add
        </button>
      </div>
      {error && <p className="mt-1 text-xs text-down">{error}</p>}
    </form>
  );
}
