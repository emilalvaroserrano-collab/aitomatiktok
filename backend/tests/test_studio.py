from datetime import datetime
from urllib.parse import parse_qs, urlsplit

import httpx
from sqlalchemy import select

from app import main, tiktok
from app.config import Session
from app.fixtures import sample_evidence
from app.models import Blueprint, Credential, Job
from app.render import process_next
from app.workflow import MANILA

DEMO = "/accounts/sulit-live-tv"


def test_fixture_approval_render_and_handoff(client):
    state = client.get(DEMO + "/workspace").json()
    assert state["source"] == "fixture"
    assert len(state["opportunities"]) == 4
    item = next(bp for bp in state["blueprints"] if bp["data"]["title"] == "Compact desk fan · Problem and solution")
    action = DEMO + "/blueprints/" + item["id"]
    assert client.post(action + "/render").status_code == 409
    assert client.post(action + "/approve").json()["status"] == "approved"
    job = client.post(action + "/render").json()["jobs"][0]
    assert client.post(action + "/render").status_code == 409
    process_next()
    row = client.get(DEMO + "/workspace").json()["jobs"][0]
    assert row["id"] == job and row["status"] == "ready"
    assert all(row["result"]["checks"].values())
    clip = client.get(DEMO + "/jobs/" + job + "/media", headers={"Range": "bytes=0-99"})
    assert clip.status_code == 206 and len(clip.content) == 100
    publication = {"video_url": "https://www.tiktok.com/@test/video/123456", "product_anchor_checked": True}
    assert client.put(DEMO + "/jobs/" + job + "/publication", json=publication).status_code == 409


def test_model_validation_and_rank_gate(client):
    account = client.post("/accounts", json={"name": "Isolated test account"}).json()
    base = "/accounts/" + account["id"]
    assert client.get(base + "/workspace").json()["opportunities"] == []
    fixture = sample_evidence().model_dump(mode="json")
    assert client.post(base + "/evidence", json=fixture).status_code == 422
    source = fixture["candidates"][0]
    source.update(product_id="product-verified", source_label="Test report", eligible=False)
    payload = {"candidates": [source]}
    first = client.post(base + "/evidence", json=payload).json()
    assert client.post(base + "/evidence", json=payload).json() == first
    workspace = client.get(base + "/workspace").json()
    assert len(workspace["opportunities"]) == 1 and workspace["blueprints"] == []
    source["eligible"] = True
    source["evidence"][1]["id"] = source["evidence"][0]["id"]
    assert client.post(base + "/evidence", json=payload).status_code == 200
    assert client.get(base + "/workspace").json()["blueprints"] == []


def test_signing_retry_and_seller_market(client, monkeypatch):
    calls = []

    def get(url, *, params, headers, timeout, trust_env):
        calls.append((url, dict(params), headers))
        if len(calls) == 1:
            return httpx.Response(429, headers={"Retry-After": "0"})
        return httpx.Response(200, json={"code": 0, "data": {"shops": [{"id": "shop", "cipher": "test-cipher", "region": "PH"}]}})

    monkeypatch.setattr(tiktok.httpx, "get", get)
    monkeypatch.setattr(tiktok.time, "sleep", lambda _: None)
    secrets = {"app_key": "test-key", "app_secret": "test-secret", "access_token": "test-access"}
    assert client.post(DEMO + "/credentials", json=secrets).status_code == 200
    result = client.post(DEMO + "/tiktok/test").json()["Seller shop"]
    assert result["state"] == "available" and result["matching_shops"] == 1
    assert len(calls) == 2
    for url, query, headers in calls:
        assert url.endswith("/authorization/202309/shops")
        assert headers["x-tts-access-token"] == "test-access"
        assert len(query["timestamp"]) == 10 and len(query["sign"]) == 64
    workspace = client.get(DEMO + "/workspace")
    assert "shop_cipher" in workspace.json()["credentials"]
    assert not any(value in workspace.text for value in secrets.values())
    with Session() as db:
        assert all("test-" not in row.ciphertext for row in db.scalars(select(Credential)))


def test_oauth_state_is_bound_and_single_use(client, monkeypatch):
    monkeypatch.setattr(main, "APP_ORIGIN", "http://testserver")
    client.post(DEMO + "/credentials", json={"app_key": "test-key", "app_secret": "test-secret"})
    result = client.post(DEMO + "/oauth/creator", json={})
    assert result.status_code == 200
    callback = parse_qs(urlsplit(result.json()["url"]).query)["state"][0]
    monkeypatch.setattr(tiktok, "exchange", lambda credentials, role, *, code: {
        "access_token": "test-creator-access", "refresh_token": "test-refresh", "granted_scopes": ["creator.test.read"],
    })
    assert client.get("/oauth/callback", params={"code": "approved-code", "state": "invalid"}).status_code == 400
    assert client.get("/oauth/callback", params={"code": "approved-code", "state": callback}, follow_redirects=False).status_code == 303
    assert client.get("/oauth/callback", params={"code": "approved-code", "state": callback}).status_code == 400
    assert client.get(DEMO + "/workspace").json()["capabilities"][0]["name"] == "creator OAuth"


