"use client";

import { useMemo, useState } from "react";
import { Activity as ActivityIcon, ArrowDownToLine, ArrowRight, ArrowUpRight, AudioLines, BarChart3, CalendarDays, Check, ChevronRight, CircleCheck, CircleDollarSign, Clapperboard, Clock3, FileStack, Fingerprint, Layers3, Pause, Play, Radar, ScanSearch, Send, ShieldCheck, Sparkles, Square, TrendingUp } from "lucide-react";
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Button } from "./button";
import { Activity, Job, Opportunity, Workspace, dateLabel, money } from "./studio-data";

export function Tag({ children, tone = "muted" }: { children: React.ReactNode; tone?: "muted" | "cyan" | "pink" | "amber" }) {
  return <span className={"tag tag-" + tone}>{children}</span>;
}

export function Status({ status }: { status: string }) {
  const labels: Record<string, string> = { review: "Needs review", ready: "Ready for review", rendering: "Rendering", configured: "Configured", published: "Published", available: "Available", queued: "Queued", scheduled: "Scheduled", stopped: "Standing by" };
  return <Tag tone={["ready", "published", "approved", "available", "running"].includes(status) ? "cyan" : ["failed", "rejected", "unauthorized", "error"].includes(status) ? "pink" : ["review", "paused", "scheduled"].includes(status) ? "amber" : "muted"}>{labels[status] || status.replaceAll("-", " ")}</Tag>;
}

export function ProductIcon({ item }: { item: Opportunity }) {
  if (item.external_id === "demo-desk-fan") return <span className="product-icon photo" aria-hidden="true" />;
  const Icon = item.data.category === "Travel" ? Layers3 : item.data.category === "Tech accessories" ? Fingerprint : FileStack;
  return <span className={"product-icon category-" + (item.data.category === "Travel" ? "violet" : item.data.category === "Tech accessories" ? "blue" : "rose")}><Icon size={19} /></span>;
}

export function OpportunityTable({ items, onPick }: { items: Opportunity[]; onPick: (row: Opportunity) => void }) {
  if (!items.length) return <Empty icon={Radar} title="No ranked opportunities" detail="Import market evidence or run research in the local sample workspace." />;
  return <div className="table-scroll"><table className="opportunities">
    <thead><tr><th>Product and topic</th><th>Commission</th><th>Evidence</th><th>Score</th><th><span className="sr-only">Details</span></th></tr></thead>
    <tbody>{items.map(item => <tr key={item.id}>
      <td><div className="product-cell"><ProductIcon item={item} /><div><strong>{item.data.title}</strong><small>{item.data.topic}</small></div></div></td>
      <td>{item.data.commission_rate == null ? "—" : item.data.commission_rate + "%"}</td>
      <td>{item.confidence}%</td>
      <td><span className="score">{item.score.toFixed(1)}</span></td>
      <td><Button className="icon-button" variant="ghost" aria-label={"View " + item.data.title} onClick={() => onPick(item)}><ChevronRight size={16} /></Button></td>
    </tr>)}</tbody>
  </table></div>;
}

const stages = [
  { name: "Research", icon: ScanSearch }, { name: "Rank", icon: BarChart3 }, { name: "Blueprint", icon: FileStack },
  { name: "Produce", icon: Clapperboard }, { name: "Review", icon: ShieldCheck }, { name: "Publish", icon: Send },
];

