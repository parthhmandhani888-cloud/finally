import type { ConnectionStatus } from "@/lib/types";

const COLORS: Record<ConnectionStatus, string> = {
  connected: "bg-up",
  reconnecting: "bg-accent animate-pulse",
  disconnected: "bg-down",
};

const LABELS: Record<ConnectionStatus, string> = {
  connected: "Live",
  reconnecting: "Reconnecting",
  disconnected: "Offline",
};

/** Small colored dot showing the price stream's connection state. */
export function StatusDot({ status }: { status: ConnectionStatus }) {
  return (
    <span className="flex items-center gap-1.5 text-xs text-muted" title={`Price stream: ${LABELS[status]}`}>
      <span data-testid="connection-status" data-status={status} className={`size-2 rounded-full ${COLORS[status]}`} />
      {LABELS[status]}
    </span>
  );
}
