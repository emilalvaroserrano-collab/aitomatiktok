from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import JSON, ForeignKey, Index, String, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def uid():
    return uuid4().hex


class Base(DeclarativeBase):
    pass


class Account(Base):
    __tablename__ = "accounts"
    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=uid)
    name: Mapped[str] = mapped_column(String(100))
    username: Mapped[str] = mapped_column(String(40), default="")
    market: Mapped[str] = mapped_column(String(2), default="PH")
    kind: Mapped[str] = mapped_column(String(30), default="Affiliate Creator")
    profile_url: Mapped[str] = mapped_column(Text, default="")
    showcase_url: Mapped[str] = mapped_column(Text, default="")
    preferences: Mapped[dict] = mapped_column(JSON, default=dict)
    autopilot: Mapped[str] = mapped_column(String(16), default="stopped")
    last_run_day: Mapped[str | None] = mapped_column(String(10))
    created: Mapped[str] = mapped_column(String(32), default=now)


class Credential(Base):
    __tablename__ = "encrypted_credentials"
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id"), primary_key=True)
    name: Mapped[str] = mapped_column(String(40), primary_key=True)
    ciphertext: Mapped[str] = mapped_column(Text)


class Capability(Base):
    __tablename__ = "api_capabilities"
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id"), primary_key=True)
    name: Mapped[str] = mapped_column(String(80), primary_key=True)
    state: Mapped[str] = mapped_column(String(20))
    details: Mapped[dict] = mapped_column(JSON)
    checked: Mapped[str] = mapped_column(String(32), default=now)


class Snapshot(Base):
    __tablename__ = "raw_api_snapshots"
    __table_args__ = (UniqueConstraint("account_id", "source", "fingerprint"),)
    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=uid)
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id"), index=True)
    source: Mapped[str] = mapped_column(String(32))
    fingerprint: Mapped[str] = mapped_column(String(64))
    payload: Mapped[dict] = mapped_column(JSON)
    created: Mapped[str] = mapped_column(String(32), default=now)


class Opportunity(Base):
    __tablename__ = "opportunity_rankings"
    __table_args__ = (UniqueConstraint("snapshot_id", "external_id"),)
    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=uid)
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id"), index=True)
    snapshot_id: Mapped[str] = mapped_column(ForeignKey("raw_api_snapshots.id"))
    external_id: Mapped[str] = mapped_column(String(100))
    score: Mapped[float]
    confidence: Mapped[float]
    data: Mapped[dict] = mapped_column(JSON)


class Blueprint(Base):
    __tablename__ = "production_blueprints"
    __table_args__ = (UniqueConstraint("opportunity_id", "variant"),)
    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=uid)
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id"), index=True)
    opportunity_id: Mapped[str] = mapped_column(ForeignKey("opportunity_rankings.id"))
    variant: Mapped[int]
    status: Mapped[str] = mapped_column(String(20), default="review")
    data: Mapped[dict] = mapped_column(JSON)
    created: Mapped[str] = mapped_column(String(32), default=now)


class ProductAsset(Base):
    __tablename__ = "generated_assets"
    __table_args__ = (UniqueConstraint("account_id", "product_id"),)
    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=uid)
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id"))
    product_id: Mapped[str] = mapped_column(String(100))
    filename: Mapped[str] = mapped_column(String(100))


class Job(Base):
    __tablename__ = "generation_jobs"
    __table_args__ = (Index("ix_job_account_created", "account_id", "created"),)
    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=uid)
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id"))
    blueprint_id: Mapped[str] = mapped_column(ForeignKey("production_blueprints.id"), unique=True)
    status: Mapped[str] = mapped_column(String(24), default="queued", index=True)
    progress: Mapped[int] = mapped_column(default=0)
    source_image: Mapped[str] = mapped_column(Text)
    filename: Mapped[str | None] = mapped_column(String(100))
    attempt: Mapped[str | None] = mapped_column(String(32))
    attempts: Mapped[int] = mapped_column(default=0)
    lease_until: Mapped[str | None] = mapped_column(String(32))
    result: Mapped[dict] = mapped_column(JSON, default=dict)
    publish_url: Mapped[str | None] = mapped_column(Text)
    published_at: Mapped[str | None] = mapped_column(String(32))
    scheduled_at: Mapped[str | None] = mapped_column(String(32))
    created: Mapped[str] = mapped_column(String(32), default=now)
    updated: Mapped[str] = mapped_column(String(32), default=now)


class Activity(Base):
    __tablename__ = "activity_logs"
    id: Mapped[int] = mapped_column(primary_key=True)
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id"), index=True)
    stage: Mapped[str] = mapped_column(String(35))
    message: Mapped[str] = mapped_column(String(300))
    level: Mapped[str] = mapped_column(String(12), default="info")
    created: Mapped[str] = mapped_column(String(32), default=now)


class Order(Base):
    __tablename__ = "affiliate_orders"
    __table_args__ = (UniqueConstraint("account_id", "order_id", "product_id"),)
    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=uid)
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id"), index=True)
    order_id: Mapped[str] = mapped_column(String(100))
    product_id: Mapped[str] = mapped_column(String(100))
    video_id: Mapped[str] = mapped_column(String(100))
    report_date: Mapped[str] = mapped_column(String(10))
    currency: Mapped[str] = mapped_column(String(3))
    status: Mapped[str] = mapped_column(String(20))
    commission_minor: Mapped[int]


class Performance(Base):
    __tablename__ = "performance_snapshots"
    __table_args__ = (UniqueConstraint("account_id", "job_id", "observed_on"),)
    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=uid)
    account_id: Mapped[str] = mapped_column(ForeignKey("accounts.id"), index=True)
    job_id: Mapped[str] = mapped_column(ForeignKey("generation_jobs.id"), index=True)
    observed_on: Mapped[str] = mapped_column(String(10))
    total_views: Mapped[int | None]
    verified_organic_views: Mapped[int | None]
    product_impressions: Mapped[int | None]
    product_clicks: Mapped[int | None]
    source_ref: Mapped[str] = mapped_column(String(220))
    created: Mapped[str] = mapped_column(String(32), default=now)