export function Pipeline({ data, action, busy }: { data: Workspace; action: (action: string) => void; busy: boolean }) {
  const running = data.account.autopilot === "running";
  let current = 0;
  if (data.opportunities.length) current = 1;
  if (data.blueprints.length) current = 2;
  if (data.jobs.some(item => ["queued", "rendering"].includes(item.status))) current = 3;
  else if (data.metrics.ready) current = 4;
  if (data.metrics.published && current < 3) current = 5;
  const state = running ? "Running" : data.account.autopilot === "paused" ? "Paused" : "Standing by";
  return <section className="panel pipeline" aria-labelledby="pipeline-title">
    <div className="pipeline-intro">
      <div className="pipeline-logo"><AudioLines size={27} strokeWidth={2.4} /></div>
      <div><div className="pipeline-title"><h2 id="pipeline-title">Autopilot</h2><Tag tone={running ? "cyan" : "muted"}><span className="status-dot" />{state}</Tag></div><p>{current === 4 ? "Review QA-passed videos before handoff." : current === 3 ? "Approved videos are moving through production." : "Research, rank, and produce approved affiliate videos."}</p></div>
      <div className="pipeline-controls">
        {data.account.autopilot !== "stopped" && <Button onClick={() => action("stop")} disabled={busy} className="icon-button" aria-label="Stop Autopilot"><Square size={15} /></Button>}
        {running ? <Button onClick={() => action("pause")} disabled={busy}><Pause size={16} /> Pause</Button> : <Button variant="primary" onClick={() => action(data.account.autopilot === "paused" ? "resume" : "start")} disabled={busy}><Play size={15} fill="currentColor" /> {data.account.autopilot === "paused" ? "Resume Autopilot" : "Start Autopilot"}</Button>}
      </div>
    </div>
    <div className="pipeline-track">{stages.map(({ name, icon: Icon }, index) => (
      <div key={name} className={"stage " + (index < current ? "stage-done" : index === current ? "stage-current" : "")} aria-current={index === current ? "step" : undefined}>
        <span className="stage-icon"><Icon size={17} />{index < current && <span className="stage-check"><Check size={8} strokeWidth={4} /></span>}</span><span>{name}</span>
      </div>
    ))}</div>
  </section>;
}

const DEMO = [26, 43, 33, 79, 56, 111, 137, 119, 154, 128, 183, 222, 197, 250, 228, 280, 264, 332, 302, 367, 345, 391, 366, 412, 389, 446, 426, 468, 451, 495];

function earningsSeries(data: Workspace, days: number, currency: string, sample: boolean) {
  const totals = new Map<string, { settled: number; pending: number }>();
  for (const order of data.orders) {
    if (order.currency !== currency || !["settled", "pending"].includes(order.status)) continue;
    const entry = totals.get(order.report_date) || { settled: 0, pending: 0 };
    const key = order.status === "settled" ? "settled" : "pending";
    entry[key] += order.commission_minor / 100;
    totals.set(order.report_date, entry);
  }
  return Array.from({ length: days }, (_, index) => {
    const date = new Date(Date.now() - (days - index - 1) * 86400000);
    const day = new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Manila", year: "numeric", month: "2-digit", day: "2-digit" }).format(date);
    const sampleValue = DEMO[index + (30 - days)];
    return {
      label: dateLabel(date.toISOString()),
      settled: sample ? sampleValue : totals.get(day)?.settled || 0,
      pending: sample ? Math.round(sampleValue * 0.64 + (index % 3) * 7) : totals.get(day)?.pending || 0,
    };
  });
}

