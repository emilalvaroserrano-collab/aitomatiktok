import hashlib
import json
from datetime import datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

from fastapi import HTTPException
from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from .config import ASSETS, PRODUCTION
from .fixtures import sample_evidence
from .models import Account, Activity, Blueprint, Job, Opportunity, ProductAsset, Snapshot, now
from .schemas import EvidenceImport, Preferences

MANILA = ZoneInfo("Asia/Manila")
OPEN_STATES = {"queued", "rendering", "ready", "scheduled", "paused"}
STAGES = (
    ("Market intelligence", "Collected product topics and audience problems."),
    ("Viral intelligence", "Read reference observations and kept traffic attribution explicit."),
    ("Combined ranking", "Calculated weighted opportunity scores and evidence confidence."),
    ("Product matching", "Checked reported eligibility, stock and reference coverage."),
    ("Creative direction", "Prepared original slideshow angles from observed patterns."),
    ("Blueprints", "Saved timestamped scenes, captions and source identifiers."),
    ("Evidence gate", "Sent eligible blueprints to creator review."),
)


def record(db, account_id, stage, message, level="info"):
    db.add(Activity(account_id=account_id, stage=stage, message=message, level=level))


def lock_account(db, account_id):
    # A row write obtains a transaction lock on both PostgreSQL and SQLite.
    db.execute(update(Account).where(Account.id == account_id).values(autopilot=Account.autopilot))


def digest(payload):
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def store_snapshot(db, account_id, source, payload):
    fingerprint = digest(payload)
    existing = db.scalar(select(Snapshot).where(Snapshot.account_id == account_id, Snapshot.source == source, Snapshot.fingerprint == fingerprint))
    if existing:
        return existing, False
    row = Snapshot(account_id=account_id, source=source, fingerprint=fingerprint, payload=payload)
    db.add(row)
    db.flush()
    return row, True


def evidence_score(candidate, weights):
    current = datetime.now(timezone.utc)
    fresh = {item.id for item in candidate.evidence if current - timedelta(days=30) <= item.observed_at <= current + timedelta(minutes=5)}
    creators = {item.creator for item in candidate.evidence if item.id in fresh and item.creator}
    components = {key: getattr(candidate, key) for key in weights}
    coverage = sum(weight for key, weight in weights.items() if components[key] is not None)
    score = sum(weight * (components[key] or 0) / 100 for key, weight in weights.items())
    confidence = coverage * min(len(fresh) / 2, 1) * (1 if len(creators) >= 2 else 0.7)
    return round(score, 1), round(confidence, 1), {"components": components, "weights": weights, "distinct_sources": len(fresh), "distinct_creators": len(creators)}


def make_blueprint(candidate, snapshot, variant):
    title = candidate.title
    if variant == 0:
        lines = [candidate.problem, title, candidate.verified_fact, "See the product details"]
        cut = (0, 2, 5, 9, 12)
        angle = "Problem and solution"
    else:
        lines = [candidate.verified_fact, title, "A closer look", "Explore the product"]
        cut = (0, 2, 4, 8, 11)
        angle = "Feature first"
    frames = [dict(start=cut[i], end=cut[i + 1], text=line, motion=("push in", "hold", "pull out", "push in")[i]) for i, line in enumerate(lines)]
    caption = f"{title}. {candidate.verified_fact}. See the product details. #Affiliate #ProductShowcase"
    return dict(
        title=f"{title} · {angle}", angle=angle, format="Animated slideshow", duration=cut[-1],
        frames=frames, caption=caption, disclosures=["Affiliate content", "Review TikTok's AI label before publishing"],
        snapshot_id=snapshot.id, reference_ids=[reference.id for reference in candidate.evidence],
        product_id=candidate.product_id, source=snapshot.source,
    )


def run_research(db: Session, account: Account, payload: EvidenceImport, source: str):
    lock_account(db, account.id)
    preferences = Preferences.model_validate(account.preferences or {})
    report = {**payload.model_dump(mode="json"), "scoring_weights": preferences.weights, "scoring_version": 1}
    snapshot, created = store_snapshot(db, account.id, source, report)
    if not created and db.scalar(select(Opportunity.id).where(Opportunity.snapshot_id == snapshot.id).limit(1)):
        return snapshot.id
    ranked = []
    for candidate in payload.candidates:
        score, confidence, audit = evidence_score(candidate, preferences.weights)
        opportunity = Opportunity(
            account_id=account.id, snapshot_id=snapshot.id, external_id=candidate.product_id,
            score=score, confidence=confidence,
            data={**candidate.model_dump(mode="json"), "audit": audit, "source": source, "snapshot_created": snapshot.created},
        )
        db.add(opportunity)
        if candidate.eligible is True and candidate.in_stock is True and confidence >= 70 and score >= 55:
            ranked.append((opportunity, candidate))
    db.flush()
    selected = sorted(ranked, key=lambda item: (-item[0].score, item[0].external_id))[:5]
    for opportunity, candidate in selected:
        for variant in range(2):
            db.add(Blueprint(account_id=account.id, opportunity_id=opportunity.id, variant=variant, data=make_blueprint(candidate, snapshot, variant)))
    for stage, text in STAGES:
        record(db, account.id, stage, text)
    record(db, account.id, "Research", f"Ranked {len(payload.candidates)} products and prepared {len(selected)*2} blueprints ({source}).")
    return snapshot.id


