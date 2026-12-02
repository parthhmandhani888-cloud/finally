import type { ReactNode } from "react";

/** Bordered terminal panel with a small title row. */
export function Panel({ title, aside, children, className = "" }: { title: string; aside?: ReactNode; children: ReactNode; className?: string }) {
  return (
    <section className={`flex min-h-0 flex-col border border-line bg-panel ${className}`}>
      <div className="flex items-center justify-between border-b border-line px-3 py-1.5">
        <h2 className="text-sm font-medium text-text">{title}</h2>
        {aside}
      </div>
      <div className="min-h-0 flex-1">{children}</div>
    </section>
  );
}
