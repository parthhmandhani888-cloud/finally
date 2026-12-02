"use client";

import { useEffect, useState } from "react";
import { appendHistory } from "@/lib/history";
import type { ConnectionStatus, PriceMap } from "@/lib/types";

const RETRY_MS = 3000;

/** Subscribe to the SSE price stream; returns latest prices, per-ticker history and connection status. */
export function usePrices() {
  const [prices, setPrices] = useState<PriceMap>({});
  const [history, setHistory] = useState<Record<string, number[]>>({});
  const [status, setStatus] = useState<ConnectionStatus>("reconnecting");

  useEffect(() => {
    let source: EventSource;
    let retry: ReturnType<typeof setTimeout>;

    const connect = () => {
      setStatus("reconnecting");
      source = new EventSource("/api/stream/prices");
      source.onopen = () => setStatus("connected");
      source.onmessage = (event) => {
        const data: PriceMap = JSON.parse(event.data);
        setPrices(data);
        setHistory((h) => appendHistory(h, data));
      };
      source.onerror = () => {
        if (source.readyState === EventSource.CLOSED) {
          setStatus("disconnected");
          retry = setTimeout(connect, RETRY_MS);
        } else {
          setStatus("reconnecting");
        }
      };
    };

    connect();
    return () => {
      clearTimeout(retry);
      source.close();
    };
  }, []);

  return { prices, history, status };
}