def test_commission_and_performance_reconcile(client):
    today = datetime.now(MANILA).date().isoformat()
    video = "12345678910"
    # Seed a prior creator-confirmed job directly. The test never contacts TikTok.
    with Session.begin() as db:
        blueprint = db.scalar(select(Blueprint).where(Blueprint.account_id == "sulit-live-tv").limit(1))
        db.add(Job(account_id="sulit-live-tv", blueprint_id=blueprint.id, source_image="test", status="published", publish_url="https://www.tiktok.com/@example/video/" + video))
    orders = f"order_id,product_id,video_id,report_date,currency,status,commission\no-1,p-1,{video},{today},PHP,settled,15.25\n"
    performance = f"video_id,observed_on,total_views,verified_organic_views,product_impressions,product_clicks,source_ref\n{video},{today},500,250,100,4,source report\n"
    bad_report = performance.replace(video, "987654321")
    def send(route, contents):
        return client.post(DEMO + route, files={"report": ("report.csv", contents.encode(), "text/csv")})
    assert send("/performance/import", bad_report).status_code == 422
    assert send("/orders/import", orders).json()["changed"] == 1
    assert send("/orders/import", orders).json()["changed"] == 0
    assert send("/performance/import", performance).json()["changed"] == 1
    assert send("/performance/import", performance).json()["changed"] == 0
    stats = client.get(DEMO + "/workspace").json()["performance"]
    assert stats["verified_organic_views"] == 250
    assert stats["commission_per_thousand"] == {"PHP": 61.0}


def test_password_session_is_required_when_configured(client, monkeypatch):
    monkeypatch.setattr(main, "PASSWORD", "test-local-password")
    assert client.get("/accounts").status_code == 401
    assert client.post("/session", json={"password": "wrong"}).status_code == 401
    assert client.post("/session", json={"password": "test-local-password"}).status_code == 200
    assert client.get("/accounts").status_code == 200
    assert client.delete("/session").status_code == 200
    assert client.get("/accounts").status_code == 401


def test_developer_credentials_are_checked_and_kept_apart_from_shop(client, monkeypatch):
    base = DEMO + "/developer-app"
    values = {"client_key": "example-client-key", "client_secret": "example-client-secret"}
    assert client.post(base + "/test").status_code == 409
    assert client.put(base, json=values).json() == {"configured": True}

    def post(url, *, data, timeout, trust_env):
        assert url == tiktok.DEVELOPER_TOKEN
        assert data == {**values, "grant_type": "client_credentials"}
        return httpx.Response(200, json={"token_type": "Bearer", "access_token": "private-app-token", "expires_in": 7200})

    monkeypatch.setattr(tiktok.httpx, "post", post)
    assert client.post(base + "/test").json() == {"state": "available"}
    assert client.post(DEMO + "/tiktok/test").status_code == 409
    assert client.delete(DEMO + "/credentials").status_code == 200
    workspace = client.get(DEMO + "/workspace")
    data = workspace.json()
    assert data["developer_app"]["check"]["state"] == "available"
    assert set(data["developer_app"]["credentials"]) == set(values)
    assert data["credentials"] == [] and data["capabilities"] == []
    assert all(value not in workspace.text for value in [*values.values(), "private-app-token"])
    with Session() as db:
        encrypted = db.scalars(select(Credential)).all()
        assert {row.name for row in encrypted} == set(tiktok.DEVELOPER_FIELDS)
        assert all(all(secret not in row.ciphertext for secret in values.values()) for row in encrypted)


def test_vercel_origin_requires_proxy_header_and_workspace_session(client, monkeypatch):
    frontend = "https://studio.example.test"
    gateway = {"x-studio-origin": "test-gateway-secret"}
    monkeypatch.setattr(main, "ORIGIN_SECRET", gateway["x-studio-origin"])
    monkeypatch.setattr(main, "APP_ORIGIN", frontend)
    monkeypatch.setattr(main, "PASSWORD", "test-local-password")
    monkeypatch.setattr(main, "PRODUCTION", True)

    direct = client.get(frontend + "/health")
    assert direct.status_code == 403
    assert direct.headers["cache-control"] == "no-store"
    assert client.get(frontend + "/health", headers=gateway).status_code == 200
    assert client.get(frontend + "/accounts", headers=gateway).status_code == 401

    route = frontend + "/session"
    password = {"password": "test-local-password"}
    assert client.post(route, json=password, headers={**gateway, "Origin": "https://other.example.test"}).status_code == 403
    logged_in = client.post(route, json=password, headers={**gateway, "Origin": frontend})
    assert logged_in.status_code == 200
    assert "Secure" in logged_in.headers["set-cookie"] and "HttpOnly" in logged_in.headers["set-cookie"]
    assert client.get(frontend + "/accounts", headers=gateway).status_code == 200
    assert client.get(frontend + "/accounts").status_code == 403
