import hashlib
import hmac
import time
from datetime import date
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import httpx
from fastapi import HTTPException
from sqlalchemy import select

from .config import vault
from .models import Capability, Credential, now
from .workflow import store_snapshot

SHOP = "https://open-api.tiktokglobalshop.com"
AUTH = "https://auth.tiktok-shops.com/api/v2/token"
DEVELOPER_TOKEN = "https://open.tiktokapis.com/v2/oauth/token/"
DEVELOPER_FIELDS = ("developer_client_key", "developer_client_secret")
DEVELOPER_CAPABILITY = "Developer app credentials"
RANKING = {kind: f"/analytics/202511/{kind}/bestselling" for kind in ("products", "videos", "creators", "lives")}
ACCESS_ERROR = {105001, 105002, 105005, 101000, 36009004}


def make_signature(secret, path, query, body=b""):
    parts = "".join(f"{key}{query[key]}" for key in sorted(query) if key not in {"access_token", "sign"})
    key = secret.encode()
    return hmac.new(key, key + (path + parts).encode() + body + key, hashlib.sha256).hexdigest()


def secrets(db, account_id, names=None):
    query = select(Credential).where(Credential.account_id == account_id)
    query = query.where(Credential.name.in_(names) if names is not None else Credential.name.not_in(DEVELOPER_FIELDS))
    return {row.name: vault.decrypt(row.ciphertext.encode()).decode() for row in db.scalars(query)}


def save_secret(db, account_id, name, value):
    ciphertext = vault.encrypt(value.encode()).decode()
    db.merge(Credential(account_id=account_id, name=name, ciphertext=ciphertext))


def test_developer_credentials(credentials):
    client_key, client_secret = (credentials.get(field) for field in DEVELOPER_FIELDS)
    if not client_key or not client_secret:
        raise HTTPException(409, "Save the TikTok for Developers client key and secret first.")
    try:
        reply = httpx.post(
            DEVELOPER_TOKEN,
            data={"client_key": client_key, "client_secret": client_secret, "grant_type": "client_credentials"},
            timeout=10,
            trust_env=False,
        )
        data = reply.json()
    except (httpx.RequestError, ValueError):
        return {"state": "unreachable"}
    if not isinstance(data, dict):
        return {"state": "error"}
    if reply.is_success and str(data.get("token_type", "")).lower() == "bearer" and isinstance(data.get("access_token"), str) and data["access_token"]:
        # The app token is only a credential check and is not returned or persisted.
        return {"state": "available"}
    reason = data.get("error")
    states = {"invalid_client": "invalid-credentials", "unauthorized_client": "grant-unavailable", "unsupported_grant_type": "grant-unavailable"}
    return {"state": states.get(reason, "error") if isinstance(reason, str) else "error"}


def shop_get(credentials, path, options=None):
    if not all(credentials.get(key) for key in ("app_key", "app_secret", "access_token")):
        raise HTTPException(409, "Authorize a seller or save the seller test credentials.")
    query = {**(options or {}), "app_key": credentials["app_key"]}
    headers = {"x-tts-access-token": credentials["access_token"], "Content-Type": "application/json"}
    for attempt in range(3):
        query["timestamp"] = str(int(time.time()))
        query["sign"] = make_signature(credentials["app_secret"], path, query)
        try:
            reply = httpx.get(SHOP + path, params=query, headers=headers, timeout=8, trust_env=False)
        except httpx.RequestError:
            if attempt == 2:
                return {"state": "unreachable", "http_status": None}, None
            time.sleep(0.4 * 2 ** attempt)
            continue
        if reply.status_code == 429 or reply.status_code >= 500:
            if attempt < 2:
                delay = reply.headers.get("Retry-After", "")
                if delay.isdigit() and int(delay) > 5:
                    return {"state": "rate-limited", "http_status": reply.status_code}, None
                time.sleep(max(float(delay) if delay.isdigit() else 0, 0.4 * 2 ** attempt))
                continue
        try:
            payload = reply.json()
        except ValueError:
            payload = None
        code = payload.get("code") if isinstance(payload, dict) else None
        code = int(code) if str(code).isdigit() else None
        if reply.is_success and code == 0 and isinstance(payload.get("data"), dict):
            state = "available"
        elif reply.status_code == 429:
            state = "rate-limited"
        elif reply.status_code in (401, 403) or code in ACCESS_ERROR:
            state = "unauthorized"
        elif reply.status_code == 404:
            state = "unsupported"
        else:
            state = "error"
        details = {"state": state, "http_status": reply.status_code, "api_code": code}
        return details, payload if state == "available" else None


def save_capability(db, account_id, name, details):
    row = Capability(account_id=account_id, name=name, state=details["state"], details=details, checked=now())
    db.merge(row)


