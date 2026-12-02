"use client";

import { useState } from "react";
import type { Side } from "@/lib/types";

interface Props {
  ticker: string | null;
  onTrade: (ticker: string, side: Side, quantity: number) => Promise<string>;
}

/** Market order entry: ticker, quantity, buy and sell. Shows the last result or error. */
export function TradeBar({ ticker, onTrade }: Props) {
  const [symbol, setSymbol] = useState("");
  const [quantity, setQuantity] = useState("");
  const [result, setResult] = useState<{ ok: boolean; text: string } | null>(null);
  const [busy, setBusy] = useState(false);
  const target = (symbol || ticker || "").trim().toUpperCase();

  const submit = async (side: Side) => {
    setBusy(true);
    try {
      setResult({ ok: true, text: await onTrade(target, side, Number(quantity)) });
      setQuantity("");
    } catch (err) {
      setResult({ ok: false, text: (err as Error).message });
    } finally {
      setBusy(false);
    }
  };

  const disabled = busy || !target || !(Number(quantity) > 0);
  return (
    <form onSubmit={(e) => e.preventDefault()} className="flex flex-wrap items-center gap-2 border border-line bg-panel px-3 py-2">
      <input
        data-testid="trade-ticker"
        value={symbol}
        onChange={(e) => setSymbol(e.target.value)}
        placeholder={ticker ?? "Symbol"}
        aria-label="Trade symbol"
        className="w-24 border border-line bg-ink px-2 py-1 text-sm uppercase placeholder:text-muted"
      />
      <input
        data-testid="trade-quantity"
        value={quantity}
        onChange={(e) => setQuantity(e.target.value)}
        type="number"
        min="0"
        step="any"
        placeholder="Shares"
        aria-label="Quantity"
        className="num w-24 border border-line bg-ink px-2 py-1 text-sm placeholder:font-sans placeholder:text-muted"
      />
      <button data-testid="trade-buy" type="button" disabled={disabled} onClick={() => submit("buy")}
        className="bg-up/90 px-4 py-1 text-sm font-medium text-ink hover:bg-up disabled:opacity-40">
        Buy
      </button>
      <button data-testid="trade-sell" type="button" disabled={disabled} onClick={() => submit("sell")}
        className="bg-down/90 px-4 py-1 text-sm font-medium text-ink hover:bg-down disabled:opacity-40">
        Sell
      </button>
      {result && (
        <span data-testid="trade-result" className={`text-xs ${result.ok ? "text-muted" : "text-down"}`}>
          {result.text}
        </span>
      )}
    </form>
  );
}
