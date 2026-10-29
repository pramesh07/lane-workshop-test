# Engineering Constitution — TODO Board

> Human-maintained. No frontmatter baseline — update when conventions change, review when onboarding.

## Stack
- Runtime: Python 3.12+ (backend, managed with `uv`), Node.js (frontend, npm)
- Language: Python (backend), TypeScript (frontend)
- Framework: FastAPI + SQLAlchemy 2.0 (backend); React 19 + Vite 8 + Tailwind CSS v4
  + shadcn/ui + `@dnd-kit` (frontend)
- Auth: PyJWT (HS256 access/refresh tokens) and bcrypt (password hashing), used
  directly — no auth framework.
- DB: PostgreSQL 16
- Test runner, by track:
  - Dev tasks: pytest (backend, via `uv run pytest`, against the real Postgres on
    port 5435). There is no frontend test runner, and no Playwright or dev-server testing
    inside a dev task. Frontend changes are verified by human review plus the
    `npm run build` type check.
  - Acceptance (QA) tasks: Playwright (`@playwright/test`, pinned) in `e2e/`,
    Chromium only, `retries: 0`, black-box (role/label selectors and the public API
    only). The harness boots its own backend (port 8100), frontend preview (4173)
    and `todo_e2e` database. (ADR-0002.)

## Conventions
1. Backend routers delegate all persistence to `app/crud.py` functions; they never
   embed SQLAlchemy `select`/`session` calls directly — NOT: writing a query
   inline inside a route handler in `app/routers/tasks.py`. (Confirmed: every
   route in `backend/app/routers/tasks.py` calls a `crud.*` function.)
2. API request/response shapes are separate Pydantic models in `app/schemas.py`,
   never the SQLAlchemy model itself — NOT: adding `response_model=Task` (the ORM
   class) to a route, or adding request-only fields onto `app/models.py::Task`.
   (Confirmed: `backend/app/routers/tasks.py` uses `TaskOut`/`TaskCreate`/etc.,
   not `Task`.)
3. Frontend components consume backend data only via the `useTasks` hook
   (`frontend/src/hooks/use-tasks.ts`), which itself is the only caller of
   `frontend/src/lib/api.ts` — NOT: calling `api.*` or `fetch` directly from a
   component like `board.tsx` or `task-dialog.tsx`. (Confirmed:
   `frontend/src/components/board.tsx` imports `useTasks`, not `api`.)
4. shadcn/ui primitives live under `frontend/src/components/ui/`; feature
   components live directly under `frontend/src/components/` — NOT: putting a
   new Radix/shadcn wrapper next to feature components, or a feature component
   inside `ui/`. (Confirmed: existing split between `ui/*.tsx` and
   `board.tsx`/`column.tsx`/`task-card.tsx`/etc.)
5. Path alias `@/` resolves to `frontend/src/` — NOT: relative imports like
   `../../lib/api` when `@/lib/api` is available. (Confirmed:
   `frontend/vite.config.ts` alias config; used throughout `frontend/src`.)

## Hard Rules
- Never bypass `app/crud.py` for database writes — routers stay the boundary for
  HTTP concerns only, and `crud.py` is the single place transaction/session
  handling (`db.commit()`, `db.refresh()`) is done, so scattering commits across
  routers risks partial writes and makes the data layer untestable in isolation.
- Never hardcode CORS origins, the database URL, the API base URL, the JWT secret,
  token lifetimes, or seed credentials — always route them through
  `app/config.py::Settings` (backend) or `import.meta.env.VITE_API_URL` (frontend),
  because these values differ between local dev, Docker Compose, and any future
  deployment. `.env.example` holds placeholders only.
- Never persist the access token in browser storage (`localStorage`,
  `sessionStorage`, readable cookies) and never return a password or password hash in
  any response — the access token lives in `api.ts` module memory and the refresh
  token only in the `httpOnly` cookie.
- Always keep `TaskStatus` (backend: `app/models.py`) and the status
  string union (frontend: `TASK_STATUSES` in `types.ts`) in sync manually — there
  is no shared schema/codegen between backend and frontend, so a status added to
  one and not the other will silently break the board or the API.

## File Organization
- `backend/app/` → FastAPI app: `main.py` (app + lifespan startup), `config.py` (env
  settings), `database.py` (engine/session), `models.py` (SQLAlchemy ORM),
  `schemas.py` (Pydantic I/O models), `crud.py` (data access), `security.py`
  (password hashing), `tokens.py` (JWT issue/verify), `dependencies.py` (current-user
  and clock dependencies), `seed.py` (default-user seed), `routers/` (HTTP route
  handlers, one module per resource: `tasks.py`, `auth.py`).
- `backend/tests/` → pytest tests, run via `uv run pytest` from `backend/`, one
  folder per task (`tests/<T-ID>/`). `tests/conftest.py` creates the tables and
  provides the shared `auth_user` / `auth_headers` fixtures.
- `frontend/src/components/` → feature components (`board.tsx`, `column.tsx`,
  `task-card.tsx`, `task-dialog.tsx`, `delete-task-dialog.tsx`, `login-form.tsx`);
  `frontend/src/components/ui/` → shadcn/ui primitives only.
- `frontend/src/hooks/` → React hooks: `use-tasks.ts` (the sole state layer for task
  data) and `use-auth.ts` (the sole state layer for the session, and the only caller
  of the auth functions in `api.ts`).
- `frontend/src/lib/` → cross-cutting helpers (`api.ts` HTTP client, `utils.ts`
  the `cn()` classname helper).
- `frontend/src/types.ts` → shared TypeScript types/constants for the `Task`
  domain (mirrors backend's `TaskStatus`/schemas by hand).
- `e2e/` → Playwright acceptance harness (ADR-0002): `playwright.config.ts` (webServer
  boot of backend + frontend preview), `env.ts` (ports, seed user), `scripts/`
  (backend boot), `tests/` (specs; `smoke.spec.ts` proves the harness). Run via
  `npx playwright test --retries=0` from `e2e/`.
- `docs/` → LANE artifacts (specs, tasks, context, ADRs).
