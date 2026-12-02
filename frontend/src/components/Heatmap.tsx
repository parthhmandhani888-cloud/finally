"use client";

import { Treemap, type TreemapNode } from "recharts";
import { pnlColor } from "@/lib/heat";
import { signedPct } from "@/lib/format";
import type { Position } from "@/lib/types";
import { Panel } from "./Panel";

/** Treemap of positions: area = market value, color = unrealized P&L %. */
export function Heatmap({ positions, onSelect }: { positions: Position[]; onSelect: (t: string) => void }) {
  const data = positions
    .filter((p) => p.market_value > 0)
    .map((p) => ({ name: p.ticker, size: p.market_value, pnl: p.pnl_percent }));
  return (
    <Panel title="Allocation" aside={<span className="text-xs text-muted">Size by value, color by return</span>} className="h-full">
      <div data-testid="heatmap" className="h-full p-1">
        {data.length === 0 ? (
          <p className="p-2 text-sm text-muted">Your holdings will map here.</p>
        ) : (
          <Treemap
            width="100%"
            height="100%"
            data={data}
            dataKey="size"
            isAnimationActive={false}
            onClick={(node) => onSelect(String(node.name))}
            content={(node) => <Tile {...node} />}
          />
        )}
      </div>
    </Panel>
  );
}

function Tile({ x, y, width, height, name, pnl, depth }: TreemapNode) {
  if (depth !== 1) return <g />;
  const pct = Number(pnl);
  const roomy = width > 48 && height > 30;
  return (
    <g data-testid={`heatmap-tile-${name}`} data-pnl={pct.toFixed(2)} className="cursor-pointer">
      <rect x={x} y={y} width={width} height={height} fill={pnlColor(pct)} stroke="var(--color-ink)" strokeWidth={2} />
      {roomy && (
        <>
          <text x={x + 6} y={y + 16} fill="#fff" fontSize={12} fontWeight={600}>{name}</text>
          <text x={x + 6} y={y + 30} fill="#fff" fillOpacity={0.8} fontSize={11} fontFamily="var(--font-mono)">{signedPct(pct)}</text>
        </>
      )}
    </g>
  );
}
