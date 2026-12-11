import asyncio
import csv
import hmac
import io
import logging
import re
import secrets as random
from contextlib import asynccontextmanager, suppress
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from typing import Annotated, Literal
from urllib.parse import urlsplit

import httpx
from cryptography.fernet import InvalidToken
from fastapi import Depends, FastAPI, File, HTTPException, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from PIL import Image, ImageOps, UnidentifiedImageError
from pydantic import BaseModel
from sqlalchemy import delete, func, select, text, update

from . import tiktok
from .config import APP_ORIGIN, ASSETS, ORIGIN_SECRET, PASSWORD, PRODUCTION, REDIS_URL, Session, engine, vault
from .fixtures import sample_evidence
from .models import Account, Activity, Base, Blueprint, Capability, Credential, Job, Opportunity, Order, ProductAsset, Snapshot, now, uid
from .performance import import_performance, parse_performance, summaries
from .schemas import AccountInput, BlueprintEdit, CredentialInput, DeveloperCredentialInput, EvidenceImport, ManualPublication, Preferences, ProviderInput, Schedule
from .worker import tick
from .workflow import MANILA, day_start, latest_research, lock_account, queue_approved, record, research_now, run_research, validate_blueprint

log = logging.getLogger(__name__)
COOKIE = "tok_studio"
SESSION_TTL = 43200
ROLES = Literal["seller", "creator"]
PROVIDERS = Literal["llm", "vision", "image", "video", "tts"]


async def local_worker():
    while True:
        try:
            await asyncio.to_thread(tick)
        except Exception:
            log.exception("Local workflow tick failed")
        await asyncio.sleep(2)


@asynccontextmanager
async def lifespan(_app):
    if engine.dialect.name == "sqlite":
        Base.metadata.create_all(engine)
    with Session.begin() as db:
        if not db.get(Account, "sulit-live-tv"):
            account = Account(id="sulit-live-tv", name="Sulit Live TV", preferences=Preferences().model_dump())
            db.add(account)
            db.flush()
            record(db, account.id, "Workspace", "Workspace created for Sulit Live TV.")
            if not PRODUCTION:
                run_research(db, account, sample_evidence(), "fixture")
    worker = asyncio.create_task(local_worker()) if not REDIS_URL else None
    try:
        yield
    finally:
        if worker:
            worker.cancel()
            with suppress(asyncio.CancelledError):
                await worker


app = FastAPI(title="AI-Tomatic Tok", version="1.0", lifespan=lifespan)


def valid_session(request):
    if not PASSWORD:
        return True
    try:
        cookie = request.cookies.get(COOKIE, "")
        return vault.decrypt(cookie.encode(), ttl=SESSION_TTL).startswith(b"studio:")
    except InvalidToken:
        return False


def authorize(request: Request):
    if not valid_session(request):
        raise HTTPException(401, "Sign in to the workspace.")


@app.middleware("http")
async def request_policy(request, call_next):
    if ORIGIN_SECRET and not hmac.compare_digest(request.headers.get("x-studio-origin", "").encode(), ORIGIN_SECRET.encode()):
        return JSONResponse({"detail": "API origin access is restricted."}, status_code=403, headers={"Cache-Control": "no-store"})
    if request.method not in {"GET", "HEAD", "OPTIONS"}:
        origin = request.headers.get("origin")
        if APP_ORIGIN:
            allowed = not origin or origin == APP_ORIGIN
        else:
            parsed = urlsplit(origin or "")
            allowed = not origin or parsed.hostname in {"localhost", "127.0.0.1", "::1"}
        if not allowed or request.headers.get("sec-fetch-site") == "cross-site":
            return JSONResponse({"detail": "Request origin is not authorized."}, status_code=403)
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(RequestValidationError)
async def validation_error(_request, exc):
    field = ".".join(str(part) for part in exc.errors()[0]["loc"][1:])
    return JSONResponse({"detail": f"Check the value for {field or 'the selected input'}."}, status_code=422)


class Login(BaseModel):
    password: str


@app.get("/health")
def health():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return {"status": "ok", "database": engine.dialect.name, "worker": "celery" if REDIS_URL else "local"}


