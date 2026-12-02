import { money, price, qty, signedMoney, signedPct, tone } from "@/lib/format";
import type { Position } from "@/lib/types";
import { Panel } from "./Panel";

const HEAD = ["Symbol", "Shares", "Avg cost", "Price", "Value", "Unrealized", "Return"];

/** Holdings with live-valued P&L. */
export function PositionsTable({ positions, onSelect }: { positions: Position[]; onSelect: (t: string) => void }) {
  return (
    <Panel title="Positions" className="h-full">
      <div className="h-full overflow-auto">
        {positions.length === 0 ? (
          <p className="p-3 text-sm text-muted">No positions yet. Buy shares with the order bar or ask the assistant.</p>
        ) : (
          <table className="w-full text-sm">
            <thead className="sticky top-0 bg-panel text-xs text-muted">
              <tr>
                {HEAD.map((h, i) => (
                  <th key={h} className={`px-3 py-1 font-normal ${i ? "text-right" : "text-left"}`}>{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {positions.map((p) => (
                <tr key={p.ticker} data-testid={`position-row-${p.ticker}`} onClick={() => onSelect(p.ticker)}
                  className="cursor-pointer border-t border-line/60 hover:bg-raised">
                  <td className="px-3 py-1 font-medium">{p.ticker}</td>
                  <td className="num px-3 py-1 text-right">{qty(p.quantity)}</td>
                  <td className="num px-3 py-1 text-right">{price(p.avg_cost)}</td>
                  <td className="num px-3 py-1 text-right">{price(p.current_price)}</td>
                  <td className="num px-3 py-1 text-right">{money(p.market_value)}</td>
                  <td className={`num px-3 py-1 text-right ${tone(p.unrealized_pnl)}`}>{signedMoney(p.unrealized_pnl)}</td>
                  <td className={`num px-3 py-1 text-right ${tone(p.pnl_percent)}`}>{signedPct(p.pnl_percent)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </Panel>
  );
}
