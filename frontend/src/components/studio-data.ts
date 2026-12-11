export type Preferences = {
  daily_target: number;
  max_backlog: number;
  research_time: string;
  monthly_target: number;
  weights: Record<string, number>;
  providers?: Record<string, { url: string; model: string }>;
};
export type Account = {
  id: string;
  name: string;
  username: string;
  market: string;
  kind: string;
  profile_url: string;
  showcase_url: string;
  autopilot: "running" | "paused" | "stopped";
  preferences: Preferences;
};
export type Evidence = {
  id: string;
  creator: string;
  observed_at: string;
  observation: string;
  url: string | null;
  views: number | null;
  traffic: "organic" | "paid" | "unknown";
  format: string;
};
export type Opportunity = {
  id: string;
  external_id: string;
  snapshot_id: string;
  score: number;
  confidence: number;
  data: {
    title: string;
    topic: string;
    problem: string;
    category: string;
    seller: string;
    verified_fact: string;
    source: "fixture" | "operator-import";
    source_label: string;
    product_url: string | null;
    price: number | null;
    currency: string;
    commission_rate: number | null;
    in_stock: boolean | null;
    eligible: boolean | null;
    evidence: Evidence[];
    audit: { components: Record<string, number | null>; weights: Record<string, number> };
  };
};
export type BlueprintData = {
  title: string;
  duration: number;
  angle: string;
  caption: string;
  format: string;
  source: "fixture" | "operator-import";
  product_id: string;
  snapshot_id: string;
  reference_ids: string[];
  frames: { start: number; end: number; text: string; motion: string }[];
  disclosures: string[];
};
export type Blueprint = {
  id: string;
  opportunity_id: string;
  status: "review" | "approved" | "rejected";
  data: BlueprintData;
};
export type Job = {
  id: string;
  blueprint_id: string;
  title: string;
  status: string;
  progress: number;
  attempts: number;
  has_video: boolean;
  blueprint: BlueprintData;
  created: string;
  scheduled_at: string | null;
  published_at: string | null;
  publish_url: string | null;
  result: { error?: string; duration?: number; production_seconds?: number; checks?: Record<string, boolean> };
};
export type Activity = { id: number; stage: string; message: string; level: string; created: string };
export type Order = { id: string; order_id: string; video_id: string; product_id: string; currency: string; status: string; report_date: string; commission_minor: number };
export type Capability = { name: string; state: string; checked: string; details: { scopes?: string[]; api_code?: number; expires?: number; period?: string; date?: string } };
export type Workspace = {
  account: Account;
  source: "fixture" | "operator-import" | null;
  report_at: string | null;
  opportunities: Opportunity[];
  blueprints: Blueprint[];
  jobs: Job[];
  orders: Order[];
  activity: Activity[];
  capabilities: Capability[];
  credentials: string[];
  developer_app: { credentials: string[]; check: Capability | null };
  assets: string[];
  snapshots: { id: string; path: string; period: string; created: string }[];
  performance: {
    days: number; imported_rows: number; verified_organic_views: number | null; verified_videos: number; excluded_videos: number;
    known_views: number | null; product_clicks: number | null; commission_per_thousand: Record<string, number>;
    insights: { video_id: string; title: string; product_id: string; creative_angle: string; opportunity_score: number; views: number | null; verified_organic_views: number | null; product_clicks: number | null; settled_minor: Record<string, number> }[];
  };
  metrics: { generated_today: number; queued: number; ready: number; published: number; failed: number };
};

export class ApiError extends Error {
  constructor(message: string, readonly status: number) { super(message); }
}

export async function api<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch("/api" + path, { cache: "no-store", ...options });
  if (!response.ok) {
    const data = await response.json().catch(() => null);
    throw new ApiError(data?.detail || "The studio API is unavailable. Try again.", response.status);
  }
  return response.json();
}
export function json(method: string, body: unknown): RequestInit {
  return { method, headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) };
}
export const post = { method: "POST" };
export function money(value: number | null, currency = "USD", digits = 0) {
  if (value == null) return "—";
  return new Intl.NumberFormat("en-PH", { style: "currency", currency, maximumFractionDigits: digits }).format(value);
}
export function dateLabel(value: string, includeTime = false) {
  return new Intl.DateTimeFormat("en-PH", {
    timeZone: "Asia/Manila", month: "short", day: "numeric",
    ...(includeTime ? { hour: "numeric", minute: "2-digit" } : {}),
  }).format(new Date(value));
}
export function marketName(value: string) {
  return new Intl.DisplayNames(["en"], { type: "region" }).of(value) || value;
}
