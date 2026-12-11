"use client";

import { useEffect, useRef, useState, type FormEvent } from "react";
import { ArrowRight, ArrowUpRight, CalendarDays, Check, Clapperboard, DownloadCloud, FileStack, ListVideo, Package, Radar, ScanSearch, Send, ShoppingBag, UploadCloud, Users, X } from "lucide-react";
import { Button } from "./button";
import { ActivityList, Download, Earnings, Empty, MiniJob, OpportunityTable, Pipeline, ProductIcon, Status, Tag, type Page } from "./dashboard";
import { ConnectionStatus, PreferencesForm, type Action } from "./settings";
import { api, dateLabel, json, money, post, type Blueprint, type Job, type Opportunity, type Workspace } from "./studio-data";

export function Dialog({ title, onClose, children }: { title: string; onClose: () => void; children: React.ReactNode }) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => { ref.current?.showModal(); }, []);
  return <dialog aria-label={title} className="dialog" ref={ref} onCancel={onClose} onClick={event => { if (event.target === event.currentTarget) onClose(); }}>
    <div className="dialog-inner"><div className="panel-head"><h2>{title}</h2><Button variant="ghost" className="icon-button" aria-label="Close dialog" onClick={onClose}><X size={20} /></Button></div>{children}</div>
  </dialog>;
}

function UploadButton({ accept, label, onFile }: { accept: string; label: string; onFile: (file: File) => void }) {
  const input = useRef<HTMLInputElement>(null);
  return <><Button onClick={() => input.current?.click()}><UploadCloud size={16} /> {label}</Button><input ref={input} type="file" accept={accept} hidden onChange={event => { const file = event.target.files?.[0]; if (file) onFile(file); event.target.value = ""; }} /></>;
}

function downloadText(name: string, text: string, type = "text/plain") {
  const href = URL.createObjectURL(new Blob([text], { type }));
  const anchor = document.createElement("a");
  anchor.href = href;
  anchor.download = name;
  anchor.click();
  setTimeout(() => URL.revokeObjectURL(href), 1000);
}

function formData(name: string, file: File) {
  const body = new FormData();
  body.append(name, file);
  return { method: "POST", body };
}

export function EvidenceDetails({ item, base, hasAsset, onClose, perform }: {
  item: Opportunity; base: string; hasAsset: boolean; onClose: () => void; perform: Action;
}) {
  const product = item.data;
  return <Dialog title={product.title} onClose={onClose}><div className="detail-summary"><ProductIcon item={item} /><div><strong>{product.topic}</strong><p>{product.seller} · {product.category}</p></div><Tag tone={product.source === "fixture" ? "amber" : "cyan"}>{product.source === "fixture" ? "Development fixture" : "Operator report"}</Tag></div>
    <dl className="detail-grid">
      <div><dt>Opportunity score</dt><dd>{item.score}/100</dd></div><div><dt>Evidence confidence</dt><dd>{item.confidence}%</dd></div>
      <div><dt>Price</dt><dd>{money(product.price, product.currency, 2)}</dd></div><div><dt>Commission rate</dt><dd>{product.commission_rate == null ? "—" : product.commission_rate + "%"}</dd></div>
      <div><dt>Eligibility</dt><dd>{product.eligible === true ? "Reported eligible" : product.eligible === false ? "Reported ineligible" : "Unknown"}</dd></div>
      <div><dt>Stock</dt><dd>{product.in_stock === true ? "Reported in stock" : product.in_stock === false ? "Reported out of stock" : "Unknown"}</dd></div>
    </dl>
    <p><strong>Product fact</strong><br />{product.verified_fact}</p><p><strong>Source</strong><br />{product.source_label}</p>
    <details className="details"><summary>Scoring components</summary><dl className="detail-grid">{Object.entries(product.audit.components).map(([key, value]) => <div key={key}><dt>{key} · {product.audit.weights[key]}%</dt><dd>{value ?? "Unavailable"}</dd></div>)}</dl></details>
    <div className="detail-references"><h3>Reference evidence</h3>{product.evidence.map(ref => <article key={ref.id}>
      <strong>{ref.creator || ref.id}</strong><small>{dateLabel(ref.observed_at)} · {ref.traffic} traffic</small><p>{ref.observation}</p>
      {ref.url && <a href={ref.url} target="_blank" rel="noreferrer">Open source <ArrowUpRight size={14} /></a>}
    </article>)}</div>
    <div className="form-actions"><UploadButton accept="image/jpeg,image/png,image/webp" label={hasAsset ? "Replace product image" : "Upload permitted product image"} onFile={file => void perform(async () => {
      await api(base + "/opportunities/" + item.id + "/image", formData("image", file));
      return "Product image saved for future renders.";
    })} />{product.product_url && <Button asChild><a href={product.product_url} target="_blank" rel="noreferrer">Open product <ArrowUpRight size={14} /></a></Button>}</div>
  </Dialog>;
}

