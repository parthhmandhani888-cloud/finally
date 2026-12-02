"use client";

import { Line, LineChart, Tooltip, XAxis, YAxis } from "recharts";
import { price, signedPct, tone } from "@/lib/format";
import type { PriceUpdate } from "@/lib/types";
import { Panel } from "./Panel";

interface Props {
  ticker: string | null;
  points: number[];
  update?: PriceUpdate;
}

/** Larger price chart for the selected ticker, built from SSE history since page load. */
export function MainChart({ ticker, points, update }: Props) {
  const data = points.map((p, i) => ({ i, price: p }));
  const up = points.length < 2 || points.at(-1)! >= points[0];
  const color = up ? "var(--color-up)" : "var(--color-down)";
  return (
    <Panel
      title={ticker ?? "No symbol selected"}
      aside={
        update && (
          <span className="num text-sm">
            {price(update.price)}{" "}
            <span className={tone(update.session_change_percent)}>{signedPct(update.session_change_percent)}</span>
          </span>
        )
      }
      className="h-full"
    >
      <div data-testid="main-chart" className="h-full p-2">
        {data.length < 2 ? (
          <p className="p-4 text-sm text-muted">Collecting prices…</p>
        ) : (
          <LineChart responsive data={data} style={{ width: "100%", height: "100%" }} margin={{ top: 8, right: 8, bottom: 8, left: 8 }}>
            <XAxis dataKey="i" hide />
            <YAxis
              domain={["auto", "auto"]}
              orientation="right"
              width={56}
              tick={{ fill: "var(--color-muted)", fontSize: 11, fontFamily: "var(--font-mono)" }}
              tickFormatter={(v: number) => v.toFixed(2)}
              axisLine={false}
              tickLine={false}
            />
            <Tooltip
              contentStyle={{ background: "var(--color-raised)", border: "1px solid var(--color-line)", fontSize: 12 }}
              labelFormatter={() => ticker}
              formatter={(v) => [price(Number(v)), "Price"]}
            />
            <Line type="linear" dataKey="price" stroke={color} strokeWidth={1.5} dot={false} isAnimationActive={false} />
          </LineChart>
        )}
      </div>
    </Panel>
  );
}
