"use client";

import { useEffect, useRef } from "react";
import { price } from "@/lib/format";
import type { PriceUpdate } from "@/lib/types";

const FLASH_MS = 120;

/** Price that flashes green/red on each non-flat tick, then fades via CSS transition. */
export function PriceCell({ update, testId }: { update?: PriceUpdate; testId?: string }) {
  const ref = useRef<HTMLSpanElement>(null);

  useEffect(() => {
    const el = ref.current;
    if (!el || !update || update.direction === "flat") return;
    const cls = update.direction === "up" ? "flash-up" : "flash-down";
    el.classList.add(cls);
    const timer = setTimeout(() => el.classList.remove(cls), FLASH_MS);
    return () => {
      clearTimeout(timer);
      el.classList.remove(cls);
    };
  }, [update]);

  return (
    <span ref={ref} data-testid={testId} className="flash-cell num rounded-sm px-1 text-right">
      {price(update?.price)}
    </span>
  );
}