function Research({ data, base, perform, onPick }: { data: Workspace; base: string; perform: Action; onPick: (row: Opportunity) => void }) {
  const [date, setDate] = useState(() => new Intl.DateTimeFormat("en-CA", { year: "numeric", month: "2-digit", day: "2-digit", timeZone: "Asia/Manila" }).format(new Date(Date.now() - 86400000)));
  const [period, setPeriod] = useState("7D");
  return <div className="page-stack">
    <section className="panel detail-panel"><div className="panel-head"><div><h2><Radar size={19} /> Official bestseller feeds</h2><p>Products, videos, creators and LIVE rankings for the authorized seller market.</p></div><Tag>Seller OAuth</Tag></div>
      <form className="inline-form" onSubmit={event => { event.preventDefault(); void perform(async () => { const result = await api<Record<string, { state: string }>>(base + "/tiktok/rankings", json("POST", { date, period })); const passed = Object.values(result).filter(entry => entry.state === "available").length; return passed + " of 4 feeds returned data."; }); }}>
        <label className="field"><span>Market date</span><input type="date" value={date} onChange={event => setDate(event.target.value)} required /></label>
        <label className="field"><span>Ranking period</span><select value={period} onChange={event => setPeriod(event.target.value)}><option>1D</option><option>7D</option><option>30D</option></select></label>
        <Button type="submit" variant="primary"><ScanSearch size={16} /> Fetch rankings</Button>
      </form><ConnectionStatus data={data} />
      {data.snapshots.length > 0 && <details className="details"><summary>Saved API responses</summary><ul className="raw-list">{data.snapshots.map(row => <li key={row.id}><a href={"/api" + base + "/snapshots/" + row.id} target="_blank" rel="noreferrer">{row.path.split("/")[3]} · {row.period} · {dateLabel(row.created, true)} <ArrowUpRight size={13} /></a></li>)}</ul></details>}
    </section>
    <section className="panel detail-panel"><div className="panel-head"><div><h2>Evidence reports</h2><p>{data.report_at ? "Latest ranking updated " + dateLabel(data.report_at, true) + "." : "Import normalized evidence to rank products and build blueprints."}</p></div>
      <UploadButton accept=".json,application/json" label="Import evidence JSON" onFile={file => void perform(async () => {
        if (file.size > 2_000_000) throw new Error("Use an evidence JSON file under 2 MB.");
        const body = JSON.parse(await file.text());
        await api(base + "/evidence", json("POST", body));
        return "Evidence imported and ranked.";
      })} /></div>
      <OpportunityTable items={data.opportunities} onPick={onPick} />
    </section>
  </div>;
}

function References({ data }: { data: Workspace }) {
  const [type, setType] = useState("all");
  const [term, setTerm] = useState("");
  const rows = data.opportunities.flatMap(item => item.data.evidence.map(ref => ({ item, ref })))
    .filter(({ item, ref }) => (type === "all" || type === ref.traffic) && (item.data.title + ref.creator + ref.observation).toLowerCase().includes(term.toLowerCase()));
  return <section className="panel detail-panel"><div className="panel-head"><div><h2>Reference videos</h2><p>Commercial references from the selected evidence report.</p></div><Tag>{rows.length} references</Tag></div>
    <div className="inline-form"><label className="field"><span>Search references</span><input value={term} onChange={event => setTerm(event.target.value)} placeholder="Product or creator" /></label>
      <label className="field"><span>Traffic source</span><select value={type} onChange={event => setType(event.target.value)}>{["all", "organic", "paid", "unknown"].map(item => <option key={item}>{item}</option>)}</select></label></div>
    {rows.length ? <div className="reference-grid">{rows.map(({ item, ref }) => <article className="reference-card" key={item.id + ref.id}>
      <div className="detail-summary"><ProductIcon item={item} /><div><strong>{item.data.title}</strong><p>{ref.creator || ref.id}</p></div><Tag>{ref.traffic} traffic</Tag></div>
      <p>{ref.observation}</p><div className="subtle">{dateLabel(ref.observed_at)} · {ref.views == null ? "Views unavailable" : ref.views.toLocaleString() + " views"}{ref.format && " · " + ref.format}</div>
      {ref.url && <Button asChild variant="ghost"><a href={ref.url} target="_blank" rel="noreferrer">Open reference <ArrowUpRight size={14} /></a></Button>}
    </article>)}</div> : <Empty icon={ScanSearch} title="No matching references" />}
  </section>;
}

