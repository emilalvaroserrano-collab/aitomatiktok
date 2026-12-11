# AGENTS.md

AI-Tomatic Tok: a TikTok Shop affiliate studio. FastAPI backend + Next.js frontend, deployable with Docker Compose. `README.md` documents setup, imports and deployment; `TODO.md` is the product brief/checklist, not a live task tracker.

## Layout

- `backend/app/` — one FastAPI app. `main.py` holds every HTTP route; `workflow.py` research/ranking/blueprint logic; `render.py` slideshow render + MP4 QA; `tiktok.py` TikTok signing/OAuth; `performance.py` performance-report import; `worker.py` Celery tick; `models.py`, `schemas.py`, `fixtures.py`.
- `backend/tests/` — pytest suite. `conftest.py` redirects `DATA_DIR`/`DATABASE_URL` to a temp sandbox so tests never touch `.runtime/`.
- `backend/alembic/` — migrations (current head `0002`).
- `frontend/src/app/page.tsx` — the whole UI is one client-side SPA page; components live in `frontend/src/components/` (`studio-data.ts` has shared types and the `api()` fetch helper).
- `.runtime/` (gitignored) — local SQLite DB, media output, and the Fernet key. Docker uses Postgres and a `media` volume instead.

## Commands

No linter. Verify backend changes with pytest and frontend changes with typecheck (and build when touching Next config).

```bash
cp .env.example .env          # .env must be at repo root, not backend/

# Backend from backend/ (SQLite, in-process worker, port expected by frontend proxy):
../.venv/bin/uvicorn app.main:app --reload --port 8027
../.venv/bin/python -m pytest -q
../.venv/bin/python -m pytest tests/test_studio.py::test_password_session_is_required_when_configured -q

# Frontend from repo root (UI at http://127.0.0.1:3027):
npm --prefix frontend run dev -- --hostname 127.0.0.1 --port 3027
npm --prefix frontend run typecheck
npm --prefix frontend run build

# Docker deployment:
docker compose up --build    # runs alembic upgrade head, then api/worker/scheduler/frontend
```

`pytest` is installed in `.venv` but is not in `backend/requirements.txt`; the README installs it separately.

The API is not published to the host in Compose; the frontend (`127.0.0.1:${STUDIO_PORT:-3037}`) proxies `/api`. Caddy (HTTPS) only runs with `--profile https`.

## Things that bite

- Two worker modes: with `REDIS_URL` set, Celery worker + beat drive automation; without it, `main.py` runs an in-process 2-second tick loop. Do not add a second scheduler path.
- Local SQLite auto-creates tables in the FastAPI lifespan; Postgres deployments must go through Alembic (`alembic upgrade head` from `backend/` with `DATABASE_URL` set). Never rely on `create_all` for Postgres.
- `APP_ENV=production` raises at import unless `STUDIO_PASSWORD` (12+ chars), an HTTPS `APP_ORIGIN`, and `STUDIO_KEY` are set. Production also disables fixtures.
- Credentials are encrypted with Fernet via `STUDIO_KEY` or `.runtime/encryption.key`. Deleting `.runtime/` makes saved credentials undecryptable.
- TikTok for Developers app credentials (`client_key`/`client_secret`, stored as `developer_client_key`/`developer_client_secret`) are kept separate from TikTok Shop credentials (`app_key`/`app_secret`). Don't mix them.
- Auth is one shared workspace password (no users); mutating requests are origin-checked against `APP_ORIGIN` (or localhost in dev).
- Fixture research is only allowed for the seeded `sulit-live-tv` account in non-production; real work needs operator-imported evidence. Startup seeds that account and sample data in dev.
- Rendering needs `ffmpeg`/`ffprobe` on PATH and a usable font: `VIDEO_FONT` env, DejaVu in Docker, Arial Bold on macOS. QA enforces 1080x1920, 30 fps, 10-15 s, H.264/AAC.
- The frontend talks only through `/api` (Next rewrite to `STUDIO_API_URL`, built as `http://api:8000` in Docker). Don't hardcode the backend port in client code.