@app.get("/session")
def session_status(request: Request):
    return {"authenticated": valid_session(request), "password_required": bool(PASSWORD)}


@app.post("/session")
def login(data: Login):
    if not hmac.compare_digest(data.password.encode(), PASSWORD.encode()):
        raise HTTPException(401, "The workspace password is incorrect.")
    response = JSONResponse({"authenticated": True})
    response.set_cookie(COOKIE, vault.encrypt(f"studio:{random.token_hex(24)}".encode()).decode(), httponly=True, secure=PRODUCTION, samesite="lax", max_age=SESSION_TTL)
    return response


@app.delete("/session")
def logout():
    response = JSONResponse({"authenticated": False})
    response.delete_cookie(COOKIE)
    return response


Auth = Depends(authorize)


def serialize(row):
    return {field.key: getattr(row, field.key) for field in row.__table__.columns}


def account_or_404(db, account_id):
    account = db.get(Account, account_id)
    if not account:
        raise HTTPException(404, "Account not found.")
    return account


def owned(db, model, key, account_id):
    row = db.get(model, key)
    if not row or row.account_id != account_id:
        raise HTTPException(404, "Item not found.")
    return row


@app.get("/accounts", dependencies=[Auth])
def accounts():
    with Session() as db:
        return [serialize(row) for row in db.scalars(select(Account).order_by(Account.created, Account.id))]


@app.post("/accounts", status_code=201, dependencies=[Auth])
def create_account(data: AccountInput):
    with Session.begin() as db:
        account = Account(**data.model_dump(mode="json"), preferences=Preferences().model_dump())
        db.add(account)
        db.flush()
        record(db, account.id, "Workspace", "Account created.")
        return serialize(account)


@app.patch("/accounts/{account_id}", dependencies=[Auth])
def edit_account(account_id: str, data: AccountInput):
    with Session.begin() as db:
        account = account_or_404(db, account_id)
        lock_account(db, account_id)
        if account.market != data.market:
            db.execute(delete(Capability).where(Capability.account_id == account_id, Capability.name.not_like("% OAuth"), Capability.name != tiktok.DEVELOPER_CAPABILITY))
            db.execute(delete(Credential).where(Credential.account_id == account_id, Credential.name.in_(["shop_id", "shop_cipher"])))
        for key, value in data.model_dump(mode="json").items():
            setattr(account, key, value)
        record(db, account_id, "Workspace", "Account settings updated.")
        return serialize(account)


@app.put("/accounts/{account_id}/preferences", dependencies=[Auth])
def save_preferences(account_id: str, data: Preferences):
    with Session.begin() as db:
        lock_account(db, account_id)
        account = account_or_404(db, account_id)
        account.preferences = {**account.preferences, **data.model_dump()}
        record(db, account_id, "Automation", "Updated daily targets and ranking configuration.")
        return account.preferences