def latest_research(db, account_id, source=None):
    statement = select(Snapshot).where(Snapshot.account_id == account_id, Snapshot.source.in_(("fixture", "operator-import")))
    if source:
        statement = statement.where(Snapshot.source == source)
    return db.scalar(statement.order_by(Snapshot.created.desc(), Snapshot.id.desc()).limit(1))


def research_now(db, account):
    previous = latest_research(db, account.id, "operator-import")
    if previous:
        return run_research(db, account, EvidenceImport.model_validate(previous.payload), previous.source)
    if not PRODUCTION and account.id == "sulit-live-tv":
        return run_research(db, account, sample_evidence(), "fixture")
    raise HTTPException(409, "Import evidence for this account before running research.")


def validate_blueprint(db, account, blueprint):
    opportunity = db.get(Opportunity, blueprint.opportunity_id)
    candidate = opportunity.data
    if PRODUCTION and candidate["source"] == "fixture":
        raise HTTPException(409, "Development blueprints require a local sample workspace.")
    if candidate.get("eligible") is not True or candidate.get("in_stock") is not True:
        raise HTTPException(409, "Product eligibility and stock must be confirmed.")
    report = latest_research(db, account.id, candidate["source"])
    if report is None or report.id != opportunity.snapshot_id:
        raise HTTPException(409, "Review blueprints from the latest evidence report.")
    item = EvidenceImport.model_validate({"candidates": [candidate]}).candidates[0]
    score, confidence, _ = evidence_score(item, Preferences.model_validate(account.preferences).weights)
    if score < 55 or confidence < 70:
        raise HTTPException(409, "Evidence no longer meets the score and freshness requirements.")
    return opportunity


def day_start():
    return datetime.combine(datetime.now(MANILA).date(), time.min, tzinfo=MANILA).astimezone(timezone.utc).isoformat(timespec="seconds")


def queue_approved(db, account, only=None):
    lock_account(db, account.id)
    account = db.get(Account, account.id, populate_existing=True)
    preferences = Preferences.model_validate(account.preferences)
    base = select(func.count(Job.id)).where(Job.account_id == account.id)
    produced = db.scalar(base.where(Job.created >= day_start()))
    backlog = db.scalar(base.where(Job.status.in_(OPEN_STATES)))
    capacity = min(preferences.daily_target - produced, preferences.max_backlog - backlog)
    if capacity < 1:
        return [], ["Today's production limit or the queue capacity has been reached."]
    query = select(Blueprint).where(
        Blueprint.account_id == account.id, Blueprint.status == "approved",
        ~select(Job.id).where(Job.blueprint_id == Blueprint.id).exists(),
    ).order_by(Blueprint.created, Blueprint.id)
    if only:
        query = query.where(Blueprint.id == only)
    rendered = db.execute(select(Job.source_image, Blueprint.data).join(Blueprint, Job.blueprint_id == Blueprint.id).where(Job.account_id == account.id)).all()
    used = {(row.source_image, digest(row.data["frames"])) for row in rendered}
    jobs, blocked = [], []
    for blueprint in db.scalars(query).all():
        try:
            opportunity = validate_blueprint(db, account, blueprint)
        except HTTPException as error:
            blocked.append(f"{blueprint.data['title']}: {error.detail}")
            continue
        asset = db.scalar(select(ProductAsset).where(ProductAsset.account_id == account.id, ProductAsset.product_id == opportunity.external_id))
        image = asset.filename if asset and (ASSETS / asset.filename).is_file() else None
        if opportunity.data["source"] == "fixture" and opportunity.external_id == "demo-desk-fan" and image is None:
            image = "fixture:demo-desk-fan"
        if not image:
            blocked.append(f"{blueprint.data['title']}: upload a permitted product image.")
            continue
        signature = (image, digest(blueprint.data["frames"]))
        if signature in used:
            blocked.append(f"{blueprint.data['title']}: these scenes have already been queued with this image.")
            continue
        used.add(signature)
        job = Job(account_id=account.id, blueprint_id=blueprint.id, source_image=image)
        db.add(job)
        jobs.append(job)
        if len(jobs) == capacity:
            break
    if jobs:
        db.flush()
        record(db, account.id, "Production", f"Queued {len(jobs)} approved slideshow{'s' if len(jobs) != 1 else ''}.")
    return [job.id for job in jobs], blocked
