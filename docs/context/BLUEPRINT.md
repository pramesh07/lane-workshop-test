---
adr-baseline: 2
version: 2
last-updated: 2026-10-06
---

# Architecture — TODO Board

## System Context
```mermaid
graph TD
  user[User — browser] --> fe[Frontend<br/>React + Vite]
  fe -->|REST JSON + Bearer access token,<br/>refresh cookie on /api/auth, VITE_API_URL| be[Backend<br/>FastAPI]
  be -->|SQLAlchemy, psycopg2| db[(PostgreSQL)]
```

## Containers
- **frontend** — React 19 + TypeScript + Vite, styled with Tailwind CSS v4 and
  shadcn/ui (Radix-based) components, drag-and-drop via `@dnd-kit`. Talks to the
  backend only through `frontend/src/lib/api.ts`, which wraps `fetch` against
  `VITE_API_URL` (default `http://localhost:8000`). `api.ts` holds the access token in
  module memory (never browser storage), sends it as `Authorization: Bearer` on task
  calls, sends `credentials: "include"` on `/api/auth/*` calls, and on a 401 performs one
  shared refresh and a single retry. `App.tsx` gates the UI on the `useAuth` hook
  (loading → login form → board). Served on port 5173 (5174 externally via Docker
  Compose). (Confirmed: `frontend/package.json`, `frontend/vite.config.ts`,
  `frontend/src/lib/api.ts`, `frontend/src/hooks/use-auth.ts`, `docker-compose.yml`.)
- **backend** — FastAPI app (`backend/app/main.py`) exposing `/api/auth` (login,
  refresh, logout, me), `/api/tasks` (CRUD + move + CSV export, all requiring a valid
  access token via a router-level dependency) and `/api/health` (public). Layered as
  router → `crud.py` (data access) → SQLAlchemy models; request/response validation via
  Pydantic schemas (`schemas.py`) distinct from the ORM models. Token issue/verification
  lives in `tokens.py` (HS256 JWTs with `sub`/`type`/`iat`/`exp`, plus `jti` on refresh
  tokens), password hashing in `security.py` (bcrypt), the current-user and clock
  dependencies in `dependencies.py`, and the default-user seed in `seed.py`. A FastAPI
  lifespan runs `create_all` and then the seed at startup. Runs on port 8000.
  (Confirmed: `backend/app/main.py`, `backend/app/routers/*.py`, `backend/app/crud.py`.)
- **db** — PostgreSQL 16 (Docker: `postgres:16-alpine`) with three tables: `tasks`,
  `users` (email unique, bcrypt hash, active flag) and `refresh_tokens` (`jti` PK,
  `user_id` FK, `expires_at`, `revoked_at`). Schema is created by the backend at
  startup (`Base.metadata.create_all`), not by a migration tool. Exposed on host port
  5435 in Docker Compose, and the backend's default `DATABASE_URL` and
  `backend/.env.example` assume the same port 5435 for local (non-Docker) runs. The
  backend test suite also runs against this database. (Confirmed: `docker-compose.yml`,
  `backend/app/config.py`, `backend/.env.example`, `backend/tests/conftest.py`.)

## Boundary Rules
- All HTTP I/O in the backend goes through `app/routers/*` — routers call
  `app/crud.py` for persistence and never construct SQLAlchemy queries inline.
  (Confirmed: `backend/app/routers/tasks.py` only calls `crud.*` functions.)
- The ORM model (`app/models.py`) and the API schema (`app/schemas.py`) are kept
  separate — routers/`crud.py` return ORM objects, and `response_model=` on each
  route performs the ORM→schema conversion. Do not return raw ORM objects to a
  route without a `response_model`, and do not add API-only fields directly to
  `Task`.
- The frontend never calls the backend directly from components — all requests
  go through `frontend/src/lib/api.ts`, and task state is centralized in the
  `useTasks` hook (`frontend/src/hooks/use-tasks.ts`) rather than fetched
  ad hoc per component. (Confirmed: `frontend/src/components/board.tsx` uses
  `useTasks`, not `api` calls, directly wired into individual components.)
- CORS origins are configured via env (`CORS_ORIGINS`), not hardcoded — the
  backend must stay usable from a frontend origin that isn't known at build time.
  `allow_credentials` stays on so the refresh cookie can cross origins.
  (Confirmed: `backend/app/config.py`, `backend/app/main.py`.)
- Authentication boundary: every task route is protected at the router level
  (`dependencies=[Depends(get_current_user)]` on the `/api/tasks` router), so new task
  routes are covered automatically. Only `/api/health` and the `/api/auth` login,
  refresh, and logout routes are public. Access tokens travel only in the
  `Authorization` header; the refresh token travels only in the `httpOnly`
  `refresh_token` cookie scoped to `/api/auth`, and is never readable by frontend code.
  Each refresh rotates the token (old `jti` revoked); logout revokes it.
  (Confirmed: `backend/app/routers/tasks.py`, `backend/app/routers/auth.py`.)
- Time is read through the `get_now` dependency / an injected `now` argument in
  `tokens.py`, never `datetime.now()` inside route logic, so expiry is testable with a
  controlled clock. (Confirmed: `backend/app/dependencies.py`, `backend/app/tokens.py`.)

## Test Harnesses
- **Backend pytest** (dev tasks): `backend/tests/`, run via `uv run pytest` against the
  `todo_db` database on port 5435 through FastAPI `TestClient`.
- **Playwright** (acceptance/QA tasks only, ADR-0002): `e2e/`. Its `webServer` config boots
  the backend on port 8100 against its own `todo_e2e` database, and the built frontend via
  `vite preview` on port 4173 (`VITE_API_URL` and `CORS_ORIGINS` set to match). It reuses a
  Postgres already listening on 5435, or else starts the compose `db` service. It never reuses a
  dev server on 8000/5173. lane routes `e2e/` tests to the `e2e` runner (`scope: acceptance`).

Open question for a human: should database schema changes continue to rely on
`create_all`, or is a migration tool (e.g. Alembic) planned once the schema needs
to evolve without data loss? This is inferred-as-current-state, not a rule to
preserve.

## Governing ADRs
- [ADR-0001 — Record architecture decisions](../adr/0001-record-architecture-decisions.md)
- [ADR-0002 — Playwright for the acceptance (QA) track](../adr/0002-playwright-for-acceptance-track.md)
<!-- add links as ADRs are written, e.g. [ADR-0002 title](../adr/0002-slug.md) -->
