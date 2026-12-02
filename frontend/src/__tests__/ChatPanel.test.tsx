import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ChatPanel } from "@/components/ChatPanel";
import { mockFetch } from "./fetchMock";

afterEach(() => vi.unstubAllGlobals());

const history = [
  { id: "1", role: "user", content: "hello", actions: null, created_at: "2026-12-02T00:00:00Z" },
  { id: "2", role: "assistant", content: "hi there", actions: null, created_at: "2026-12-02T00:00:01Z" },
];

describe("ChatPanel", () => {
  it("loads history on mount", async () => {
    mockFetch({ "GET /api/chat": () => ({ body: history }) });
    render(<ChatPanel onActions={() => {}} onCollapse={() => {}} />);
    expect(await screen.findByText("hi there")).toBeInTheDocument();
    expect(screen.getAllByTestId("chat-message")).toHaveLength(2);
  });

  it("shows loading, then the reply with inline actions", async () => {
    let resolve!: () => void;
    const gate = new Promise<void>((r) => (resolve = r));
    const onActions = vi.fn();
    mockFetch({
      "GET /api/chat": () => ({ body: [] }),
      "POST /api/chat": () => ({
        body: {
          message: "Done.",
          actions: [
            { type: "trade", ticker: "AAPL", side: "buy", quantity: 2, status: "ok", price: 190 },
            { type: "trade", ticker: "TSLA", side: "sell", quantity: 9, status: "error", error: "Insufficient shares" },
          ],
        },
      }),
    });
    // Delay the POST so the loading state is observable.
    const realFetch = globalThis.fetch;
    vi.stubGlobal("fetch", async (url: string, init?: RequestInit) => {
      if (init?.method === "POST") await gate;
      return realFetch(url, init);
    });

    render(<ChatPanel onActions={onActions} onCollapse={() => {}} />);
    await userEvent.type(screen.getByTestId("chat-input"), "buy 2 AAPL");
    await userEvent.click(screen.getByTestId("chat-send"));

    expect(screen.getByText("buy 2 AAPL")).toBeInTheDocument();
    expect(screen.getByTestId("chat-loading")).toBeInTheDocument();
    resolve();

    expect(await screen.findByText("Done.")).toBeInTheDocument();
    expect(screen.queryByTestId("chat-loading")).not.toBeInTheDocument();
    const actions = screen.getAllByTestId("chat-action");
    expect(actions[0]).toHaveTextContent("Buy 2 AAPL at $190.00");
    expect(actions[0]).toHaveAttribute("data-status", "ok");
    expect(actions[1]).toHaveTextContent("Insufficient shares");
    expect(actions[1]).toHaveAttribute("data-status", "error");
    expect(onActions).toHaveBeenCalledOnce();
  });

  it("sends without crypto.randomUUID (plain-HTTP, non-localhost origin)", async () => {
    vi.stubGlobal("crypto", {});
    mockFetch({
      "GET /api/chat": () => ({ body: [] }),
      "POST /api/chat": () => ({ body: { message: "Mock response: I received your message.", actions: [] } }),
    });
    render(<ChatPanel onActions={() => {}} onCollapse={() => {}} />);
    await userEvent.type(screen.getByTestId("chat-input"), "hello{Enter}");
    expect(await screen.findByText("Mock response: I received your message.")).toBeInTheDocument();
  });

  it("shows the backend error on failure", async () => {
    mockFetch({
      "GET /api/chat": () => ({ body: [] }),
      "POST /api/chat": () => ({ status: 502, body: { detail: "LLM unavailable" } }),
    });
    render(<ChatPanel onActions={() => {}} onCollapse={() => {}} />);
    await userEvent.type(screen.getByTestId("chat-input"), "hi{Enter}");
    expect(await screen.findByText("LLM unavailable")).toBeInTheDocument();
  });
});
