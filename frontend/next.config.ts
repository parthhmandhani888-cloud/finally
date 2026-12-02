import type { NextConfig } from "next";

const isProd = process.env.NODE_ENV === "production";

/** Static export for production; in dev, proxy /api to the FastAPI backend. */
const nextConfig: NextConfig = {
  ...(isProd
    ? { output: "export" as const }
    : {
        compress: false, // gzip in the dev proxy buffers the SSE stream
        async rewrites() {
          return [{ source: "/api/:path*", destination: `${process.env.BACKEND_URL ?? "http://localhost:8000"}/api/:path*` }];
        },
      }),
  turbopack: {
    rules: {
      "*.css": { loaders: ["@tailwindcss/turbopack"], as: "*.css" },
    },
  },
};

export default nextConfig;