function Competitors({ data }: { data: Workspace }) {
  const groups = new Map<string, Set<string>>();
  for (const item of data.opportunities) {
    for (const ref of item.data.evidence) {
      if (!ref.creator) continue;
      const linked = groups.get(ref.creator) || new Set<string>();
      linked.add(ref.id);
      groups.set(ref.creator, linked);
    }
  }
  return <section className="panel detail-panel"><div className="panel-head"><div><h2>Referenced creators</h2><p>Coverage in the current evidence report.</p></div></div>
    {groups.size ? <div className="table-scroll"><table><thead><tr><th>Creator</th><th>Distinct references</th></tr></thead><tbody>{Array.from(groups).sort((a, b) => b[1].size - a[1].size).map(([creator, refs]) => <tr key={creator}><td>{creator}</td><td>{refs.size}</td></tr>)}</tbody></table></div> : <Empty icon={Users} title="No creators in this report" />}
  </section>;
}

function BlueprintCard({ item, base, perform, job, onJob }: { item: Blueprint; base: string; perform: Action; job?: Job; onJob: (id: string) => void }) {
  const spec = item.data;
  function act(action: string) {
    void perform(async () => {
      const result = await api<{ jobs?: string[] }>(base + "/blueprints/" + item.id + "/" + action, post);
      if (action === "render" && result.jobs?.[0]) onJob(result.jobs[0]);
      return action === "approve" ? "Blueprint approved." : action === "reject" ? "Blueprint rejected." : "Slideshow queued.";
    });
  }
  function caption(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const values = new FormData(event.currentTarget);
    void perform(async () => {
      await api(base + "/blueprints/" + item.id, json("PATCH", { caption: values.get("caption") }));
      return "Publishing caption saved.";
    });
  }
  return <article className="panel detail-panel blueprint-card">
    <div className="panel-head"><div><h2>{spec.title}</h2><p>{spec.format} · {spec.duration}s · {spec.reference_ids.length} references</p></div><Status status={item.status} /></div>
    <ol className="storyboard">{spec.frames.map(frame => <li key={frame.start}><time>{frame.start}s–{frame.end}s</time><strong>{frame.text}</strong><small>{frame.motion}</small></li>)}</ol>
    <details className="details"><summary>Caption and source references</summary>
      <form onSubmit={caption}><label className="field"><span>Publishing caption</span><textarea name="caption" defaultValue={spec.caption} maxLength={1400} required /></label><div className="form-actions"><Button type="submit">Save caption</Button></div></form>
      <p className="subtle">{spec.reference_ids.join(" · ")}</p><p className="subtle">{spec.disclosures.join(" · ")}</p>
    </details>
    <div className="form-actions">{job ? <Button onClick={() => onJob(job.id)}>Open production job <ArrowRight size={15} /></Button> : <>
      {item.status !== "approved" && <Button variant="primary" onClick={() => act("approve")}><Check size={16} /> Approve blueprint</Button>}
      {item.status === "approved" && <Button variant="primary" onClick={() => act("render")}><Clapperboard size={16} /> Render slideshow</Button>}
      {item.status !== "rejected" && <Button variant="ghost" onClick={() => act("reject")}>Reject</Button>}
    </>}</div>
  </article>;
}

