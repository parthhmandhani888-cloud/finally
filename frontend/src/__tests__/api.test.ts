import { afterEach, describe, expect, it, vi } from "vitest";
import { api } from "@/lib/api";
import { mockFetch } from "./fetchMock";

afterEach(() => vi.unstubAllGlobals());

describe("api", () => {
  it("posts JSON for watchlist add and handles 204 on remove", async () => {
    const spy = mockFetch({
      "POST /api/watchlist": (init) => ({ status: 201, body: JSON.parse(String(init?.body)) }),
      "DELETE /api/watchlist/PYPL": () => ({ status: 204 }),
    });
    expect(await api.addTicker("PYPL")).toEqual({ ticker: "PYPL" });
    expect(await api.removeTicker("PYPL")).toBeUndefined();
    expect(spy).toHaveBeenCalledTimes(2);
  });

  it("throws the backend detail on errors", async () => {
    mockFetch({ "POST /api/portfolio/trade": () => ({ status: 400, body: { detail: "Insufficient cash" } }) });
    await expect(api.trade("AAPL", "buy", 1e9)).rejects.toThrow("Insufficient cash");
  });
});
