---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-02"
approved_sha256: "3fb486147cfb7fd8f3e737acf195685c06d620b23de574c5ebcea93b2d85366c"
---
# Briefing 0003 — JWT authentication (login / logout, seeded user)
> Scratch pad — flesh the idea out before committing to a PRD.
> ★ Gate: stakeholder (PM / SA / client) approves before any PRD work begins.
> Approve by running `lane approve` — lane writes the stamp after your y/N confirm.
> Do NOT edit the frontmatter fields by hand; a hand-typed stamp does not count.

## Why
Right now the TODO Board has no authentication at all. Anyone who can reach the frontend
or the API can read, create, edit, and delete every task (see PRODUCT.md, "Who uses it").
This answers PRODUCT.md's open question: auth is planned, and this feature adds it. We
want only a known, pre-provisioned user to be able to use the board, without building
self-service sign-up.

## Hypothesis
Add JWT-based login and logout to the FastAPI backend and the React frontend. A login
endpoint swaps a seeded user's credentials for a short-lived **access token** and a
longer-lived **refresh token**. The frontend sends the access token on every API call and
uses the refresh token to get a new access token without bothering the user when the
access token expires. All `/api/tasks` routes require a valid access token, and logout
revokes the refresh token so it can't be reused.

## Mocks / references
- Login screen: a centered shadcn/ui `Card` with `Input` fields for email and password, a
  `Button`, and `sonner` toasts for errors. It reuses the existing `components/ui/*`
  primitives, so no new design system is needed.
- Logout: a button in the board header.
- Prior art: FastAPI's OAuth2 + JWT guide (`OAuth2PasswordBearer`, password hashing).

## Scope hints
**Probably in:**
- Backend `User` model and table (email, hashed password, active flag), with a matching
  `crud.py` data-access layer and Pydantic schemas, following CONSTITUTION conventions 1–2.
- **Seeding a default user** at startup when it doesn't already exist (idempotent). The
  credentials come from `app/config.py::Settings` env vars (e.g. `SEED_USER_EMAIL`,
  `SEED_USER_PASSWORD`), never hardcoded, per CONSTITUTION's Hard Rules.
- `POST /api/auth/login`: credentials in, access token + refresh token out.
- `POST /api/auth/refresh`: a valid refresh token in, a new access token out. The refresh
  token is rotated on each use.
- `POST /api/auth/logout`: revokes the current refresh token on the server.
- `GET /api/auth/me`: returns the current user, so the frontend can restore a session on load.
- An auth dependency that protects every `/api/tasks/*` route. `/api/health` stays public.
- JWT secret, algorithm, and token lifetimes set through `Settings` and env vars.
- Frontend: a login page, an auth state hook (following the `useTasks` pattern),
  `lib/api.ts` attaching the `Authorization: Bearer` header, one silent refresh-and-retry
  on a 401, a redirect to login when the refresh fails, and a logout button.
- Backend pytest coverage for login, refresh, logout, the protected routes, and seeding.

**Probably out:**
- A registration / sign-up endpoint or UI.
- Password reset, change-password, email verification, MFA, or OAuth/SSO providers.
- Roles/permissions and per-user task ownership or data isolation. Tasks stay globally
  shared among authenticated users.
- User-management UI or admin endpoints.
- **Frontend tests of any kind**, Playwright/E2E integration, and dev-server/manual-run
  testing. Verification is backend pytest only.
- Introducing a migration tool. The new table rides the existing `create_all`.

## Open questions
<!-- Must be resolved before PRD. Delete each line when answered. -->
- Token storage on the frontend. The recommendation is an access token kept in memory plus
  a refresh token in an `httpOnly` cookie (needs CORS `allow_credentials` and a cookie
  path). The simpler option is both tokens in `localStorage`. Which do we want?
- Token lifetimes: the proposed defaults are 15 min for the access token and 7 days for
  the refresh token. Are those OK?
- Refresh-token revocation store: a DB table of issued/revoked refresh tokens (`jti`) is
  proposed. Is that acceptable as a second new table?
- Default seeded user: one user only? What should the default email be in `.env.example`?
- Password hashing library: `bcrypt` (via `passlib` or directly) or `argon2`? And the JWT
  library: `PyJWT` (proposed) or `python-jose`?

## Approval
Run `lane approve` — lane stamps the frontmatter (name, date, content hash) after you confirm.
Editing this file after approval invalidates the stamp and reopens the gate.