function Studio({ data, base, current, onJob, onPage }: { data: Workspace; base: string; current: string; onJob: (id: string) => void; onPage: (page: Page) => void }) {
  const job = data.jobs.find(row => row.id === current) || data.jobs[0];
  const preview = "/api" + base + "/jobs/" + job?.id + "/media";
  return <div className="studio-grid">
    <section className="panel studio-preview"><div className="panel-head"><div><h2>Video preview</h2><p>1080 × 1920 · 30 fps</p></div>{job && <Status status={job.status} />}</div>
      {job?.has_video ? <video key={job.id} controls playsInline preload="metadata" src={preview} poster={preview + "?poster=true"} aria-label={job.title} /> :
        <div className={"preview-empty " + (job?.blueprint.product_id === "demo-desk-fan" ? "sample-photo" : "")}><Empty icon={Clapperboard} title={job?.status === "rendering" ? "Rendering slideshow" : "No video selected"} detail={job?.status === "rendering" ? "The worker will add the preview after technical QA." : "Approve a blueprint and start an eligible render."} /></div>}
      <div className="form-actions">{job?.has_video ? <Download path={preview} /> : <Button onClick={() => onPage("blueprints")}>Review blueprints</Button>}</div>
    </section><div className="page-stack">
      <section className="panel detail-panel"><div className="panel-head"><div><h2>{job?.title || "Production details"}</h2><p>{job ? job.blueprint.format + " · " + job.blueprint.duration + " seconds" : "Select a production job."}</p></div></div>
        {job && <><progress max={100} value={job.progress} aria-label="Render progress" /><p className="subtle">{job.result.error || job.blueprint.caption}</p>
          {job.result.checks && <div className="check-grid">{Object.entries(job.result.checks).map(([key, passed]) => <Tag key={key} tone={passed ? "cyan" : "pink"}>{passed ? "✓ " : "× "}{key.replaceAll("_", " ")}</Tag>)}</div>}
          <div className="form-actions"><Button onClick={() => onPage("queue")}>Open publishing queue <ArrowRight size={15} /></Button></div></>}
      </section>
      {data.jobs.length > 1 && <section className="panel detail-panel"><div className="panel-head"><h2>Production jobs</h2></div>{data.jobs.map(row => <MiniJob key={row.id} job={row} onClick={() => onJob(row.id)} />)}</section>}
    </div>
  </div>;
}

function Queue({ data, base, perform, onJob, published }: { data: Workspace; base: string; perform: Action; onJob: (id: string) => void; published: boolean }) {
  const [calendar, setCalendar] = useState(false);
  const [handoff, setHandoff] = useState<Job | null>(null);
  const jobs = data.jobs.filter(job => published ? job.status === "published" : !["published", "cancelled"].includes(job.status)).filter(job => !calendar || job.scheduled_at).sort((a, b) => calendar ? String(a.scheduled_at).localeCompare(String(b.scheduled_at)) : 0);
  function change(job: Job, action: string) {
    void perform(async () => {
      await api(base + "/jobs/" + job.id + "/" + action, post);
      return "Job updated.";
    });
  }
  return <section className="panel detail-panel"><div className="panel-head"><div><h2>{published ? "Publication history" : "Production and handoff"}</h2><p>{published ? "Videos confirmed by the creator." : "Review downloads and set manual publishing times."}</p></div>
    {!published && <div className="segmented"><button onClick={() => setCalendar(false)} aria-pressed={!calendar}><ListVideo size={15} /> List</button><button onClick={() => setCalendar(true)} aria-pressed={calendar}><CalendarDays size={15} /> Schedule</button></div>}</div>
    {!jobs.length ? <Empty icon={Send} title={calendar ? "No scheduled handoffs" : published ? "No confirmed publications" : "The queue is empty"} detail={published || calendar ? undefined : "Approve and render a blueprint to add a video."} /> :
      <div className="queue-rows">{jobs.map(job => <article key={job.id} className="queue-row">
        <MiniJob job={job} onClick={() => onJob(job.id)} />
        <div className="queue-row-actions">
          {job.scheduled_at && <span className="subtle">{dateLabel(job.scheduled_at, true)}</span>}
          {job.status === "queued" && <Button onClick={() => change(job, "pause")}>Pause</Button>}
          {job.status === "paused" && <Button onClick={() => change(job, "resume")}>Resume</Button>}
          {job.status === "failed" && <Button disabled={job.attempts >= 3} onClick={() => change(job, "retry")}>Retry</Button>}
          {["queued", "paused", "ready", "scheduled"].includes(job.status) && <Button variant="ghost" onClick={() => change(job, "cancel")}>Cancel</Button>}
          {job.has_video && !published && <Button onClick={() => setHandoff(job)}>Review handoff</Button>}
          {published && job.publish_url && <Button asChild><a target="_blank" rel="noreferrer" href={job.publish_url}>Open on TikTok <ArrowUpRight size={14} /></a></Button>}
        </div>
      </article>)}</div>}
    {handoff && <Dialog title="Review publishing handoff" onClose={() => setHandoff(null)}>
      <div className="form-actions"><Download path={"/api" + base + "/jobs/" + handoff.id + "/media"} /><Button onClick={() => downloadText("tiktok-caption.txt", handoff.blueprint.caption)}><DownloadCloud size={15} /> Download caption</Button></div>
      <dl className="detail-grid"><div><dt>Account</dt><dd>{data.account.name}</dd></div><div><dt>Product identifier</dt><dd>{handoff.blueprint.product_id}</dd></div><div><dt>Disclosure review</dt><dd>{handoff.blueprint.disclosures.join(" · ")}</dd></div></dl>
      {handoff.blueprint.source === "fixture" ? <div className="inline-note">Development sample. Use this file to test the video workflow.</div> : <>
        <Button asChild><a href="https://www.tiktok.com/upload" target="_blank" rel="noreferrer">Open TikTok upload <ArrowUpRight size={15} /></a></Button>
        <form className="details" onSubmit={event => { event.preventDefault(); const fields = new FormData(event.currentTarget); void perform(async () => { await api(base + "/jobs/" + handoff.id + "/publication", json("PUT", { video_url: fields.get("url"), product_anchor_checked: fields.has("product_anchor_checked") })); setHandoff(null); return "Publication recorded as creator-confirmed."; }); }}>
          <label className="field"><span>Published TikTok video URL</span><input name="url" type="url" required placeholder="https://www.tiktok.com/@username/video/…" /></label><label className="check-field"><input type="checkbox" name="product_anchor_checked" required /> I checked the published product anchor.</label>
          <div className="form-actions"><Button type="submit" variant="primary">Confirm publication</Button></div>
        </form></>}
      <form className="details" onSubmit={event => {
        event.preventDefault();
        const values = new FormData(event.currentTarget);
        void perform(async () => {
          await api(base + "/jobs/" + handoff.id + "/schedule", json("PUT", { at: values.get("at") + ":00+08:00" }));
          setHandoff(null);
          return "Manual publishing time saved.";
        });
      }}><label className="field"><span>Manual publishing time (Manila)</span><input name="at" type="datetime-local" defaultValue={handoff.scheduled_at ? new Date(new Date(handoff.scheduled_at).getTime() + 8 * 3600000).toISOString().slice(0,16) : ""} required /></label><div className="form-actions"><Button type="submit">Save publishing time</Button></div></form>
    </Dialog>}
  </section>;
}

