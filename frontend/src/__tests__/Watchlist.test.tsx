import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { Watchlist } from "@/components/Watchlist";
import type { PriceUpdate } from "@/lib/types";

const items = [
  { ticker: "AAPL", price: 190, session_open: 180, session_change_percent: 5.56 },
  { ticker: "MSFT", price: null, session_open: null, session_change_percent: null },
];
const aaplTick: PriceUpdate = {
  ticker: "AAPL", price: 191.5, previous_price: 191, timestamp: 1, change: 0.5, change_percent: 0.26,
  direction: "up", session_open: 180, session_change_percent: 6.39,
};

function setup() {
  const props = {
    items,
    prices: { AAPL: aaplTick },
    history: { AAPL: [190, 191, 191.5] },
    selected: "AAPL",
    onSelect: vi.fn(),
    onAdd: vi.fn().mockResolvedValue(undefined),
    onRemove: vi.fn().mockResolvedValue(undefined),
  };
  render(<Watchlist {...props} />);
  return props;
}

describe("Watchlist", () => {
  it("renders rows with live price and session change", () => {
    setup();
    const row = screen.getByTestId("watchlist-row-AAPL");
    expect(within(row).getByTestId("watchlist-price-AAPL")).toHaveTextContent("191.50");
    expect(row).toHaveTextContent("+6.39%");
    expect(screen.getByTestId("watchlist-price-MSFT")).toHaveTextContent("—");
  });

  it("selects a ticker on click", async () => {
    const props = setup();
    await userEvent.click(screen.getByTestId("watchlist-row-MSFT"));
    expect(props.onSelect).toHaveBeenCalledWith("MSFT");
  });

  it("adds an uppercased ticker and clears the input", async () => {
    const props = setup();
    const input = screen.getByTestId("watchlist-add-input");
    await userEvent.type(input, " pypl ");
    await userEvent.click(screen.getByTestId("watchlist-add-button"));
    expect(props.onAdd).toHaveBeenCalledWith("PYPL");
    expect(input).toHaveValue("");
  });

  it("shows the error when adding fails", async () => {
    const props = setup();
    props.onAdd.mockRejectedValueOnce(new Error("Invalid ticker"));
    await userEvent.type(screen.getByTestId("watchlist-add-input"), "123{Enter}");
    expect(await screen.findByText("Invalid ticker")).toBeInTheDocument();
  });

  it("removes without selecting the row", async () => {
    const props = setup();
    await userEvent.click(screen.getByTestId("watchlist-remove-AAPL"));
    expect(props.onRemove).toHaveBeenCalledWith("AAPL");
    expect(props.onSelect).not.toHaveBeenCalled();
  });
});
