"use client";

import { useState, type FormEvent } from "react";
import { ArrowUpRight, Cable, CircleHelp, LockKeyhole, Settings2, SlidersHorizontal } from "lucide-react";
import { Button } from "./button";
import { Empty, Status, Tag } from "./dashboard";
import { type Account, type Workspace, api, dateLabel, json, marketName, post } from "./studio-data";

export type Action = (operation: () => Promise<string | void>) => Promise<void>;

function FormField({ label, children }: { label: string; children: React.ReactNode }) {
  return <label className="field"><span>{label}</span>{children}</label>;
}

const fields = [
  ["app_key", "App key"], ["app_secret", "App secret"], ["access_token", "Seller access token"], ["refresh_token", "Seller refresh token"],
  ["shop_id", "Shop ID"], ["shop_cipher", "Shop cipher"], ["creator_id", "Creator ID"],
];

function DeveloperApp({ data, base, perform }: { data: Workspace; base: string; perform: Action }) {
  const configured = data.developer_app.credentials.length === 2;
  const check = data.developer_app.check;
  const labels: Record<string, string> = {
    available: "Credentials verified", "invalid-credentials": "Credentials rejected", "grant-unavailable": "App token grant unavailable", unreachable: "TikTok could not be reached", error: "Credential check failed",
  };

  function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = Object.fromEntries(new FormData(form));
    void perform(async () => {
      await api(base + "/developer-app", json("PUT", values));
      form.reset();
      return "TikTok developer credentials encrypted and saved.";
    });
  }

  return <section className="panel detail-panel">
    <div className="panel-head"><div><h2><LockKeyhole size={19} /> TikTok for Developers</h2><p>Save the client key and secret from Manage apps. Use the TikTok Shop panel below for seller and creator access.</p></div>
      <Tag tone={check?.state === "available" ? "cyan" : check ? "amber" : "muted"}>{check ? labels[check.state] || "Check required" : configured ? "Configured" : "Awaiting credentials"}</Tag>
    </div>
    <form onSubmit={save}><div className="form-grid">
      <FormField label="Client key"><input name="client_key" type="password" autoComplete="off" required={!configured} placeholder={configured ? "Saved · enter a replacement" : ""} /></FormField>
      <FormField label="Client secret"><input name="client_secret" type="password" autoComplete="new-password" required={!configured} placeholder={configured ? "Saved · enter a replacement" : ""} /></FormField>
    </div><div className="form-actions"><Button type="submit" variant="primary">Save developer credentials</Button><Button disabled={!configured} onClick={() => void perform(async () => {
      const result = await api<{ state: string }>(base + "/developer-app/test", post);
      if (result.state !== "available") throw new Error(labels[result.state] || "Credential check failed.");
      return "TikTok accepted the app credentials.";
    })}>Test developer credentials</Button></div></form>
    {check && <p className="subtle">Last checked {dateLabel(check.checked, true)}.</p>}
  </section>;
}

export function ConnectionStatus({ data }: { data: Workspace }) {
  if (!data.capabilities.length) return <Empty icon={Cable} title="No capabilities verified" detail="Test the seller connection or run a bestseller lookup." />;
  return <div className="table-scroll"><table><thead><tr><th>Capability</th><th>Status</th><th>Details</th></tr></thead><tbody>
    {data.capabilities.map(entry => <tr key={entry.name}><td>{entry.name}</td><td><Status status={entry.state} /></td><td>
      {entry.details.scopes?.length ? entry.details.scopes.join(", ") : entry.details.api_code ? "TikTok API code " + entry.details.api_code : "Checked " + dateLabel(entry.checked, true)}
      {entry.details.expires ? <small className="block">Expires {dateLabel(new Date(entry.details.expires * 1000).toISOString(), true)}</small> : null}
    </td></tr>)}
  </tbody></table></div>;
}

