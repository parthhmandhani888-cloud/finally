/** Tiny SVG line of recent prices; colored by direction since the first point. */
export function Sparkline({ points, width = 72, height = 22 }: { points: number[]; width?: number; height?: number }) {
  if (points.length < 2) return <svg width={width} height={height} aria-hidden />;
  const min = Math.min(...points);
  const span = Math.max(...points) - min || 1;
  const step = width / (points.length - 1);
  const coords = points.map((p, i) => `${(i * step).toFixed(1)},${(height - 1 - ((p - min) / span) * (height - 2)).toFixed(1)}`);
  const color = points.at(-1)! >= points[0] ? "var(--color-up)" : "var(--color-down)";
  return (
    <svg width={width} height={height} aria-hidden>
      <polyline points={coords.join(" ")} fill="none" stroke={color} strokeWidth={1.25} />
    </svg>
  );
}
