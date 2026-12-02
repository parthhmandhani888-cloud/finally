import { money, qty } from "@/lib/format";
import type { Action } from "@/lib/types";

/** Human-readable summary of an executed (or failed) action. */
export function describeAction(a: Action): string {
  if (a.type === "trade") {
    const verb = a.side === "buy" ? "Buy" : "Sell";
    const at = a.status === "ok" && a.price != null ? ` at ${money(a.price)}` : "";
    return `${verb} ${qty(a.quantity)} ${a.ticker}${at}`;
  }
  return `${a.action === "add" ? "Add" : "Remove"} ${a.ticker} ${a.action === "add" ? "to" : "from"} watchlist`;
}

/** Inline confirmations under an assistant message. */
export function ChatActions({ actions }: { actions: Action[] }) {
  return (
    <ul className="mt-2 space-y-1">
      {actions.map((a, i) => (
        <li
          key={i}
          data-testid="chat-action"
          data-status={a.status}
          className={`border-l-2 px-2 py-0.5 text-xs ${a.status === "ok" ? "border-up text-text" : "border-down text-down"}`}
        >
          <span className="num">{describeAction(a)}</span>
          {a.status === "error" && <span className="text-down">: {a.error}</span>}
        </li>
      ))}
    </ul>
  );
}
