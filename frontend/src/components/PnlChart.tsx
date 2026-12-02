"use client";

import { Area, AreaChart, Tooltip, XAxis, YAxis } from "recharts";
import { money } from "@/lib/format";
import type { Snapshot } from "@/lib/types";
import { Panel } from "./Panel";

const time = (iso: string) => new Date(iso).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });

/** Total portfolio value over time from backend snapshots. */
export function PnlChart({ snapshots }: { snapshots: Snapshot[] }) {
  return (
    <Panel title="Portfolio value" className="h-full">
      <div data-testid="pnl-chart" data-points={snapshots.length} className="h-full p-2">
        {snapshots.length < 2 ? (
          <p className="p-2 text-sm text-muted">Value is recorded every 30 seconds and after each trade.</p>
        ) : (
          <AreaChart responsive data={snapshots} style={{ width: "100%", height: "100%" }} margin={{ top: 4, right: 4, bottom: 0, left: 0 }}>
            <defs>
              <linearGradient id="pnl-fill" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="var(--color-primary)" stopOpacity={0.35} />
                <stop offset="100%" stopColor="var(--color-primary)" stopOpacity={0} />
              </linearGradient>
            </defs>
            <XAxis dataKey="recorded_at" tickFormatter={time} minTickGap={40}
              tick={{ fill: "var(--color-muted)", fontSize: 10 }} axisLine={false} tickLine={false} />
            <YAxis domain={["auto", "auto"]} orientation="right" width={64} tickFormatter={(v: number) => money(v)}
              tick={{ fill: "var(--color-muted)", fontSize: 10, fontFamily: "var(--font-mono)" }} axisLine={false} tickLine={false} />
            <Tooltip
              contentStyle={{ background: "var(--color-raised)", border: "1px solid var(--color-line)", fontSize: 12 }}
              labelFormatter={(l) => time(String(l))}
              formatter={(v) => [money(Number(v)), "Value"]}
            />
            <Area type="stepAfter" dataKey="total_value" stroke="var(--color-primary)" strokeWidth={1.5} fill="url(#pnl-fill)" isAnimationActive={false} />
          </AreaChart>
        )}
      </div>
    </Panel>
  );
}
