# Deploying BACHU (Netlify + Render + Supabase)

BACHU is two deployables. Netlify hosts the **frontend**. The **backend** (FastAPI,
WebSockets, orchestrator) runs on a container host. They're wired by one env var
on each side.

```
Browser ──HTTPS/WSS──►  Netlify (Next.js frontend)
                              │  NEXT_PUBLIC_API_BASE_URL
                              ▼
                        Render (FastAPI backend)  ──►  Supabase (Postgres)
```

> ⚠️ **The #1 cause of "nothing works":** the frontend's `NEXT_PUBLIC_API_BASE_URL`
> isn't set to the live backend (so it falls back to `localhost`), **or** the
> backend's `CORS_ORIGINS` doesn't include the Netlify origin. Fix both and the
> full flow works. The app now shows a "Backend not connected" banner when this
> happens instead of failing silently.

---

## Step 1 — Database (Supabase)

1. Create a Supabase project. Copy the **connection string** (Pooler) and convert
   it to the async driver:
   `postgresql+asyncpg://postgres:<password>@<host>:5432/postgres`
2. Migrations run automatically when the backend boots (`alembic upgrade head` in
   the Docker `CMD`). To run them manually: `cd apps/api && alembic upgrade head`.

## Step 2 — Backend (Render)

1. Render Dashboard → **New → Blueprint** → select this repo. It reads
   [`render.yaml`](../render.yaml) and creates the `bachu-api` Docker web service.
2. In the service's **Environment** tab set:
   - `DATABASE_URL` = the Supabase async URL from Step 1.
   - `CORS_ORIGINS` = your Netlify origin (e.g. `https://bachu.netlify.app`). Add
     more comma-separated if needed (set it after Step 3, then redeploy).
   - `CEREBRAS_API_KEY` = your key for **live Gemma 4** (leave unset to run the
     deterministic mock — a safe demo fallback).
   - `CEREBRAS_MODEL` = confirm the exact Cerebras model id (default `gemma-4-31b`).
3. Deploy. Verify `https://<api>/api/v1/health` → `{"ok":true,...}` and
   `…/api/v1/health/ready` shows `database: ok`.

> Render free web services cold-start (~50s) after idle. **Warm it** by hitting
> `/api/v1/health` right before a demo. Single instance ⇒ the in-process event
> bus is correct; Redis is optional (only needed for multi-instance).

## Step 3 — Frontend (Netlify)

1. Netlify → **Add new site → Import from Git** → select this repo. It reads
   [`netlify.toml`](../netlify.toml) (build `pnpm --filter @bachu/web build`,
   publish `apps/web/.next`, Next.js runtime plugin).
2. In **Site settings → Environment variables** set (before the build — these are
   inlined at build time):
   - `NEXT_PUBLIC_API_BASE_URL` = your Render API URL (e.g.
     `https://bachu-api.onrender.com`). A scheme-less value is auto-fixed to https.
   - `NEXT_PUBLIC_SUPABASE_URL` / `NEXT_PUBLIC_SUPABASE_ANON_KEY` (optional now).
3. Deploy. Open the site → **Open the app** → the status panel should show
   API ✓ / Database ✓.
4. Copy the Netlify URL back into Render's `CORS_ORIGINS` and redeploy the backend.

## Step 4 — Verify the full flow

Dashboard → create org → open it → create mission → **Start** → watch the six
roles run, the debate, approval, the streamed report, and "Saved to memory".

## Troubleshooting

| Symptom                                           | Cause                                  | Fix                                                |
| ------------------------------------------------- | -------------------------------------- | -------------------------------------------------- |
| Everything fails / "Backend not connected" banner | `NEXT_PUBLIC_API_BASE_URL` unset/wrong | Set it in Netlify env, redeploy                    |
| Calls blocked in browser console (CORS)           | `CORS_ORIGINS` missing Netlify origin  | Add it in Render, redeploy backend                 |
| Live stream stuck on "connecting"                 | WSS blocked or API down                | Ensure API is on HTTPS (→ wss) and warm            |
| Mission status `failed`                           | Live Gemma error / wrong model id      | Confirm `CEREBRAS_MODEL`; or unset key to use mock |
| First request very slow                           | Render free cold start                 | Hit `/api/v1/health` to warm before demo           |

## Local (everything at once)

```bash
docker compose -f docker/docker-compose.yml up --build
# web → http://localhost:3000   api → http://localhost:8000
```
