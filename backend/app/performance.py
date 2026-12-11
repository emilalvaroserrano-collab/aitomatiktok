import csv
import io
import re
from datetime import date, datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import select

from .models import Blueprint, Job, Opportunity, Order, Performance
from .workflow import MANILA

METRICS = ("total_views", "verified_organic_views", "product_impressions", "product_clicks")
COLUMNS = {"video_id", "observed_on", "source_ref", *METRICS}


def parse_performance(file):
    raw = file.read(2_000_001)
    if len(raw) > 2_000_000:
        raise HTTPException(413, "Use a CSV report under 2 MB.")
    today = datetime.now(MANILA).date()
    rows = {}
    try:
        reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
        if not reader.fieldnames or not COLUMNS.issubset(reader.fieldnames):
            raise ValueError
        for row in reader:
            video = row["video_id"].strip()
            day = date.fromisoformat(row["observed_on"])
            source = row["source_ref"].strip()
            if not re.fullmatch(r"\d{5,30}", video) or day > today or not 3 <= len(source) <= 220:
                raise ValueError
            metrics = {field: int(row[field]) if row[field].strip() else None for field in METRICS}
            if all(value is None for value in metrics.values()) or any(not 0 <= value <= 2_000_000_000 for value in metrics.values() if value is not None):
                raise ValueError
            for numerator, denominator in (("verified_organic_views", "total_views"), ("product_clicks", "product_impressions")):
                left, right = metrics[numerator], metrics[denominator]
                if left is not None and right is not None and left > right:
                    raise ValueError
            key = (video, day.isoformat())
            if key in rows:
                raise ValueError
            rows[key] = {**metrics, "source_ref": source}
        if not rows:
            raise ValueError
    except (ValueError, UnicodeError, AttributeError, TypeError):
        raise HTTPException(422, "Use one valid row per video and day, nonnegative counts, and a source reference.") from None
    return rows


def confirmed_jobs(db, account_id):
    jobs = db.scalars(select(Job).where(Job.account_id == account_id, Job.status == "published", Job.publish_url.is_not(None)))
    return {job.publish_url.rsplit("/", 1)[-1]: job for job in jobs}


def import_performance(db, account_id, rows):
    jobs = confirmed_jobs(db, account_id)
    unknown = {video for video, _day in rows if video not in jobs}
    if unknown:
        raise HTTPException(422, f"{len(unknown)} video IDs do not match creator-confirmed publications.")
    changes = 0
    for (video, day), values in rows.items():
        job = jobs[video]
        item = db.scalar(select(Performance).where(Performance.account_id == account_id, Performance.job_id == job.id, Performance.observed_on == day))
        if item:
            if all(getattr(item, key) == value for key, value in values.items()):
                continue
            for key, value in values.items():
                setattr(item, key, value)
        else:
            db.add(Performance(account_id=account_id, job_id=job.id, observed_on=day, **values))
        changes += 1
    return changes


def summaries(db, account_id):
    recent = (datetime.now(MANILA).date() - timedelta(days=29)).isoformat()
    jobs = confirmed_jobs(db, account_id)
    by_job = {job.id: video for video, job in jobs.items()}
    rows = db.scalars(select(Performance).where(Performance.account_id == account_id, Performance.observed_on >= recent)).all()
    orders = db.scalars(select(Order).where(Order.account_id == account_id, Order.report_date >= recent, Order.status == "settled")).all()
    organic = {}
    totals = {}
    clicks = {}
    for row in rows:
        video = by_job.get(row.job_id)
        if not video:
            continue
        if row.verified_organic_views is not None:
            organic[video] = organic.get(video, 0) + row.verified_organic_views
        if row.total_views is not None:
            totals[video] = totals.get(video, 0) + row.total_views
        if row.product_clicks is not None:
            clicks[video] = clicks.get(video, 0) + row.product_clicks
    # Only videos with complete traffic reporting for their imported days enter a rate.
    incomplete = {by_job.get(row.job_id) for row in rows if row.verified_organic_views is None}
    eligible = {video: count for video, count in organic.items() if video not in incomplete and count > 0}
    currencies = sorted({row.currency for row in orders})
    attributed = {
        currency: sum(order.commission_minor for order in orders if order.currency == currency and order.video_id in eligible)
        for currency in currencies
    }
    denominator = sum(eligible.values())
    insights = []
    for video in sorted(set(totals) | set(organic) | set(clicks)):
        job = jobs[video]
        blueprint = db.get(Blueprint, job.blueprint_id)
        opportunity = db.get(Opportunity, blueprint.opportunity_id)
        commissions = {
            currency: sum(order.commission_minor for order in orders if order.currency == currency and order.video_id == video)
            for currency in currencies
        }
        insights.append({
            "video_id": video, "title": blueprint.data["title"], "product_id": blueprint.data["product_id"],
            "creative_angle": blueprint.data["angle"], "opportunity_score": opportunity.score,
            "views": totals.get(video), "verified_organic_views": organic.get(video) if video not in incomplete else None,
            "product_clicks": clicks.get(video), "settled_minor": commissions,
        })
    return {
        "days": 30, "imported_rows": len(rows), "verified_organic_views": denominator if eligible else None,
        "verified_videos": len(eligible), "excluded_videos": len(incomplete - {None}),
        "known_views": sum(totals.values()) if totals else None,
        "product_clicks": sum(clicks.values()) if clicks else None,
        "commission_per_thousand": {currency: round(minor / 100 * 1000 / denominator, 2) for currency, minor in attributed.items()} if denominator else {},
        "insights": insights,
    }