def exchange(credentials, role, *, code=None):
    if not all(credentials.get(key) for key in ("app_key", "app_secret")):
        raise HTTPException(409, "Save the TikTok Shop app key and app secret.")
    query = {key: credentials[key] for key in ("app_key", "app_secret")}
    if code is not None:
        route = "get"
        query.update(auth_code=code, grant_type="authorized_code")
    else:
        route = "refresh"
        token = credentials.get("refresh_token" if role == "seller" else "creator_refresh_token")
        if not token:
            raise HTTPException(409, f"Authorize the {role} account before refreshing.")
        query.update(refresh_token=token, grant_type="refresh_token")
    try:
        reply = httpx.get(f"{AUTH}/{route}", params=query, timeout=12, trust_env=False)
        payload = reply.json()
    except (httpx.RequestError, ValueError):
        raise HTTPException(502, "TikTok Shop authorization could not be reached.") from None
    if not reply.is_success or not isinstance(payload, dict) or str(payload.get("code")) != "0":
        raise HTTPException(409, "TikTok Shop did not accept this authorization.")
    data = payload.get("data")
    expected_type = "0" if role == "seller" else "1"
    if not isinstance(data, dict) or str(data.get("user_type")) != expected_type:
        raise HTTPException(409, f"TikTok Shop did not return a {role} identity.")
    if not all(isinstance(data.get(key), str) and data[key] for key in ("access_token", "refresh_token")):
        raise HTTPException(502, "TikTok Shop returned an incomplete token response.")
    return data


def persist_tokens(db, account_id, role, data):
    prefix = "" if role == "seller" else "creator_"
    for field in ("access_token", "refresh_token", "open_id", "access_token_expire_in", "refresh_token_expire_in"):
        if data.get(field) is not None:
            save_secret(db, account_id, prefix + field, str(data[field]))
    scopes = data.get("granted_scopes")
    safe_scopes = [scope for scope in scopes if isinstance(scope, str)] if isinstance(scopes, list) else []
    save_capability(db, account_id, f"{role} OAuth", {"state": "available", "scopes": safe_scopes, "expires": data.get("access_token_expire_in")})


def authorization_url(role, app_key, seller_url, state):
    if role == "creator":
        return "https://shop.tiktok.com/alliance/creator/auth?" + urlencode({"app_key": app_key, "state": state})
    selected = urlsplit(seller_url)
    host = selected.hostname or ""
    pairs = dict(parse_qsl(selected.query))
    if (
        selected.scheme != "https" or selected.netloc != host or selected.path != "/open/authorize"
        or (host != "services.tiktokshop.com" and not (host.startswith("services.") and host.endswith(".tiktokshop.com")))
        or not pairs.get("service_id")
    ):
        raise HTTPException(422, "Enter the seller authorization link copied from TikTok Shop Partner Center.")
    return urlunsplit(("https", host, "/open/authorize", urlencode({**pairs, "state": state}), ""))


def sync_shop(db, account_id, region, day: date | None, slot: str | None):
    credentials = secrets(db, account_id)
    expires = credentials.get("access_token_expire_in", "")
    if expires.isdigit() and int(expires) <= time.time() + 300:
        data = exchange(credentials, "seller")
        persist_tokens(db, account_id, "seller", data)
        db.flush()
        credentials = secrets(db, account_id)
    if day is None:
        result, response = shop_get(credentials, "/authorization/202309/shops")
        if response:
            shops = response["data"].get("shops", [])
            matches = [
                shop for shop in shops if isinstance(shop, dict) and shop.get("region") == region
                and (not credentials.get("shop_id") or str(shop.get("id")) == credentials["shop_id"])
                and (not credentials.get("shop_cipher") or shop.get("cipher") == credentials["shop_cipher"])
            ] if isinstance(shops, list) else []
            result["matching_shops"] = len(matches)
            result["state"] = "available" if matches else "no-market-match"
            if len(matches) == 1 and matches[0].get("cipher"):
                save_secret(db, account_id, "shop_cipher", matches[0]["cipher"])
        save_capability(db, account_id, "Seller shop", result)
        return {"Seller shop": result}
    if not credentials.get("shop_cipher"):
        raise HTTPException(409, "Test the seller connection or enter the authorized shop cipher.")
    outcomes = {}
    for kind, path in RANKING.items():
        result, payload = shop_get(credentials, path, {"shop_cipher": credentials["shop_cipher"], "date": day.isoformat(), "time_slot": slot, "currency": "LOCAL"})
        name = f"Bestselling {kind}"
        details = {**result, "period": slot, "date": day.isoformat()}
        if payload:
            snapshot, _ = store_snapshot(db, account_id, "tiktok-shop", {"path": path, "date": day.isoformat(), "period": slot, "response": payload})
            details["snapshot_id"] = snapshot.id
        save_capability(db, account_id, name, details)
        outcomes[name] = details
    return outcomes
