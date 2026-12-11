"use client";

import { useCallback, useEffect, useRef, useState, type FormEvent } from "react";
import {
  Activity, AudioLines, BarChart3, Bell, CalendarClock, ChevronDown, ChevronRight, CircleCheck, CircleDollarSign, Clapperboard,
  Compass, FileStack, Film, LayoutDashboard, Menu, Moon, Package, Radar, RefreshCw, Send, Settings2, ShoppingBag, Sun, Users, X, Zap,
} from "lucide-react";
import { Button } from "@/components/button";
import { Dashboard, Tag, type Page } from "@/components/dashboard";
import { AccountForm, Settings } from "@/components/settings";
import { Content, Dialog, EvidenceDetails } from "@/components/views";
import { ApiError, api, json, marketName, post, type Account, type Workspace } from "@/components/studio-data";

const NAV = [
  { name: "Workspace", links: [
    ["dashboard", "Dashboard", LayoutDashboard], ["intelligence", "Intelligence", Radar], ["viral", "Viral Explorer", Compass], ["products", "Products", Package], ["competitors", "Competitors", Users],
  ] },
  { name: "Production", links: [
    ["blueprints", "Blueprints", FileStack], ["studio", "Production Studio", Clapperboard], ["queue", "Publishing Queue", CalendarClock], ["published", "Published Videos", Film],
  ] },
  { name: "Performance", links: [
    ["orders", "Orders", ShoppingBag], ["commissions", "Commissions", CircleDollarSign], ["analytics", "Analytics", BarChart3],
  ] },
  { name: "System", links: [["automation", "Automation", Zap], ["activity", "Activity Logs", Activity], ["settings", "Settings", Settings2]] },
] as const;
const PAGES = Object.fromEntries(NAV.flatMap(group => group.links.map(([key, name]) => [key, name]))) as Record<Page, string>;
const MOBILE = NAV.flatMap(group => [...group.links]).filter(([page]) => ["dashboard", "intelligence", "studio", "queue"].includes(page));

const ABOUT: Partial<Record<Page, string>> = {
  intelligence: "Find commercially relevant topics and audit the evidence behind each ranking.",
  viral: "Explore reference videos, creative observations, and known traffic sources.",
  products: "Compare product fit, supporting evidence, and eligibility.",
  competitors: "Review the creators represented in your research.",
  blueprints: "Review the evidence and scene plan before committing a video to production.",
  studio: "Preview generated videos and review technical quality checks.",
  queue: "Manage finished videos and hand them off for creator review.",
  published: "Find TikTok videos that the creator has confirmed.",
  orders: "Review attributed orders from imported affiliate reports.",
  commissions: "Track pending and settled affiliate revenue.",
  analytics: "Review commission performance and attribution coverage.",
  automation: "Manage the daily research schedule and production limits.",
  activity: "Review events recorded across the workflow.",
  settings: "Manage TikTok Shop authorization, self-hosted providers, and workflow preferences.",
};

function Brand() {
  return <div className="brand"><span className="brand-mark"><AudioLines size={22} strokeWidth={2.7} /></span><div><strong>AI-Tomatic<span> Tok</span></strong><small>TikTok Affiliate Studio</small></div></div>;
}

function readPage(): Page {
  const value = new URLSearchParams(location.search).get("page");
  return value && Object.hasOwn(PAGES, value) ? value as Page : "dashboard";
}