@app.get("/accounts/{account_id}/workspace", dependencies=[Auth])
def workspace(account_id: str, source: Literal["fixture", "operator-import"] | None = None):
    with Session() as db:
        account = account_or_404(db, account_id)
        report = latest_research(db, account_id, source or "operator-import")
        if not report and not source and not PRODUCTION:
            report = latest_research(db, account_id, "fixture")
        opportunities = []
        blueprints = []
        if report:
            opportunities = list(db.scalars(select(Opportunity).where(Opportunity.snapshot_id == report.id).order_by(Opportunity.score.desc(), Opportunity.external_id)))
            blueprints = list(db.scalars(select(Blueprint).join(Opportunity).where(Opportunity.snapshot_id == report.id).order_by(Opportunity.score.desc(), Blueprint.variant)))
        jobs = list(db.scalars(select(Job).where(Job.account_id == account_id).order_by(Job.created.desc(), Job.id.desc()).limit(150)))
        blueprints_by_id = {row.id: row for row in blueprints}
        for row in db.scalars(select(Blueprint).where(Blueprint.id.in_({job.blueprint_id for job in jobs} - blueprints_by_id.keys()))):
            blueprints_by_id[row.id] = row
        job_rows = [
            {**{key: value for key, value in serialize(job).items() if key not in {"filename", "attempt", "source_image"}},
             "title": blueprints_by_id[job.blueprint_id].data["title"],
             "blueprint": blueprints_by_id[job.blueprint_id].data,
             "has_video": bool(job.filename)}
            for job in jobs
        ]
        activities = db.scalars(select(Activity).where(Activity.account_id == account_id).order_by(Activity.id.desc()).limit(60))
        orders = db.scalars(select(Order).where(Order.account_id == account_id).order_by(Order.report_date.desc())).all()
        capabilities = db.scalars(select(Capability).where(Capability.account_id == account_id, Capability.name != tiktok.DEVELOPER_CAPABILITY).order_by(Capability.name))
        credential_names = db.scalars(select(Credential.name).where(Credential.account_id == account_id, Credential.name.in_(CredentialInput.model_fields))).all()
        app_names = db.scalars(select(Credential.name).where(Credential.account_id == account_id, Credential.name.in_(tiktok.DEVELOPER_FIELDS))).all()
        app_status = db.get(Capability, (account_id, tiktok.DEVELOPER_CAPABILITY))
        snapshots = db.scalars(select(Snapshot).where(Snapshot.account_id == account_id, Snapshot.source == "tiktok-shop").order_by(Snapshot.created.desc()).limit(48))
        assets = db.scalars(select(ProductAsset.product_id).where(ProductAsset.account_id == account_id)).all()
        job_counts = dict(db.execute(select(Job.status, func.count()).where(Job.account_id == account_id).group_by(Job.status)).all())
        today_count = db.scalar(select(func.count()).select_from(Job).where(Job.account_id == account_id, Job.created >= day_start(), Job.filename.is_not(None), Job.status != "cancelled"))
        return {
            "account": serialize(account), "source": report.source if report else None, "report_at": report.created if report else None,
            "opportunities": [serialize(row) for row in opportunities], "blueprints": [serialize(row) for row in blueprints],
            "jobs": job_rows, "activity": [serialize(row) for row in activities], "orders": [serialize(row) for row in orders],
            "capabilities": [serialize(row) for row in capabilities], "credentials": list(credential_names), "assets": list(assets),
            "developer_app": {"credentials": [name.removeprefix("developer_") for name in app_names], "check": serialize(app_status) if app_status else None},
            "snapshots": [{"id": row.id, "created": row.created, "path": row.payload["path"], "period": row.payload["period"]} for row in snapshots],
            "performance": summaries(db, account_id),
            "metrics": {
                "generated_today": today_count,
                "queued": sum(job_counts.get(entry, 0) for entry in ("queued", "rendering", "paused")),
                "ready": job_counts.get("ready", 0) + job_counts.get("scheduled", 0),
                "published": job_counts.get("published", 0),
                "failed": job_counts.get("failed", 0),
            },
        }


@app.post("/accounts/{account_id}/credentials", dependencies=[Auth])
def credentials(account_id: str, data: CredentialInput):
    with Session.begin() as db:
        account_or_404(db, account_id)
        lock_account(db, account_id)
        values = {key: value.strip() for key, value in data.model_dump().items() if value.strip()}
        for key, value in values.items():
            tiktok.save_secret(db, account_id, key, value)
        if values:
            db.execute(delete(Capability).where(Capability.account_id == account_id, Capability.name != tiktok.DEVELOPER_CAPABILITY))
            if "access_token" in values:
                db.execute(delete(Credential).where(Credential.account_id == account_id, Credential.name == "access_token_expire_in"))
        record(db, account_id, "TikTok Shop", "Updated encrypted developer credentials.")
        return {"saved": list(values)}


@app.delete("/accounts/{account_id}/credentials", dependencies=[Auth])
def disconnect(account_id: str):
    with Session.begin() as db:
        account_or_404(db, account_id)
        lock_account(db, account_id)
        db.execute(delete(Credential).where(Credential.account_id == account_id, Credential.name.not_in(tiktok.DEVELOPER_FIELDS)))
        db.execute(delete(Capability).where(Capability.account_id == account_id, Capability.name != tiktok.DEVELOPER_CAPABILITY))
        record(db, account_id, "TikTok Shop", "Removed local TikTok authorization.")
        return {"disconnected": True}