function Orders({ data, base, perform, commission }: { data: Workspace; base: string; perform: Action; commission: boolean }) {
  const [filter, setFilter] = useState("all");
  const rows = data.orders.filter(row => filter === "all" || row.status === filter);
  return <div className="page-stack">{commission && <Earnings data={data} detailed />}
    <section className="panel detail-panel"><div className="panel-head"><div><h2>Affiliate order records</h2><p>Commission amounts from operator-imported reports.</p></div><div className="form-actions">
      <Button onClick={() => downloadText("affiliate-report-template.csv", "order_id,product_id,video_id,report_date,currency,status,commission\n", "text/csv")}>CSV headers</Button>
      <UploadButton accept=".csv,text/csv" label="Import report CSV" onFile={file => void perform(async () => {
        const result = await api<{ rows: number; changed: number }>(base + "/orders/import", formData("report", file));
        return "Reconciled " + result.changed + " of " + result.rows + " report rows.";
      })} /></div></div>
      <label className="field inline-filter"><span>Order status</span><select value={filter} onChange={event => setFilter(event.target.value)}>{["all", "estimated", "pending", "settled", "cancelled", "refunded"].map(row => <option key={row}>{row}</option>)}</select></label>
      {rows.length ? <div className="table-scroll"><table><thead><tr><th>Order</th><th>Product</th><th>Report date</th><th>Status</th><th>Commission</th></tr></thead><tbody>{rows.map(row => <tr key={row.id}><td>{row.order_id}</td><td>{row.product_id}</td><td>{dateLabel(row.report_date + "T00:00:00+08:00")}</td><td><Status status={row.status} /></td><td>{money(row.commission_minor / 100, row.currency, 2)}</td></tr>)}</tbody></table></div> : <Empty icon={ShoppingBag} title="No matching orders" detail="Import a normalized affiliate report to see reconciled order and commission records." />}
    </section></div>;
}

