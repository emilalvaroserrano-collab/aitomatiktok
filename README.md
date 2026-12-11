# AI-Tomatic Tok

**Research. Create. Publish. Earn.**

AI-Tomatic Tok is a self-hosted workspace for researching TikTok Shop opportunities, reviewing short-video blueprints, rendering product slideshows, and reconciling affiliate performance. The original development brief is tracked in [TODO.md](TODO.md).

## Run with Docker

```sh
docker compose up -d --build
docker compose ps
```

Open [AI-Tomatic Tok on this Mac](http://127.0.0.1:3037). The stack starts Next.js, FastAPI, PostgreSQL, Redis, a Celery worker and Celery Beat. Alembic applies the database migrations before the API starts. Media and data persist in named volumes. The development port binds to loopback.

The Sulit Live TV workspace opens with labeled sample evidence. In **Blueprints**, open a **Compact desk fan** concept, approve it, and render. In **Production Studio**, review the video and the FFprobe checks. In **Publishing Queue**, open the handoff and download the MP4 and caption. Sample videos carry a visible development label and are ineligible for publication confirmation. Other fixture products require a permitted source image.

### Native development

Requires Node.js 20.9+, Python 3.13 and FFmpeg/FFprobe on the path. The native API uses SQLite and a local background worker by default.

```sh
python3.13 -m venv .venv
.venv/bin/pip install -r backend/requirements.txt
npm --prefix frontend ci
```

Start the API and frontend in separate terminals from the repository root.

```sh
cd backend
../.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8027 --no-access-log
```

```sh
npm --prefix frontend run dev -- --hostname 127.0.0.1 --port 3027
```

Open [the native development app](http://127.0.0.1:3027). Native workspaces and output files live under `.runtime/`. Docker and native development each have their own workspace database.

## TikTok app setup

Use **Settings → TikTok for Developers** for a client key and client secret from the Developer Portal. The credential check requests a short-lived app token through TikTok's official OAuth endpoint. Affiliate rankings and commerce data are authorized separately through TikTok Shop Partner Center. [TikTok developer app token](https://developers.tiktok.com/docs/en/client-access-token-management)

## TikTok Shop setup

1. Set `APP_ORIGIN` to the studio URL and register `<APP_ORIGIN>/api/oauth/callback` as the TikTok Shop redirect URL.
2. In **Settings**, save the app key and secret. Use the seller authorization link from Partner Center for seller OAuth. Use the creator authorization button for creator OAuth.
3. Use **Test seller connection** to confirm the account’s seller market. If several shops match, enter the intended shop ID or cipher and retest.
4. In **Intelligence**, fetch rankings for a completed market day. Verify each feed's status and inspect its saved API response. The current ranking workflow uses operator-imported normalized evidence as the source for scores and blueprints.
5. Add the account username and import evidence for eligible products. Review the blueprint and upload a permitted product image before rendering. Use the manual TikTok handoff and record the posted video after checking its product anchor.

TikTok's published bestseller endpoints require access to the seller market and the Bestsellers scope. Public shoppable publishing requires verification of the appropriate affiliate capability and the account’s publishing permissions. The general Direct Post guide also requires creator consent and excludes an internal utility for team-managed accounts from its acceptable use. [Bestsellers API launch](https://partner.tiktokshop.com/docv2/page/3dk9557y) · [Creator authorization](https://partner.tiktokshop.com/docv2/page/678e3a362dccb8030ea6f98c) · [Content sharing guidelines](https://developers.tiktok.com/docs/en/content-sharing-guidelines)

## Import formats

**Evidence JSON** uses an object with a `candidates` array. A candidate contains `product_id`, `title`, `seller`, `category`, `topic`, `problem`, `verified_fact`, `source_label`, `eligible`, `in_stock`, and an `evidence` array. Populate `price`, `currency`, `commission_rate`, `product_url` and the five score components `video`, `product`, `creative`, `affiliate`, `competition` when evidence supports them. Use a 0–100 scale for each score. Use `null` for unavailable inputs. Each reference includes a stable `id`, `creator`, timezone-aware `observed_at`, `observation`, and optional `url`, `views`, `format` and `traffic`. The gate requires fresh references, sufficient score coverage, and reported affiliate eligibility and stock. The application records these inputs as operator-supplied evidence. See the request schema in FastAPI’s OpenAPI document at `/api/openapi.json`.

**Affiliate reports** use `order_id,product_id,video_id,report_date,currency,status,commission`. Normalize TikTok exports to those headers before importing. Supported currencies are PHP and USD. Statuses include estimated, pending, settled, cancelled and refunded. Newer report dates supersede older rows for the same order and product. The Commissions page offers a CSV header download.

**Performance reports** use `video_id,observed_on,total_views,verified_organic_views,product_impressions,product_clicks,source_ref`. Supply one row of daily counts per confirmed video and market date. Use an empty metric for unavailable counts. Provide a report reference and populate verified organic views only when the source establishes that attribution. Rate calculations use the eligible video cohort and match settled orders by TikTok video ID.

## Runtime and deployment

Use `.env.example` as a template. Set a unique `POSTGRES_PASSWORD`, a studio password, and a persistent Fernet key before exposing the application. You can generate the key with `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`. Store the key securely with a separate backup. `APP_ENV=production` requires an HTTPS origin, a password of at least 12 characters and a configured key. Run Caddy with the `https` Compose profile and set `STUDIO_DOMAIN` to the host name.

### Deploy the dashboard on Vercel

Deploy `frontend` as a Next.js project on Vercel. An always-on Docker host runs the FastAPI API, PostgreSQL, Redis, Celery, FFmpeg and media storage. The Vercel routing config forwards `/api/*` to the Docker host, injects an origin credential, and disables rewrite caching for API responses. [Vercel external rewrites](https://vercel.com/docs/routing/rewrites) · [Vercel root directory](https://vercel.com/docs/monorepos)

1. Point an API hostname such as `api.example.com` at the Docker host, with HTTPS reachable from Vercel. Set these variables in the Docker host’s root `.env`.

   | Variable | Value |
   | --- | --- |
   | `APP_ENV` | `production` |
   | `APP_ORIGIN` | The dashboard’s exact HTTPS origin, for example `https://ai-tomatic-tok.vercel.app` |
   | `STUDIO_DOMAIN` | The API hostname, for example `api.example.com` |
   | `STUDIO_PASSWORD` | A strong workspace password, at least 12 characters |
   | `STUDIO_KEY` | The workspace’s Fernet encryption key |
   | `POSTGRES_PASSWORD` | The database password. Use only URL-safe characters for a new installation. |
   | `STUDIO_ORIGIN_SECRET` | A random origin credential. Generate it with `openssl rand -hex 32`. |

   Keep the existing Fernet key when carrying over encrypted credentials. A default Docker workspace stores that key in its media volume at `/data/encryption.key`.

2. Start the API and worker services on the Docker host. Caddy serves only the API routes at the API hostname.

   ```sh
   docker compose -f compose.yaml -f compose.vercel.yaml --profile https up -d --build caddy worker scheduler
   ```

3. Import this repository into Vercel and set **Root Directory** to `frontend`. Use the **Next.js** framework preset. Add these variables under the project’s **Production** environment.

   | Variable | Value |
   | --- | --- |
   | `STUDIO_API_URL` | The API’s HTTPS base URL, including `/api` for the supplied Caddy configuration, for example `https://api.example.com/api` |
   | `STUDIO_ORIGIN_SECRET` | The same value configured on the Docker host. Store it as a Secret. |

   Deploy from the project dashboard. For a CLI-only setup, run `vercel link` from `frontend`, set the same project variables, then run `vercel deploy --prod` from `frontend`. Use a separate backend configuration for a Preview environment that needs sign-in or OAuth, with its `APP_ORIGIN` set to that preview’s stable HTTPS origin. [Vercel environments](https://vercel.com/docs/deployments/environments) · [Vercel CLI deploy](https://vercel.com/docs/cli/deploy)

4. Check that the dashboard’s `/api/health` returns `200` and that visiting `/api/health` on the API hostname directly returns `403`. Sign in at the dashboard’s production URL and verify that an authorized video plays in Production Studio. For TikTok Shop OAuth, register the dashboard URL followed by `/api/oauth/callback`.

### Automation and media

Autopilot uses the Asia/Manila schedule, reuses the latest normalized evidence, and queues approved blueprints subject to the daily and backlog limits. Pausing holds queued jobs. Stopping ends automated planning and lets existing manually manageable jobs proceed. Publication is a creator-controlled handoff. A saved publishing time is a queue entry for manual handoff.

The Providers panel stores endpoint settings and discovers models from an Ollama-compatible API. The working local production path uses FFmpeg and approved source images. Live vision analysis, generative image/video and voice-over execution, direct affiliate publishing, live order synchronization, and automated scoring calibration remain in [TODO.md](TODO.md). The 20-video daily setting is a queue limit. A sustained production benchmark is still pending.

### Checks

```sh
.venv/bin/pip install pytest
cd backend
../.venv/bin/python -m pytest -q
```

```sh
npm --prefix frontend run build
npm --prefix frontend run typecheck
```

The desk fan fixture was generated using the built-in ImageGen tool. The original asset is stored as [demo-desk-fan.jpg](backend/app/assets/demo-desk-fan.jpg). The prompt was:

> Create a photorealistic vertical 9:16 catalog still of a fictional portable desk fan for use in a local video editing demo. A single unbranded compact ivory fan, circular front grille, a short cylindrical pedestal, and round base, on a light ash wood desk, with softly blurred sage-green backdrop and soft morning window light. The whole fan is clearly visible, centered, with safe empty space above and below for captions to be added separately. High-end natural product photography, realistic materials. No text, people, logos, stickers, watermarks, package or interface.