@app.put("/accounts/{account_id}/developer-app", dependencies=[Auth])
def save_developer_app(account_id: str, data: DeveloperCredentialInput):
    with Session.begin() as db:
        lock_account(db, account_id)
        account_or_404(db, account_id)
        current = tiktok.secrets(db, account_id, tiktok.DEVELOPER_FIELDS)
        values = {"developer_" + key: value.strip() for key, value in data.model_dump().items() if value.strip()}
        updated = {**current, **values}
        if not all(updated.get(field) for field in tiktok.DEVELOPER_FIELDS):
            raise HTTPException(422, "Enter both the TikTok client key and client secret.")
        if values.get("developer_client_key", current.get("developer_client_key")) != current.get("developer_client_key") and "developer_client_secret" not in values:
            raise HTTPException(422, "Enter the secret that belongs to the new client key.")
        if updated != current:
            for name, value in values.items():
                tiktok.save_secret(db, account_id, name, value)
            db.execute(delete(Capability).where(Capability.account_id == account_id, Capability.name == tiktok.DEVELOPER_CAPABILITY))
            record(db, account_id, "TikTok for Developers", "Saved encrypted client credentials.")
        return {"configured": True}


@app.post("/accounts/{account_id}/developer-app/test", dependencies=[Auth])
def check_developer_app(account_id: str):
    with Session() as db:
        account_or_404(db, account_id)
        saved = tiktok.secrets(db, account_id, tiktok.DEVELOPER_FIELDS)
    result = tiktok.test_developer_credentials(saved)
    with Session.begin() as db:
        lock_account(db, account_id)
        if saved != tiktok.secrets(db, account_id, tiktok.DEVELOPER_FIELDS):
            raise HTTPException(409, "Credentials changed during the check. Test the new pair.")
        tiktok.save_capability(db, account_id, tiktok.DEVELOPER_CAPABILITY, result)
        record(db, account_id, "TikTok for Developers", "TikTok accepted the app credentials." if result["state"] == "available" else "TikTok app credential check ended with " + result["state"] + ".")
    return result


class OAuthStart(BaseModel):
    seller_link: str = ""


@app.post("/accounts/{account_id}/oauth/{role}", dependencies=[Auth])
def oauth_start(account_id: str, role: ROLES, data: OAuthStart):
    with Session.begin() as db:
        account_or_404(db, account_id)
        if not APP_ORIGIN:
            raise HTTPException(409, "Configure APP_ORIGIN and register /api/oauth/callback as the TikTok Shop redirect.")
        credentials = tiktok.secrets(db, account_id)
        if not credentials.get("app_key") or not credentials.get("app_secret"):
            raise HTTPException(409, "Save the TikTok Shop app key and app secret.")
        nonce = random.token_urlsafe(30)
        url = tiktok.authorization_url(role, credentials["app_key"], data.seller_link, nonce)
        tiktok.save_secret(db, account_id, "oauth_state", nonce)
        session = vault.encrypt(f"{account_id}:{role}:{nonce}".encode()).decode()
        response = JSONResponse({"url": url})
        response.set_cookie("tok_oauth", session, httponly=True, secure=APP_ORIGIN.startswith("https://"), max_age=600, samesite="lax")
        return response


@app.get("/oauth/callback", dependencies=[Auth])
def oauth_callback(request: Request, state: str = "", code: str = ""):
    try:
        account_id, role, nonce = vault.decrypt(request.cookies.get("tok_oauth", "").encode(), ttl=600).decode().split(":")
    except (InvalidToken, ValueError):
        raise HTTPException(400, "Start authorization again from Settings.") from None
    if not hmac.compare_digest(nonce.encode(), state.encode()) or not code or role not in {"seller", "creator"}:
        raise HTTPException(400, "TikTok Shop authorization was declined or expired.")
    with Session.begin() as db:
        lock_account(db, account_id)
        credentials = tiktok.secrets(db, account_id)
        if credentials.get("oauth_state") != nonce:
            raise HTTPException(400, "Authorization state was already used or replaced.")
        db.execute(delete(Credential).where(Credential.account_id == account_id, Credential.name == "oauth_state"))
    result = tiktok.exchange(credentials, role, code=code)
    with Session.begin() as db:
        tiktok.persist_tokens(db, account_id, role, result)
        record(db, account_id, "TikTok Shop", f"Received {role} OAuth authorization.")
    response = RedirectResponse(f"{APP_ORIGIN}/?page=settings", status_code=303)
    response.delete_cookie("tok_oauth")
    return response


