"use client";

import { useMemo, useState } from "react";
import { usePrices } from "@/hooks/usePrices";
import { useTerminalData } from "@/hooks/useTerminalData";
import { api } from "@/lib/api";
import { money, qty } from "@/lib/format";
import { livePortfolio } from "@/lib/portfolio";
import type { Side } from "@/lib/types";
import { Heatmap } from "./Heatmap";
import { PnlChart } from "./PnlChart";
import { ChatPanel } from "./ChatPanel";
import { Header } from "./Header";
import { MainChart } from "./MainChart";
import { PositionsTable } from "./PositionsTable";
import { TradeBar } from "./TradeBar";
import { Watchlist } from "./Watchlist";

/** Top-level client shell: wires live prices and API data into the panels. */
export function Terminal() {
  const { prices, history, status } = usePrices();
  const { portfolio, snapshots, watchlist, refresh } = useTerminalData();
  const [picked, setPicked] = useState<string | null>(null);
  const [chatOpen, setChatOpen] = useState(true);
  const selected = picked ?? watchlist[0]?.ticker ?? null;
  const live = useMemo(() => (portfolio ? livePortfolio(portfolio, prices) : null), [portfolio, prices]);

  const addTicker = async (ticker: string) => {
    await api.addTicker(ticker);
    await refresh();
  };
  const removeTicker = async (ticker: string) => {
    await api.removeTicker(ticker);
    await refresh();
  };
  const trade = async (ticker: string, side: Side, quantity: number) => {
    const r = await api.trade(ticker, side, quantity);
    await refresh();
    return `${r.side === "buy" ? "Bought" : "Sold"} ${qty(r.quantity)} ${r.ticker} at ${money(r.price)}`;
  };

  return (
    <div className="flex h-full flex-col">
      <Header portfolio={live} status={status} />
      <main className={`grid min-h-0 flex-1 ${chatOpen ? "grid-cols-[19rem_1fr_22rem]" : "grid-cols-[19rem_1fr_2rem]"} gap-px bg-line`}>
        <Watchlist
          items={watchlist}
          prices={prices}
          history={history}
          selected={selected}
          onSelect={setPicked}
          onAdd={addTicker}
          onRemove={removeTicker}
        />
        <div className="grid min-h-0 grid-rows-[minmax(0,1.2fr)_minmax(0,1fr)_auto_minmax(0,0.8fr)] gap-px bg-line">
          <MainChart ticker={selected} points={selected ? history[selected] ?? [] : []} update={selected ? prices[selected] : undefined} />
          <div className="grid min-h-0 grid-cols-2 gap-px bg-line">
            <Heatmap positions={live?.positions ?? []} onSelect={setPicked} />
            <PnlChart snapshots={snapshots} />
          </div>
          <TradeBar ticker={selected} onTrade={trade} />
          <PositionsTable positions={live?.positions ?? []} onSelect={setPicked} />
        </div>
        {chatOpen ? (
          <ChatPanel onActions={() => refresh().catch(console.error)} onCollapse={() => setChatOpen(false)} />
        ) : (
          <button data-testid="chat-toggle" onClick={() => setChatOpen(true)} aria-label="Show assistant"
            className="bg-panel text-xs text-muted [writing-mode:vertical-rl] hover:text-accent">
            Assistant
          </button>
        )}
      </main>
    </div>
  );
}