function Analytics({ data, base, perform }: { data: Workspace; base: string; perform: Action }) {
  const performance = data.performance;
  return <div className="page-stack"><Earnings data={data} detailed />
    <section className="panel detail-panel"><div className="panel-head"><div><h2>Video performance</h2><p>30-day performance matched to creator-confirmed videos.</p></div><div className="form-actions">
      <Button onClick={() => downloadText("video-performance-template.csv", "video_id,observed_on,total_views,verified_organic_views,product_impressions,product_clicks,source_ref\n", "text/csv")}>CSV headers</Button>
      <UploadButton accept=".csv,text/csv" label="Import performance CSV" onFile={file => void perform(async () => {
        const result = await api<{ rows: number; changed: number }>(base + "/performance/import", formData("report", file));
        return "Reconciled " + result.changed + " of " + result.rows + " performance rows.";
      })} /></div></div>
    {performance.imported_rows > 0 ? <>
      <dl className="detail-grid"><div><dt>Known views</dt><dd>{performance.known_views?.toLocaleString() ?? "Unavailable"}</dd></div><div><dt>Product clicks</dt><dd>{performance.product_clicks?.toLocaleString() ?? "Unavailable"}</dd></div>
        <div><dt>Verified organic views used in KPI</dt><dd>{performance.verified_organic_views?.toLocaleString() ?? "Unavailable"}</dd></div><div><dt>Settled commission per 1,000 verified organic views</dt><dd>{Object.entries(performance.commission_per_thousand).map(([currency, value]) => money(value, currency, 2)).join(" · ") || "Unavailable"}</dd></div></dl>
      <p className="subtle">{performance.verified_videos} videos with usable organic view coverage · {performance.excluded_videos} with incomplete organic reporting. Orders are matched by video ID.</p>
      <div className="table-scroll"><table><thead><tr><th>Video and creative angle</th><th>Opportunity score</th><th>Known views</th><th>Settled commission</th></tr></thead>
        <tbody>{performance.insights.map(row => <tr key={row.video_id}><td><strong>{row.title}</strong><small className="block">{row.creative_angle}</small></td><td>{row.opportunity_score.toFixed(1)}</td><td>{row.views?.toLocaleString() ?? "—"}</td><td>{Object.entries(row.settled_minor).map(([currency, value]) => money(value / 100, currency, 2)).join(" · ") || "—"}</td></tr>)}</tbody>
      </table></div></> : <Empty icon={Radar} title="No performance reports imported" detail="Import daily metrics with a source reference for each confirmed video." />}
    </section></div>;
}

export function Content({ page, data, base, perform, onPick, onJob, onPage, selectedJob, action, busy }: {
  page: Page; data: Workspace; base: string; perform: Action; onPick: (row: Opportunity) => void;
  onJob: (id: string) => void; onPage: (page: Page) => void; selectedJob: string; action: (action: string) => void; busy: boolean;
}) {
  switch (page) {
    case "intelligence": return <Research data={data} base={base} perform={perform} onPick={onPick} />;
    case "viral": return <References data={data} />;
    case "products": return <section className="panel detail-panel"><div className="panel-head"><div><h2>Ranked affiliate products</h2><p>Review the evidence, eligibility and product assets.</p></div></div><OpportunityTable items={data.opportunities} onPick={onPick} /></section>;
    case "competitors": return <Competitors data={data} />;
    case "blueprints": return data.blueprints.length ? <div className="reference-grid">{data.blueprints.map(item => <BlueprintCard key={item.id} item={item} job={data.jobs.find(row => row.blueprint_id === item.id)} base={base} perform={perform} onJob={onJob} />)}</div> : <section className="panel"><Empty icon={FileStack} title="No blueprints ready for review" detail="Import fresh source evidence for eligible products." /></section>;
    case "studio": return <Studio data={data} base={base} current={selectedJob} onJob={onJob} onPage={onPage} />;
    case "queue": return <Queue data={data} base={base} perform={perform} onJob={onJob} published={false} />;
    case "published": return <Queue data={data} base={base} perform={perform} onJob={onJob} published />;
    case "orders": return <Orders data={data} base={base} perform={perform} commission={false} />;
    case "commissions": return <Orders data={data} base={base} perform={perform} commission />;
    case "analytics": return <Analytics data={data} base={base} perform={perform} />;
    case "automation": return <div className="page-stack"><Pipeline data={data} action={action} busy={busy} /><PreferencesForm data={data} base={base} perform={perform} /></div>;
    case "activity": return <section className="panel detail-panel"><div className="panel-head"><div><h2>Recent workspace activity</h2><p>Research, approvals, production and account events.</p></div></div><ActivityList items={data.activity} /></section>;
    default: return null;
  }
}