@app.post("/accounts/{account_id}/oauth/{role}/refresh", dependencies=[Auth])
def oauth_refresh(account_id: str, role: ROLES):
    with Session.begin() as db:
        lock_account(db, account_id)
        account_or_404(db, account_id)
        data = tiktok.exchange(tiktok.secrets(db, account_id), role)
        tiktok.persist_tokens(db, account_id, role, data)
        record(db, account_id, "TikTok Shop", f"Refreshed {role} authorization.")
        return {"refreshed": True}


class RankingRequest(BaseModel):
    date: date
    period: Literal["1D", "7D", "30D"] = "7D"


@app.post("/accounts/{account_id}/tiktok/test", dependencies=[Auth])
def test_shop(account_id: str):
    with Session.begin() as db:
        lock_account(db, account_id)
        account = account_or_404(db, account_id)
        results = tiktok.sync_shop(db, account_id, account.market, None, None)
        record(db, account_id, "TikTok Shop", "Tested the configured seller account and market.")
        return results


@app.post("/accounts/{account_id}/tiktok/rankings", dependencies=[Auth])
def tiktok_ranking(account_id: str, data: RankingRequest):
    if data.date >= datetime.now(MANILA).date():
        raise HTTPException(422, "Choose a completed market day.")
    with Session.begin() as db:
        lock_account(db, account_id)
        account = account_or_404(db, account_id)
        results = tiktok.sync_shop(db, account_id, account.market, data.date, data.period)
        record(db, account_id, "TikTok Shop", f"Checked four bestseller feeds for {data.date} ({data.period}).")
        return results


@app.get("/accounts/{account_id}/snapshots/{snapshot_id}", dependencies=[Auth])
def raw_snapshot(account_id: str, snapshot_id: str):
    with Session() as db:
        return owned(db, Snapshot, snapshot_id, account_id).payload


@app.put("/accounts/{account_id}/providers/{provider}", dependencies=[Auth])
def save_provider(account_id: str, provider: PROVIDERS, data: ProviderInput):
    if data.url.username or data.url.password or data.url.query or data.url.fragment:
        raise HTTPException(422, "Enter an HTTP endpoint without credentials, a query string or fragment.")
    with Session.begin() as db:
        lock_account(db, account_id)
        account = account_or_404(db, account_id)
        values = {**account.preferences.get("providers", {}), provider: data.model_dump(mode="json")}
        account.preferences = {**account.preferences, "providers": values}
        record(db, account_id, "Providers", f"Saved {provider} endpoint settings.")
        return values[provider]


@app.post("/accounts/{account_id}/providers/{provider}/test", dependencies=[Auth])
def test_provider(account_id: str, provider: PROVIDERS):
    with Session() as db:
        candidate = account_or_404(db, account_id).preferences.get("providers", {}).get(provider)
    if not candidate:
        raise HTTPException(409, "Save the provider endpoint first.")
    url = candidate["url"].rstrip("/")
    try:
        result = httpx.get(url + ("/api/tags" if provider in {"llm", "vision"} else ""), timeout=6, trust_env=False)
        if not result.is_success:
            raise HTTPException(502, f"The provider responded with HTTP {result.status_code}.")
        if provider not in {"llm", "vision"}:
            return {"reachable": True, "models": [], "generation_verified": False}
        models = result.json()["models"]
        if not isinstance(models, list):
            raise ValueError
        names = [row.get("name") for row in models if isinstance(row, dict) and isinstance(row.get("name"), str)]
        return {"reachable": True, "models": names}
    except (httpx.RequestError, ValueError, KeyError, TypeError):
        raise HTTPException(502, "The provider did not return the expected response.") from None


