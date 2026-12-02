/** Map a P&L percent to a fill: neutral slate at 0, saturating to green/red at ±SATURATE % (sqrt scale so small moves still tint). */
const SATURATE = 3;
const NEUTRAL = [38, 48, 64];
const UP = [47, 191, 113];
const DOWN = [229, 72, 77];

export function pnlColor(pct: number): string {
  const t = Math.min(Math.sqrt(Math.abs(pct) / SATURATE), 1);
  const target = pct >= 0 ? UP : DOWN;
  const [r, g, b] = NEUTRAL.map((n, i) => Math.round(n + (target[i] - n) * t));
  return `rgb(${r}, ${g}, ${b})`;
}
