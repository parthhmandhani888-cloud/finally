"use client";

import { useCallback, useEffect, useState } from "react";
import { api } from "@/lib/api";
import type { Portfolio, Snapshot, WatchlistItem } from "@/lib/types";

interface Data {
  portfolio: Portfolio | null;
  snapshots: Snapshot[];
  watchlist: WatchlistItem[];
}

const load = async (): Promise<Data> => {
  const [portfolio, snapshots, watchlist] = await Promise.all([api.portfolio(), api.history(), api.watchlist()]);
  return { portfolio, snapshots, watchlist };
};

/** Loads portfolio, history and watchlist; `refresh` re-fetches all three after trades or chat. */
export function useTerminalData() {
  const [data, setData] = useState<Data>({ portfolio: null, snapshots: [], watchlist: [] });

  const refresh = useCallback(() => load().then(setData), []);

  useEffect(() => {
    load().then(setData).catch(console.error);
    const id = setInterval(() => {
      api.history().then((snapshots) => setData((d) => ({ ...d, snapshots }))).catch(console.error);
    }, 30_000);
    return () => clearInterval(id);
  }, []);

  return { ...data, refresh };
}