export function AccountForm({ account, endpoint, perform, onCreated }: { account?: Account; endpoint: string; perform: Action; onCreated?: (account: Account) => void }) {
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const body = Object.fromEntries(new FormData(event.currentTarget));
    void perform(async () => {
      const result = await api<Account>(endpoint, json(account ? "PATCH" : "POST", body));
      onCreated?.(result);
      return account ? "Account settings saved." : "Account added.";
    });
  }

  return <form onSubmit={submit}><div className="form-grid">
    <FormField label="Display name"><input name="name" required maxLength={100} defaultValue={account?.name} placeholder="Sulit Live TV" /></FormField>
    <FormField label="TikTok username"><input name="username" defaultValue={account?.username} placeholder="@yourusername" /></FormField>
    <FormField label="Country or market"><select name="market" defaultValue={account?.market || "PH"}>{Array.from(new Set(["PH", "ID", "MY", "SG", "TH", "VN", "GB", "US", "IE", ...account?.market ? [account.market] : []])).map(code => <option key={code} value={code}>{marketName(code)}</option>)}</select></FormField>
    <FormField label="Account type"><select name="kind" defaultValue={account?.kind || "Affiliate Creator"}>{["Affiliate Creator", "Seller", "Seller and Creator"].map(kind => <option key={kind}>{kind}</option>)}</select></FormField>
    <FormField label="Profile URL"><input name="profile_url" type="url" defaultValue={account?.profile_url} placeholder="https://www.tiktok.com/@yourusername" /></FormField>
    <FormField label="Showcase URL"><input name="showcase_url" type="url" defaultValue={account?.showcase_url} placeholder="https://vt.tiktok.com/…" /></FormField>
  </div><div className="form-actions"><Button type="submit" variant="primary">{account ? "Save account" : "Add account"}</Button></div></form>;
}

export function PreferencesForm({ data, base, perform }: { data: Workspace; base: string; perform: Action }) {
  const preferences = data.account.preferences;
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const values = new FormData(event.currentTarget);
    const body = {
      daily_target: Number(values.get("daily_target")), max_backlog: Number(values.get("max_backlog")),
      research_time: values.get("research_time"), monthly_target: Number(values.get("monthly_target")),
      weights: Object.fromEntries(Object.keys(preferences.weights).map(key => [key, Number(values.get(key))])),
    };
    void perform(async () => {
      await api(base + "/preferences", json("PUT", body));
      return "Automation targets saved.";
    });
  }

  return <section className="panel detail-panel"><div className="panel-head"><div><h2><SlidersHorizontal size={19} /> Automation targets</h2><p>Daily scheduling uses Asia/Manila.</p></div></div>
    <form onSubmit={submit}><div className="form-grid">
      <FormField label="Daily video target"><input name="daily_target" type="number" min={1} max={20} required defaultValue={preferences.daily_target} /></FormField>
      <FormField label="Maximum open jobs"><input name="max_backlog" type="number" min={1} max={120} required defaultValue={preferences.max_backlog} /></FormField>
      <FormField label="Daily research time"><input name="research_time" type="time" required defaultValue={preferences.research_time} /></FormField>
      <FormField label="Monthly commission target in USD"><input name="monthly_target" type="number" min={0} required defaultValue={preferences.monthly_target} /></FormField>
    </div><details className="details"><summary>Opportunity ranking weights</summary><div className="form-grid">{Object.entries(preferences.weights).map(([key, value]) => <FormField key={key} label={key[0].toUpperCase() + key.slice(1) + " (%)"}><input name={key} type="number" min={0} max={100} defaultValue={value} required /></FormField>)}</div></details>
    <div className="form-actions"><Button type="submit" variant="primary">Save targets</Button></div></form>
  </section>;
}

const providerTypes = [
  ["llm", "Language model"], ["vision", "Vision model"], ["image", "Image generation"], ["video", "Video generation"], ["tts", "English voice-over"],
];

function ProviderForm({ name, label, data, base, perform }: { name: string; label: string; data: Workspace; base: string; perform: Action }) {
  const settings = data.account.preferences.providers?.[name];
  const [models, setModels] = useState<string[]>([]);
  const [url, setUrl] = useState(settings?.url || "");
  const [model, setModel] = useState(settings?.model || "");
  function submit(event: FormEvent) {
    event.preventDefault();
    void perform(async () => {
      await api(base + "/providers/" + name, json("PUT", { url, model }));
      return label + " settings saved.";
    });
  }
  function test() {
    void perform(async () => {
      const result = await api<{ reachable: boolean; models: string[] }>(base + "/providers/" + name + "/test", post);
      setModels(result.models);
      return result.models.length ? "Discovered " + result.models.length + " models." : "Endpoint responded successfully.";
    });
  }
  return <details className="details provider"><summary>{label}{settings && <Tag tone="cyan">Configured</Tag>}</summary><form onSubmit={submit}><div className="form-grid">
    <FormField label="Endpoint URL"><input type="url" required value={url} onChange={event => setUrl(event.target.value)} placeholder={name === "llm" ? "http://127.0.0.1:11434" : "http://your-server:port"} /></FormField>
    <FormField label={name === "tts" ? "Voice" : "Model name"}><input value={model} onChange={event => setModel(event.target.value)} list={"models-" + name} /><datalist id={"models-" + name}>{models.map(item => <option key={item} value={item} />)}</datalist></FormField>
  </div><div className="form-actions"><Button type="submit">Save provider</Button><Button disabled={!settings} onClick={test}>Test connection</Button></div></form></details>;
}

