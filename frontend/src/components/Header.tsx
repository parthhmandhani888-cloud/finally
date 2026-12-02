import { money, signedMoney, tone } from "@/lib/format";
import type { ConnectionStatus, Portfolio } from "@/lib/types";
import { StatusDot } from "./StatusDot";

interface Props {
  portfolio: Portfolio | null;
  status: ConnectionStatus;
}

/** Top bar: brand, live total value, cash, unrealized P&L and stream status. */
export function Header({ portfolio, status }: Props) {
  return (
    <header className="flex items-center gap-8 border-b border-line bg-panel px-4 py-2">
      <h1 className="text-lg font-semibold tracking-tight">
        Fin<span className="text-accent">Ally</span>
      </h1>
      <div className="flex items-baseline gap-2">
        <span className="text-xs text-muted">Portfolio</span>
        <span data-testid="total-value" className="num text-2xl font-medium text-accent">
          {money(portfolio?.total_value)}
        </span>
      </div>
      <Stat label="Cash" testId="cash-balance" value={money(portfolio?.cash)} />
      <Stat
        label="Unrealized"
        value={portfolio ? signedMoney(portfolio.unrealized_pnl) : "—"}
        className={tone(portfolio?.unrealized_pnl)}
      />
      <div className="ml-auto">
        <StatusDot status={status} />
      </div>
    </header>
  );
}

function Stat({ label, value, testId, className = "" }: { label: string; value: string; testId?: string; className?: string }) {
  return (
    <div className="flex items-baseline gap-2">
      <span className="text-xs text-muted">{label}</span>
      <span data-testid={testId} className={`num text-sm ${className}`}>
        {value}
      </span>
    </div>
  );
}