@app.post("/accounts/{account_id}/research", dependencies=[Auth])
def run(account_id: str, source: Literal["workspace", "fixture"] = "workspace"):
    with Session.begin() as db:
        account = account_or_404(db, account_id)
        if source == "fixture":
            if PRODUCTION or account_id != "sulit-live-tv":
                raise HTTPException(409, "Development fixtures are available in the local sample workspace.")
            report = run_research(db, account, sample_evidence(), "fixture")
        else:
            if PRODUCTION and not latest_research(db, account_id, "operator-import"):
                raise HTTPException(409, "Import documented market evidence first.")
            report = research_now(db, account)
        return {"snapshot": report}


@app.post("/accounts/{account_id}/evidence", dependencies=[Auth])
def evidence(account_id: str, data: EvidenceImport):
    if any(item.product_id.startswith("demo-") or item.source_label.lower() == "development fixture" for item in data.candidates):
        raise HTTPException(422, "Use account evidence for this import. Development fixtures have a dedicated workflow.")
    with Session.begin() as db:
        account = account_or_404(db, account_id)
        return {"snapshot": run_research(db, account, data, "operator-import")}


@app.post("/accounts/{account_id}/opportunities/{opportunity_id}/image", dependencies=[Auth])
def product_image(account_id: str, opportunity_id: str, image: Annotated[UploadFile, File()]):
    content = image.file.read(10_000_001)
    if len(content) > 10_000_000:
        raise HTTPException(413, "Upload an image under 10 MB.")
    new_path = ASSETS / f"{uid()}.jpg"
    try:
        with Image.open(io.BytesIO(content), formats=["JPEG", "PNG", "WEBP"]) as original:
            if min(original.size) < 320 or max(original.size) > 6000 or original.width * original.height > 25_000_000:
                raise ValueError
            normalized = ImageOps.exif_transpose(original).convert("RGB")
            normalized.thumbnail((1600, 2300))
            normalized.save(new_path, "JPEG", quality=94)
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        new_path.unlink(missing_ok=True)
        raise HTTPException(422, "Use a JPEG, PNG or WebP image at least 320 pixels on each side.") from None
    try:
        with Session.begin() as db:
            lock_account(db, account_id)
            opportunity = owned(db, Opportunity, opportunity_id, account_id)
            asset = db.scalar(select(ProductAsset).where(ProductAsset.account_id == account_id, ProductAsset.product_id == opportunity.external_id))
            if asset:
                asset.filename = new_path.name
            else:
                db.add(ProductAsset(account_id=account_id, product_id=opportunity.external_id, filename=new_path.name))
            record(db, account_id, "Production", f"Saved a source image for {opportunity.data['title']}.")
    except Exception:
        new_path.unlink(missing_ok=True)
        raise
    return {"saved": True}


@app.patch("/accounts/{account_id}/blueprints/{blueprint_id}", dependencies=[Auth])
def edit_blueprint(account_id: str, blueprint_id: str, data: BlueprintEdit):
    with Session.begin() as db:
        lock_account(db, account_id)
        blueprint = owned(db, Blueprint, blueprint_id, account_id)
        if db.scalar(select(Job.id).where(Job.blueprint_id == blueprint_id, Job.status == "published")):
            raise HTTPException(409, "This caption is already attached to a confirmed publication.")
        blueprint.data = {**blueprint.data, "caption": data.caption}
        return serialize(blueprint)


@app.post("/accounts/{account_id}/blueprints/{blueprint_id}/{action}", dependencies=[Auth])
def blueprint_action(account_id: str, blueprint_id: str, action: Literal["approve", "reject", "render"]):
    with Session.begin() as db:
        lock_account(db, account_id)
        account = account_or_404(db, account_id)
        blueprint = owned(db, Blueprint, blueprint_id, account_id)
        if action == "render":
            if blueprint.status != "approved":
                raise HTTPException(409, "Approve the evidence and blueprint before rendering.")
            jobs, blocked = queue_approved(db, account, only=blueprint.id)
            if not jobs:
                raise HTTPException(409, blocked[0] if blocked else "This blueprint already has a production job.")
            return {"jobs": jobs}
        if db.scalar(select(Job.id).where(Job.blueprint_id == blueprint.id)):
            raise HTTPException(409, "Use the production job controls for a blueprint already in the queue.")
        if action == "approve":
            validate_blueprint(db, account, blueprint)
        blueprint.status = "approved" if action == "approve" else "rejected"
        record(db, account_id, "Blueprints", f"{blueprint.status.title()} {blueprint.data['title']}.")
        return serialize(blueprint)