export function Settings({ data, base, perform, addAccount }: { data: Workspace; base: string; perform: Action; addAccount: () => void }) {
  const [sellerLink, setSellerLink] = useState("");
  const [remove, setRemove] = useState(false);
  function saveCredentials(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = Object.fromEntries(new FormData(form));
    void perform(async () => {
      await api(base + "/credentials", json("POST", values));
      form.reset();
      return "Credentials encrypted and saved.";
    });
  }
  function authorize(role: "seller" | "creator") {
    void perform(async () => {
      const response = await api<{ url: string }>(base + "/oauth/" + role, json("POST", { seller_link: sellerLink }));
      location.assign(response.url);
    });
  }

  return <div className="settings-stack">
    <section className="panel detail-panel"><div className="panel-head"><div><h2><Settings2 size={19} /> TikTok account</h2><p>Configure the creator workspace and market.</p></div><Button onClick={addAccount}>Add account</Button></div><AccountForm account={data.account} endpoint={base} perform={perform} /></section>
    <DeveloperApp data={data} base={base} perform={perform} />
    <section className="panel detail-panel"><div className="panel-head"><div><h2><LockKeyhole size={19} /> TikTok Shop credentials</h2><p>Use OAuth for seller and creator access. Developer credentials are encrypted at rest.</p></div><Tag>Official API</Tag></div>
      <form onSubmit={saveCredentials}><div className="form-grid">{fields.map(([name, label]) => <FormField key={name} label={label}><input name={name} type="password" autoComplete="new-password" placeholder={data.credentials.includes(name) ? "Saved · enter a replacement" : ""} /></FormField>)}</div><div className="form-actions"><Button type="submit" variant="primary">Save credentials</Button><Button onClick={() => setRemove(!remove)} disabled={!data.credentials.length && !data.capabilities.length}>Disconnect locally</Button></div></form>
      {remove && <div className="inline-note">Remove saved credentials and capability checks for this workspace? <Button variant="danger" onClick={() => void perform(async () => { await api(base + "/credentials", { method: "DELETE" }); setRemove(false); return "Local authorization removed."; })}>Remove credentials</Button></div>}
      <div className="section-separator" />
      <FormField label="Seller authorization link from Partner Center"><input value={sellerLink} onChange={event => setSellerLink(event.target.value)} type="url" placeholder="https://services.tiktokshop.com/open/authorize?service_id=…" /></FormField>
      <div className="form-actions"><Button onClick={() => authorize("seller")}>Authorize seller <ArrowUpRight size={14} /></Button><Button onClick={() => authorize("creator")}>Authorize creator <ArrowUpRight size={14} /></Button><Button onClick={() => void perform(async () => { await api(base + "/tiktok/test", post); return "Seller connection check complete."; })}>Test seller connection</Button></div>
      <div className="form-actions">{(["seller", "creator"] as const).map(role => <Button key={role} onClick={() => void perform(async () => { await api(base + "/oauth/" + role + "/refresh", post); return "Authorization refreshed."; })}>Refresh {role}</Button>)}<Button variant="ghost" asChild><a href="https://partner.tiktokshop.com/" target="_blank" rel="noreferrer"><CircleHelp size={15} /> Partner Center</a></Button></div>
    </section>
    <section className="panel detail-panel"><div className="panel-head"><div><h2><Cable size={19} /> API capabilities</h2><p>Observed permissions and endpoint responses for this account.</p></div></div><ConnectionStatus data={data} /></section>
    <section className="panel detail-panel"><div className="panel-head"><div><h2>Self-hosted providers</h2><p>Save endpoints and discover Ollama models. Slideshow rendering uses the local FFmpeg worker.</p></div></div>{providerTypes.map(([name, label]) => <ProviderForm key={name} name={name} label={label} data={data} base={base} perform={perform} />)}</section>
    <PreferencesForm data={data} base={base} perform={perform} />
  </div>;
}
