import { vi } from "vitest";

type Handler = (init?: RequestInit) => { status?: number; body?: unknown };

/** Stub global fetch with per "METHOD path" handlers; returns the spy. */
export function mockFetch(routes: Record<string, Handler>) {
  const spy = vi.fn(async (url: string, init?: RequestInit) => {
    const key = `${init?.method ?? "GET"} ${url}`;
    const handler = routes[key];
    if (!handler) throw new Error(`Unmocked ${key}`);
    const { status = 200, body } = handler(init);
    return new Response(status === 204 ? null : JSON.stringify(body), { status });
  });
  vi.stubGlobal("fetch", spy);
  return spy;
}