@app.post("/accounts/{account_id}/generate", dependencies=[Auth])
def generate(account_id: str):
    with Session.begin() as db:
        jobs, blocked = queue_approved(db, account_or_404(db, account_id))
        return {"jobs": jobs, "blocked": blocked}


@app.post("/accounts/{account_id}/automation/{action}", dependencies=[Auth])
def automation(account_id: str, action: Literal["start", "pause", "resume", "stop"]):
    with Session.begin() as db:
        lock_account(db, account_id)
        account = account_or_404(db, account_id)
        if action == "start":
            if PRODUCTION and not latest_research(db, account_id, "operator-import"):
                raise HTTPException(409, "Import documented market evidence before starting Autopilot.")
            research_now(db, account)
            account.last_run_day = datetime.now(MANILA).date().isoformat()
        account.autopilot = {"start": "running", "resume": "running", "pause": "paused", "stop": "stopped"}[action]
        record(db, account_id, "Automation", f"Autopilot {account.autopilot}.")
        return {"status": account.autopilot}


@app.post("/accounts/{account_id}/jobs/{job_id}/{action}", dependencies=[Auth])
def job_action(account_id: str, job_id: str, action: Literal["pause", "resume", "retry", "cancel"]):
    with Session.begin() as db:
        job = owned(db, Job, job_id, account_id)
        from_states = {"pause": {"queued"}, "resume": {"paused"}, "retry": {"failed"}, "cancel": {"queued", "paused", "ready", "scheduled"}}
        to_state = {"pause": "paused", "resume": "queued", "retry": "queued", "cancel": "cancelled"}
        if job.status not in from_states[action] or (action == "retry" and job.attempts >= 3):
            raise HTTPException(409, "This action is unavailable for the current job status.")
        condition = update(Job).where(Job.id == job_id, Job.status == job.status).values(status=to_state[action], updated=now())
        if not db.execute(condition).rowcount:
            raise HTTPException(409, "The job changed. Refresh and try again.")
        record(db, account_id, "Production", f"{action.title()} requested for production job.")
        return {"status": to_state[action]}


@app.put("/accounts/{account_id}/jobs/{job_id}/schedule", dependencies=[Auth])
def schedule(account_id: str, job_id: str, data: Schedule):
    if data.at.utcoffset() is None or data.at <= datetime.now(timezone.utc):
        raise HTTPException(422, "Choose a future publishing reminder with a timezone.")
    with Session.begin() as db:
        lock_account(db, account_id)
        job = owned(db, Job, job_id, account_id)
        if job.status not in {"ready", "scheduled"}:
            raise HTTPException(409, "Wait for the video to pass technical QA.")
        job.scheduled_at = data.at.astimezone(timezone.utc).isoformat(timespec="seconds")
        job.status = "scheduled"
        record(db, account_id, "Publishing", "Saved a manual publishing time.")
        return {"status": job.status}


@app.put("/accounts/{account_id}/jobs/{job_id}/publication", dependencies=[Auth])
def confirm_publication(account_id: str, job_id: str, data: ManualPublication):
    url = urlsplit(str(data.video_url))
    if url.scheme != "https" or url.hostname not in {"tiktok.com", "www.tiktok.com"} or not re.fullmatch(r"/@[\w.]+/video/\d+", url.path):
        raise HTTPException(422, "Enter the full TikTok video URL from the published account.")
    with Session.begin() as db:
        lock_account(db, account_id)
        account = account_or_404(db, account_id)
        job = owned(db, Job, job_id, account_id)
        blueprint = db.get(Blueprint, job.blueprint_id)
        if blueprint.data["source"] == "fixture" or job.status not in {"ready", "scheduled"}:
            raise HTTPException(409, "Confirm publications only for ready videos backed by account evidence.")
        if not account.username or f"@{account.username.lstrip('@').lower()}" != url.path.split("/")[1].lower():
            raise HTTPException(409, "Set the account username and provide a video from that account.")
        canonical = f"https://www.tiktok.com{url.path}"
        if db.scalar(select(Job.id).where(Job.account_id == account_id, Job.publish_url == canonical)):
            raise HTTPException(409, "This TikTok video has already been confirmed.")
        job.status = "published"
        job.publish_url = canonical
        job.published_at = now()
        record(db, account_id, "Publishing", "Creator confirmed the TikTok video and product anchor.")
        return {"status": job.status, "url": job.publish_url}


