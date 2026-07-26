# Deploying MeshPilot

## Local / development

```bash
cp backend/.env.example backend/.env        # fill in SECRET_KEY, GEMINI_API_KEY or OPENAI_API_KEY, etc.
cp frontend/.env.local.example frontend/.env.local

docker compose up -d --build

# Run migrations and seed a demo project (inside the backend container):
docker compose exec backend alembic upgrade head
docker compose exec backend python -m app.db.seed
```

- Backend: http://localhost:8000 (docs at `/docs`)
- Frontend: http://localhost:3000
- n8n: http://localhost:5678

## Production

```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
docker compose -f docker-compose.yml -f docker-compose.prod.yml exec backend alembic upgrade head
```

Before doing this for real, at minimum:

1. **Secrets**: never use the defaults in `docker-compose.yml` (Postgres password, `N8N_WEBHOOK_SECRET`, `SECRET_KEY`) outside local dev. Pull real values from your platform's secret manager into `backend/.env`, which is git-ignored.
2. **Lock down Postgres/Redis**: `docker-compose.prod.yml` intentionally does not try to strip the host port mappings for Postgres/Redis defined in `docker-compose.yml` (see the comment in that file on why — Compose's list-merging behavior isn't consistent enough across versions to rely on here without testing against your actual Compose version). For a real deployment, either remove those `ports:` entries directly in `docker-compose.yml` or block those ports at the network/security-group level.
3. **HTTPS**: put a reverse proxy (Caddy, nginx, or your cloud provider's load balancer) in front of both `frontend` and `backend` — neither serves TLS itself.
4. **Google OAuth**: update `GOOGLE_REDIRECT_URI` to your real domain, and add that domain to the OAuth client's authorized redirect URIs in Google Cloud Console.
5. **CORS**: update `CORS_ORIGINS` in `backend/.env` to your real frontend origin — the default only allows `http://localhost:3000`.
6. **n8n**: the `n8n` service here is a minimal single-container setup with no auth in front of it — fine for local dev, not for production. See n8n's own deployment docs for a hardened setup, and import `n8n/*.workflow.json` once it's running.

## CI

`.github/workflows/ci.yml` runs backend tests (`pytest`, mocked LLM — no live Postgres needed), frontend lint + build, and a Docker build check for both images, on every push/PR to `main`.

One gap worth knowing about: this repo doesn't yet have a `frontend/package-lock.json`, because generating one requires an `npm install` that could not be run in the environment this project was built in (no network access). CI currently uses `npm install` rather than `npm ci` for that reason. The first time you run `npm install` locally, commit the resulting lockfile and switch the CI workflow to `npm ci` for reproducible installs.