export function Earnings({ data, detailed = false }: { data: Workspace; detailed?: boolean }) {
  const [period, setPeriod] = useState(7);
  const [currency, setCurrency] = useState("USD");
  const [mode, setMode] = useState<"sample" | "reports" | null>(null);
  const sample = data.source === "fixture" && (mode === "sample" || (mode === null && !data.orders.length));
  const points = useMemo(() => earningsSeries(data, period, currency, sample), [data, period, currency, sample]);
  const total = points.reduce((sum, point) => sum + point.settled, 0);
  const target = data.account.preferences.monthly_target;
  const targetProgress = currency === "USD" && target > 0 ? Math.min(100, Math.max(0, (earningsSeries(data, 30, "USD", false).reduce((sum, point) => sum + point.settled, 0) / target) * 100)) : null;
  return <section className="panel earnings">
    <div className="panel-head"><div><h2>Commission performance</h2><p>Settled and pending affiliate earnings</p></div><div className="segmented" aria-label="Commission period">
      {[7, 14, 30].map(days => <button key={days} type="button" onClick={() => setPeriod(days)} aria-pressed={period === days}>{days}D</button>)}
    </div></div>
    <div className="earnings-total"><strong>{money(total, sample ? "USD" : currency, 2)}</strong>{sample ? <Tag tone="amber">Illustrative data</Tag> : <Tag tone="cyan">Settled</Tag>}
      {detailed && !sample && <select aria-label="Currency" value={currency} onChange={event => setCurrency(event.target.value)}><option>USD</option><option>PHP</option></select>}
    </div>
    <div className="chart" role="img" aria-label={(sample ? "Illustrative " : "") + "settled and pending earnings over " + period + " days"}>
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={points} margin={{ top: 10, right: 9, bottom: 0, left: 0 }}>
          <defs><linearGradient id="earningsFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#25F4EE" stopOpacity={0.20} /><stop offset="100%" stopColor="#25F4EE" stopOpacity={0} /></linearGradient></defs>
          <CartesianGrid vertical={false} stroke="var(--line)" strokeDasharray="4 5" />
          <XAxis dataKey="label" tickLine={false} axisLine={false} tick={{ fill: "var(--muted)", fontSize: 11 }} minTickGap={26} tickMargin={9} />
          <YAxis tickLine={false} axisLine={false} tick={{ fill: "var(--muted)", fontSize: 11 }} width={49} tickFormatter={value => money(Number(value), sample ? "USD" : currency)} />
          <Tooltip labelStyle={{ color: "var(--text)" }} itemStyle={{ color: "var(--text)" }} contentStyle={{ background: "var(--surface)", border: "1px solid var(--line)", borderRadius: 10 }} formatter={v => money(Number(v), sample ? "USD" : currency, 2)} />
          <Area type="monotone" dataKey="pending" name="Pending" stroke="#775dde" strokeWidth={2} fill="transparent" strokeDasharray="5 4" isAnimationActive={false} />
          <Area type="monotone" dataKey="settled" name="Settled" stroke="var(--chart-cyan)" strokeWidth={2.6} fill="url(#earningsFill)" isAnimationActive={false} />
        </AreaChart>
      </ResponsiveContainer>
    </div>
    <div className="chart-footer"><span><i /> Settled</span><span><i /> Pending</span>{data.source === "fixture" && <button className="text-action" onClick={() => setMode(sample ? "reports" : "sample")}>{sample ? "Show imported reports" : "Show sample chart"}</button>}</div>
    {detailed && targetProgress !== null && <div className="target"><div><strong>30-day commission target</strong><span>{targetProgress.toFixed(1)}% of {money(target)}</span></div><progress max={100} value={targetProgress} /></div>}
  </section>;
}

export function Empty({ icon: Icon, title, detail }: { icon: typeof Radar; title: string; detail?: string }) {
  return <div className="empty"><span><Icon size={24} /></span><strong>{title}</strong>{detail && <p>{detail}</p>}</div>;
}

export function ActivityList({ items, compact = false }: { items: Activity[]; compact?: boolean }) {
  if (!items.length) return <Empty icon={ActivityIcon} title="No activity yet" />;
  return <ol className={"activity-list " + (compact ? "activity-compact" : "")}>{items.map(item => <li key={item.id}>
    <span className={"activity-icon " + item.level}>{item.level === "success" ? <CircleCheck size={16} /> : item.stage === "Research" ? <Radar size={16} /> : item.stage === "Automation" ? <AudioLines size={16} /> : <Sparkles size={15} />}</span>
    <div><strong>{item.stage}</strong><p>{item.message}</p></div><time dateTime={item.created}>{dateLabel(item.created, true)}</time>
  </li>)}</ol>;
}

export function MiniJob({ job, onClick }: { job: Job; onClick: () => void }) {
  return <button type="button" className="mini-job" onClick={onClick}>
    <span className={"mini-icon " + (job.blueprint.product_id === "demo-desk-fan" ? "photo" : "")}>{job.blueprint.product_id !== "demo-desk-fan" && <Clapperboard size={18} />}</span>
    <span><strong>{job.title.split(" · ")[0]}</strong><small>{job.blueprint.angle}</small></span><Status status={job.status} />
  </button>;
}

export type Page = "dashboard" | "intelligence" | "viral" | "products" | "competitors" | "blueprints" | "studio" | "queue" | "published" | "orders" | "commissions" | "analytics" | "automation" | "activity" | "settings";

