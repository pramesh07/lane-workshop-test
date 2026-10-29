# Product — TODO Board

> Absolute truth of the current product. Update when the product meaningfully changes.
> Human-maintained — `lane fold` does not write to this file.

## What it is
A Jira-style TODO board: a single-team task tracker with a drag-and-drop kanban view,
backed by a FastAPI + PostgreSQL API and a React + TypeScript frontend. (Confirmed:
`README.md`.)

## Who uses it
Pre-provisioned users who sign in with email and password. There is no self-service
registration: a single default user is seeded at backend startup from
`SEED_USER_EMAIL` / `SEED_USER_PASSWORD` (idempotent, skipped with a warning if unset).
All authenticated users share one implicit workspace, with no per-team or per-user boards
and no task ownership. (Confirmed: `backend/app/seed.py`, `backend/app/models.py::User`,
feature 0003 in `docs/archive/0003-master-auth/`.)

## What it does
- Create, read, update, and delete tasks, each with a title (required, 1–200 chars),
  optional description, status, and a float `position` used for ordering within a
  column. (Confirmed: `backend/app/models.py`, `backend/app/schemas.py`.)
- Track each task through four fixed statuses: `todo` ("To Do"), `in_progress`
  ("In Progress"), `in_review` ("In Review"), `done` ("Done"). (Confirmed:
  `backend/app/models.py::TaskStatus`, `frontend/src/types.ts`.)
- Move a task between columns and reorder it within a column via a dedicated
  `PATCH /api/tasks/{id}/move` endpoint that sets both `status` and `position`
  together, distinct from the general-purpose `PUT` update. (Confirmed:
  `backend/app/routers/tasks.py`.)
- Drag-and-drop board UI (via `@dnd-kit`) presenting the four statuses as columns,
  with dialogs to create/edit and confirm-delete a task, and toast notifications
  (`sonner`) for feedback. (Confirmed: `frontend/src/components/board.tsx`,
  `column.tsx`, `task-dialog.tsx`, `delete-task-dialog.tsx`.)
- REST JSON API under `/api/tasks` (list, create, export CSV, get, update, move,
  delete). Every task route requires a valid Bearer access token; `/api/health` stays
  public. (Confirmed: `backend/app/routers/tasks.py`, `backend/app/main.py`.)
- JWT authentication under `/api/auth`: `login` (returns a 15-minute access token and
  sets a 7-day refresh token as an `httpOnly` cookie), `refresh` (rotates the refresh
  token; reuse of a rotated token is rejected), `logout` (revokes the refresh token,
  always 204), and `me` (current user). Lifetimes are configurable via env.
  (Confirmed: `backend/app/routers/auth.py`, `backend/app/tokens.py`.)
- Login screen and a "Log out" button in the board header. The frontend restores the
  session on page load and silently refreshes an expired access token, retrying the
  failed request once. (Confirmed: `frontend/src/hooks/use-auth.ts`,
  `frontend/src/components/login-form.tsx`, `frontend/src/lib/api.ts`.)
- Auto-creates its database schema and seeds the default user on backend startup
  (FastAPI lifespan: `Base.metadata.create_all`, then the seed) — no migration tool is
  used. (Confirmed: `backend/app/main.py`, `backend/app/database.py`; absence of an
  `alembic/` directory or migration dependency in `backend/pyproject.toml`.)

## What it doesn't do
- No registration, password reset/change, email verification, MFA, or OAuth/SSO.
- No roles/permissions, user-management UI, or per-user/per-team data isolation —
  any authenticated user can read and change every task.
- No task assignment to a person, due dates, labels/tags, comments, or attachments —
  the `Task` model has only title, description, status, and position.
- No boards/projects concept beyond the single fixed set of four statuses — columns
  are not user-configurable.
- No schema migrations (`create_all` only); the only seed data is the default user —
  no task fixtures.
- No real-time sync between clients (no websocket/polling code found) — each client
  sees a snapshot as of its last fetch.
