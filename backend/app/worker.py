import logging
from datetime import datetime

from celery import Celery
from fastapi import HTTPException
from sqlalchemy import select

from .config import REDIS_URL, Session
from .models import Account
from .render import process_next
from .schemas import Preferences
from .workflow import MANILA, lock_account, queue_approved, record, research_now

log = logging.getLogger(__name__)
celery = Celery("ai_tomatic_tok", broker=REDIS_URL or "memory://")
celery.conf.update(
    task_ignore_result=True,
    worker_prefetch_multiplier=1,
    beat_schedule={"studio-tick": {"task": "studio.tick", "schedule": 20.0, "options": {"expires": 18}}},
    timezone="Asia/Manila",
)


def tick():
    current = datetime.now(MANILA)
    today = current.date().isoformat()
    with Session() as db:
        accounts = list(db.scalars(select(Account.id).where(Account.autopilot == "running")))
    for account_id in accounts:
        try:
            with Session.begin() as db:
                lock_account(db, account_id)
                account = db.get(Account, account_id)
                if account.autopilot != "running":
                    continue
                preferences = Preferences.model_validate(account.preferences)
                if account.last_run_day != today and current.strftime("%H:%M") >= preferences.research_time:
                    try:
                        research_now(db, account)
                    except HTTPException as exc:
                        record(db, account_id, "Automation", exc.detail, "warning")
                    else:
                        account.last_run_day = today
                queue_approved(db, account)
        except Exception:
            log.exception("Automation tick failed for account %s", account_id)
    process_next()


@celery.task(name="studio.tick", acks_late=True)
def scheduled_tick():
    tick()