@app.get("/accounts/{account_id}/jobs/{job_id}/media", dependencies=[Auth])
def media(account_id: str, job_id: str, download: bool = False, poster: bool = False):
    with Session() as db:
        job = owned(db, Job, job_id, account_id)
        if job.filename:
            path = ASSETS / job.filename
            if poster:
                path = path.with_suffix(".jpg")
            if path.is_file():
                return FileResponse(path, media_type="image/jpeg" if poster else "video/mp4", filename="ai-tomatic-tok.mp4" if download and not poster else None)
        raise HTTPException(404, "The video is not available yet.")


@app.post("/accounts/{account_id}/orders/import", dependencies=[Auth])
def import_orders(account_id: str, report: Annotated[UploadFile, File()]):
    file = report.file.read(2_000_001)
    if len(file) > 2_000_000:
        raise HTTPException(413, "Use a CSV report under 2 MB.")
    rows = []
    try:
        reader = csv.DictReader(io.StringIO(file.decode("utf-8-sig")))
        required = {"order_id", "product_id", "video_id", "report_date", "currency", "status", "commission"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError
        for row in reader:
            status = row["status"].strip().lower()
            currency = row["currency"].strip().upper()
            amount = Decimal(row["commission"]) * 100
            identifiers = [row[key].strip() for key in ("order_id", "product_id", "video_id")]
            if status not in {"pending", "settled", "cancelled", "refunded", "estimated"} or currency not in {"USD", "PHP"}:
                raise ValueError
            if not amount.is_finite() or abs(amount) > 2_000_000_000 or amount != amount.to_integral_value():
                raise ValueError
            if not identifiers[0] or not identifiers[1] or max(map(len, identifiers)) > 100:
                raise ValueError
            rows.append((identifiers, status, currency, int(amount), date.fromisoformat(row["report_date"]).isoformat()))
        if not rows:
            raise ValueError
    except (ValueError, InvalidOperation, UnicodeError, AttributeError, TypeError):
        raise HTTPException(422, "Check the report headers, ISO dates, currencies, statuses and two-decimal commission values.") from None
    with Session.begin() as db:
        lock_account(db, account_id)
        account_or_404(db, account_id)
        changes = 0
        for ids, status, currency, amount, day in rows:
            current = db.scalar(select(Order).where(Order.account_id == account_id, Order.order_id == ids[0], Order.product_id == ids[1]))
            if current and current.report_date > day:
                continue
            values = dict(video_id=ids[2], report_date=day, currency=currency, status=status, commission_minor=amount)
            if current:
                if all(getattr(current, key) == value for key, value in values.items()):
                    continue
                for key, value in values.items():
                    setattr(current, key, value)
            else:
                db.add(Order(account_id=account_id, order_id=ids[0], product_id=ids[1], **values))
            changes += 1
        record(db, account_id, "Commissions", f"Reconciled {changes} of {len(rows)} imported order rows.")
        return {"rows": len(rows), "changed": changes}


@app.post("/accounts/{account_id}/performance/import", dependencies=[Auth])
def import_analytics(account_id: str, report: Annotated[UploadFile, File()]):
    rows = parse_performance(report.file)
    with Session.begin() as db:
        lock_account(db, account_id)
        account_or_404(db, account_id)
        changes = import_performance(db, account_id, rows)
        record(db, account_id, "Analytics", f"Reconciled {changes} of {len(rows)} imported performance rows.")
        return {"rows": len(rows), "changed": changes}
