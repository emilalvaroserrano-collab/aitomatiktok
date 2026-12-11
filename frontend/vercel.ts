import { deploymentEnv, routes, type VercelConfig } from "@vercel/config/v1";

function apiDestination() {
  let url: URL;
  try {
    url = new URL(process.env.STUDIO_API_URL ?? "");
  } catch {
    throw new Error("Set STUDIO_API_URL to the HTTPS studio API base, such as https://api.example.com/api.");
  }
  const host = url.hostname.replace(/\.$/, "");
  const loopback = host === "localhost" || host.endsWith(".localhost") || /^127(?:\.\d{1,3}){3}$/.test(host) || host === "[::1]";
  if (url.protocol !== "https:" || loopback || url.username || url.password || url.search || url.hash) {
    throw new Error("STUDIO_API_URL needs a reachable HTTPS host and may include a base path.");
  }
  return url.origin + url.pathname.replace(/\/+$/, "") + "/$1";
}

export const config: VercelConfig = {
  framework: "nextjs",
  buildCommand: "VERCEL=1 npm run build",
  routes: [routes.rewrite("/api/(.*)", apiDestination(), {
    requestHeaders: { "x-studio-origin": deploymentEnv("STUDIO_ORIGIN_SECRET") },
    respectOriginCacheControl: false,
  })],
};