export default function Home() {
  const [page, setPage] = useState<Page>("dashboard");
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [accountId, setAccountId] = useState("");
  const [workspace, setWorkspace] = useState<Workspace | null>(null);
  const [status, setStatus] = useState<"loading" | "ready" | "login" | "error">("loading");
  const [message, setMessage] = useState<{ text: string; error: boolean } | null>(null);
  const [theme, setTheme] = useState("dark");
  const [menu, setMenu] = useState(false);
  const [adding, setAdding] = useState(false);
  const [selectedOpportunity, setSelectedOpportunity] = useState("");
  const [selectedJob, setSelectedJob] = useState("");
  const [busy, setBusy] = useState(false);
  const accountRef = useRef("");
  const working = useRef(false);
  const base = "/accounts/" + accountId;

  const refresh = useCallback(async (id = accountRef.current) => {
    if (!id) return;
    const data = await api<Workspace>("/accounts/" + id + "/workspace");
    if (accountRef.current === id) setWorkspace(data);
  }, []);

  const load = useCallback(async () => {
    setStatus("loading");
    try {
      const rows = await api<Account[]>("/accounts");
      setAccounts(rows);
      const id = rows.find(item => item.id === localStorage.getItem("tok-account"))?.id || rows[0]?.id || "";
      accountRef.current = id;
      setAccountId(id);
      await refresh(id);
      setStatus("ready");
    } catch (error) {
      setStatus(error instanceof ApiError && error.status === 401 ? "login" : "error");
    }
  }, [refresh]);

  useEffect(() => {
    setPage(readPage());
    const saved = localStorage.getItem("tok-theme") || "dark";
    document.documentElement.dataset.theme = saved;
    setTheme(saved);
    const pop = () => setPage(readPage());
    window.addEventListener("popstate", pop);
    void load();
    return () => window.removeEventListener("popstate", pop);
  }, [load]);

  useEffect(() => {
    if (status !== "ready" || !accountId) return;
    const interval = window.setInterval(() => {
      if (document.visibilityState === "visible" && !working.current) void refresh(accountId).catch(error => {
        if (error instanceof ApiError && error.status === 401) setStatus("login");
      });
    }, 3000);
    return () => window.clearInterval(interval);
  }, [accountId, status, refresh]);

  useEffect(() => {
    if (!message) return;
    const timer = setTimeout(() => setMessage(null), message.error ? 9500 : 4500);
    return () => clearTimeout(timer);
  }, [message]);

  function navigate(selected: Page) {
    setPage(selected);
    setMenu(false);
    const next = selected === "dashboard" ? "/" : "/?page=" + selected;
    if (location.pathname + location.search !== next) history.pushState({}, "", next);
    window.scrollTo({ top: 0, behavior: "instant" });
  }

  async function selectAccount(id: string) {
    if (!id || id === accountRef.current) return;
    accountRef.current = id;
    setAccountId(id);
    setWorkspace(null);
    setSelectedJob("");
    setSelectedOpportunity("");
    localStorage.setItem("tok-account", id);
    try { await refresh(id); }
    catch (error) { setMessage({ text: error instanceof Error ? error.message : "Could not switch accounts.", error: true }); }
  }

  async function perform(operation: () => Promise<string | void>) {
    if (working.current) return;
    working.current = true;
    setBusy(true);
    try {
      const result = await operation();
      if (result) setMessage({ text: result, error: false });
      await refresh();
    } catch (error) {
      if (error instanceof ApiError && error.status === 401) setStatus("login");
      setMessage({ text: error instanceof Error ? error.message : "The operation failed.", error: true });
    } finally {
      working.current = false;
      setBusy(false);
    }
  }

  function action(name: string) {
    void perform(async () => {
      if (name === "research") {
        await api(base + "/research", post);
        return "Evidence ranking and blueprint review are up to date.";
      }
      if (name === "generate") {
        const result = await api<{ jobs: string[]; blocked: string[] }>(base + "/generate", post);
        if (!result.jobs.length && result.blocked.length) throw new Error(result.blocked[0]);
        return result.jobs.length ? result.jobs.length + " approved videos queued." : "Approve a blueprint before generating.";
      }
      const result = await api<{ status: string }>(base + "/automation/" + name, post);
      return "Autopilot is " + result.status + ".";
    });
  }

  async function signIn(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const password = new FormData(event.currentTarget).get("password");
    try {
      await api("/session", json("POST", { password }));
      await load();
    } catch (error) {
      setMessage({ text: (error as Error).message, error: true });
    }
  }

  function toggleTheme() {
    const next = theme === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    localStorage.setItem("tok-theme", next);
    setTheme(next);
  }

  const openJob = (id: string) => { setSelectedJob(id); navigate("studio"); };
  const connected = workspace?.capabilities.some(item => item.name === "Seller shop" && item.state === "available" || item.name.endsWith("OAuth") && item.state === "available");
  const activeOpportunity = workspace?.opportunities.find(item => item.id === selectedOpportunity);

  const toast = message && <div className={"toast " + (message.error ? "toast-error" : "")} role={message.error ? "alert" : "status"}>{message.error ? <Activity size={19} /> : <CircleCheck size={19} />}<span>{message.text}</span><Button variant="ghost" className="icon-button" aria-label="Dismiss notification" onClick={() => setMessage(null)}><X size={16} /></Button></div>;

  if (status === "login" || status === "error") return <div className="welcome">
    <section className="panel detail-panel"><Brand />{status === "login" ? <form onSubmit={signIn}><h1>Sign in to the studio</h1><label className="field"><span>Workspace password</span><input required autoComplete="current-password" name="password" type="password" /></label><div className="form-actions"><Button variant="primary" type="submit">Sign in</Button></div></form> : <><h1>Studio API unavailable</h1><p>Check that the backend is running, then reconnect.</p><Button onClick={() => void load()}><RefreshCw size={16} /> Reconnect</Button></>}</section>{toast}</div>;

  return <div className="app-shell">
    {menu && <button className="sidebar-shade" aria-label="Close navigation" onClick={() => setMenu(false)} />}
    <aside className={"sidebar " + (menu ? "sidebar-open" : "")}>
      <Brand />
      <nav className="side-nav" aria-label="Main navigation">{NAV.map(group => <div className="nav-group" key={group.name}><div className="nav-label">{group.name}</div>{group.links.map(([key, label, Icon]) => <button key={key} onClick={() => navigate(key)} className={"nav-link " + (page === key ? "nav-active" : "")} aria-current={page === key ? "page" : undefined}><Icon size={17} /><span>{label}</span>{page === key && <span className="active-dot" />}</button>)}</div>)}</nav>
      <button className="sidebar-account" onClick={() => navigate("settings")}><span className="avatar account-avatar">{workspace?.account.name.split(" ").slice(0, 2).map(word => word[0]).join("") || "ST"}</span><span><strong>{workspace?.account.name || "Studio workspace"}</strong><small>{connected ? "TikTok Shop connected" : "Account settings"}</small></span><ChevronRight size={14} /></button>
    </aside>
    <div className="main">
      <header className="topbar"><div className="breadcrumbs"><Button className="icon-button mobile-menu" variant="ghost" onClick={() => setMenu(!menu)} aria-label="Open navigation"><Menu size={20} /></Button><span>Affiliate Studio</span><ChevronRight size={14} /><strong>{PAGES[page]}</strong></div>
        <div className="topbar-right">
          {workspace?.source === "fixture" && <Tag tone="amber"><span className="status-dot" />Demo data</Tag>}
          {accounts.length > 0 && <div className="account-switch"><span className="avatar">{workspace?.account.name.charAt(0) || "S"}</span><select aria-label="Active TikTok account" value={accountId} onChange={event => void selectAccount(event.target.value)}>{accounts.map(account => <option key={account.id} value={account.id}>{account.name}</option>)}</select><ChevronDown size={14} /></div>}
          <Button variant="ghost" className="icon-button theme-button" onClick={toggleTheme} aria-label={theme === "dark" ? "Use light theme" : "Use dark theme"}>{theme === "dark" ? <Sun size={18} /> : <Moon size={18} />}</Button>
          <Button variant="ghost" className="icon-button activity-button" onClick={() => navigate("activity")} aria-label="Open notifications and activity"><Bell size={18} /></Button>
        </div>
      </header>
      <main className="content" aria-busy={status === "loading" || !workspace || busy}>
        {!workspace ? <div className="loading" aria-label="Loading workspace"><div className="skeleton skeleton-title" /><div className="skeleton skeleton-banner" /><div className="metrics">{Array.from({ length: 4 }, (_, index) => <div className="skeleton skeleton-card" key={index} />)}</div></div> : page === "dashboard" ?
          <Dashboard data={workspace} onPage={navigate} onPick={item => setSelectedOpportunity(item.id)} onJob={openJob} action={action} busy={busy} /> :
          <><div className="page-heading"><div><h1>{PAGES[page]}</h1><p>{ABOUT[page]}</p></div><div className="heading-actions">
            {page === "blueprints" && <Button variant="primary" onClick={() => action("generate")} disabled={busy}><Clapperboard size={16} /> Generate approved videos</Button>}
            {page === "analytics" && <Button onClick={() => void perform(async () => { const result = await api<Workspace>(base + "/workspace"); if (result.account.id === accountRef.current) setWorkspace(result); return "Imported analytics refreshed."; })} disabled={busy}><RefreshCw size={16} /> Refresh analytics</Button>}
            {page === "settings" && <Tag tone={connected ? "cyan" : "muted"}><span className="status-dot" />{marketName(workspace.account.market)} · {connected ? "Authorized" : "Awaiting authorization"}</Tag>}
          </div></div>{page === "settings" ? <Settings key={accountId} data={workspace} base={base} perform={perform} addAccount={() => setAdding(true)} /> :
            <Content key={page + accountId} page={page} data={workspace} base={base} perform={perform} onPick={item => setSelectedOpportunity(item.id)} onJob={openJob} onPage={navigate} selectedJob={selectedJob} action={action} busy={busy} />}</>}
      </main>
    </div>
    <nav className="bottom-nav" aria-label="Mobile navigation">{MOBILE.map(([key, label, Icon]) => <button key={key} onClick={() => navigate(key)} aria-current={page === key ? "page" : undefined}><Icon size={20} />{key === "queue" ? "Queue" : key === "studio" ? "Studio" : label}</button>)}<button onClick={() => setMenu(!menu)}><Menu size={20} /> More</button></nav>
    {adding && <Dialog title="Add a TikTok account" onClose={() => setAdding(false)}><AccountForm endpoint="/accounts" perform={perform} onCreated={account => { setAccounts(rows => [...rows, account]); void selectAccount(account.id); setAdding(false); }} /></Dialog>}
    {activeOpportunity && <EvidenceDetails item={activeOpportunity} base={base} hasAsset={workspace!.assets.includes(activeOpportunity.external_id)} onClose={() => setSelectedOpportunity("")} perform={perform} />}
    {toast}
  </div>;
}
