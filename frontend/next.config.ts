import type { NextConfig } from "next";

const vercel = process.env.VERCEL === "1";

const config: NextConfig = {
  output: vercel ? undefined : "standalone",
  poweredByHeader: false,
  async rewrites() {
    if (vercel) return [];
    const api = process.env.STUDIO_API_URL || "http://127.0.0.1:8027";
    return [{ source: "/api/:path*", destination: api + "/:path*" }];
  },
};
export default config;
