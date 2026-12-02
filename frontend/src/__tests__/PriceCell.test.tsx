import { render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { PriceCell } from "@/components/PriceCell";
import type { Direction, PriceUpdate } from "@/lib/types";

const update = (price: number, direction: Direction): PriceUpdate => ({
  ticker: "AAPL", price, previous_price: price, timestamp: Math.random(), change: 0, change_percent: 0,
  direction, session_open: 100, session_change_percent: 0,
});

describe("PriceCell flash", () => {
  afterEach(() => vi.useRealTimers());

  it("flashes green on an uptick, then clears", () => {
    vi.useFakeTimers();
    render(<PriceCell update={update(101, "up")} testId="p" />);
    const cell = screen.getByTestId("p");
    expect(cell).toHaveTextContent("101.00");
    expect(cell).toHaveClass("flash-up");
    vi.advanceTimersByTime(500);
    expect(cell).not.toHaveClass("flash-up");
  });

  it("flashes red on a downtick", () => {
    render(<PriceCell update={update(99, "down")} testId="p" />);
    expect(screen.getByTestId("p")).toHaveClass("flash-down");
  });

  it("does not flash on a flat tick", () => {
    render(<PriceCell update={update(100, "flat")} testId="p" />);
    const cell = screen.getByTestId("p");
    expect(cell).not.toHaveClass("flash-up");
    expect(cell).not.toHaveClass("flash-down");
  });
});