export function Dashboard({ data, onPage, onPick, onJob, action, busy }: {
  data: Workspace; onPage: (page: Page) => void; onPick: (row: Opportunity) => void; onJob: (id: string) => void;
  action: (action: string) => void; busy: boolean;
}) {
  const metrics = data.metrics;
  const target = data.account.preferences.daily_target;
  const month = new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Manila", year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date()).slice(0, 7);
  const settled = data.orders.filter(row => row.currency === "USD" && row.status === "settled" && row.report_date.startsWith(month)).reduce((sum, row) => sum + row.commission_minor / 100, 0);
  const cards = [
    { label: "Videos produced", value: metrics.generated_today, hint: "of " + target + " daily target", icon: Clapperboard, tone: "cyan" },
    { label: "Ready to publish", value: metrics.ready, hint: metrics.queued + " in production", icon: Layers3, tone: "purple" },
    { label: "Published videos", value: metrics.published, hint: "Creator confirmations", icon: Send, tone: "pink" },
    { label: "Settled commissions", value: data.orders.some(order => order.currency === "USD") ? money(settled, "USD", 2) : "—", hint: "USD · This month", icon: CircleDollarSign, tone: "green" },
  ];
  const queue = data.jobs.filter(job => !["published", "cancelled"].includes(job.status)).slice(0, 4);
  const preferred = data.blueprints.filter(row => row.data.product_id === "demo-desk-fan");
  return <>
    <div className="page-heading dashboard-heading">
      <div><h1>Command center</h1><p>Your TikTok affiliate research and production at a glance.</p></div>
      <div className="heading-actions"><span className="today"><CalendarDays size={15} />{new Intl.DateTimeFormat("en-PH", { timeZone: "Asia/Manila", weekday: "short", month: "short", day: "numeric" }).format(new Date())}</span>
        <Button onClick={() => action("research")} disabled={busy}><Radar size={16} /> Run intelligence</Button>
      </div>
    </div>
    <Pipeline data={data} action={action} busy={busy} />
    <div className="metrics">{cards.map(({ label, value, hint, icon: Icon, tone }) => <article key={label} className="panel metric"><div className="metric-head"><span className={"metric-icon " + tone}><Icon size={18} /></span><span>{label}</span></div><div className="metric-value">{value}</div><div className="metric-hint">{hint}</div>{label === "Videos produced" && <progress aria-label="Daily production" value={metrics.generated_today} max={target} />}</article>)}</div>
    <div className="dashboard-grid">
      <Earnings data={data} />
      <section className="panel queue-panel"><div className="panel-head"><div><h2>Production queue</h2><p>Video jobs and approvals</p></div><Button variant="ghost" className="icon-button" aria-label="Open publishing queue" onClick={() => onPage("queue")}><ArrowUpRight size={18} /></Button></div>
        <div className="mini-list">{queue.length ? queue.map(job => <MiniJob key={job.id} job={job} onClick={() => onJob(job.id)} />) : preferred.length ? preferred.map(row => <button type="button" className="mini-job" key={row.id} onClick={() => onPage("blueprints")}>
          <span className="mini-icon photo" /><span><strong>{row.data.title.split(" · ")[0]}</strong><small>{row.data.angle}</small></span><Status status={row.status} />
        </button>) : <Empty icon={Clapperboard} title="No videos in production" detail="Approve a blueprint to prepare the next video." />}</div>
        <div className="queue-footer"><span><Clock3 size={14} /> {metrics.failed} failed jobs</span><button className="text-action" onClick={() => onPage("queue")}>View queue <ArrowRight size={15} /></button></div>
      </section>
      <section className="panel trending"><div className="panel-head"><div><h2><TrendingUp size={19} /> Trending opportunities</h2><p>Products ranked by evidence and affiliate fit</p></div><Button variant="ghost" onClick={() => onPage("intelligence")}>View all <ArrowRight size={15} /></Button></div><OpportunityTable items={data.opportunities.slice(0, 4)} onPick={onPick} /></section>
      <section className="panel activity-panel"><div className="panel-head"><div><h2>Workflow activity</h2><p>Latest updates from your workspace</p></div><Button variant="ghost" className="icon-button" aria-label="View activity logs" onClick={() => onPage("activity")}><ArrowUpRight size={18} /></Button></div><ActivityList items={data.activity.slice(0, 4)} compact /></section>
    </div>
  </>;
}

export function Download({ path }: { path: string }) {
  return <Button asChild><a href={path + "?download=true"}><ArrowDownToLine size={15} /> Download MP4</a></Button>;
}
