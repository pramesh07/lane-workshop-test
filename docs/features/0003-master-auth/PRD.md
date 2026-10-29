---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-02"
approved_sha256: "fd061619aa81e8db41a9f2f4aac79c1a722a3865958b81479ec50682fc52b067"
---
# PRD 0003 — JWT authentication (login / logout, seeded user)
> User stories + acceptance criteria + success metrics. Signed off by PM + SA + DS.
> Feature-scoped (LANE §8): one PRD per feature/milestone, under docs/features/<FEAT>-<slug>/.

**Source:** Briefing 0003 (`docs/features/0003-master-auth/BRIEFING.md`)
**Parent:**

---

## Decisions carried from the briefing's open questions
Answered by the stakeholder on 2026-10-02, after the briefing was approved:
- **Token storage:** the access token is held in frontend memory only. The refresh token
  is set by the backend as an `httpOnly` cookie scoped to `/api/auth`, and the frontend
  never reads it. CORS gets `allow_credentials` with the env-configured origins.
- **Lifetimes:** 15 minutes for the access token and 7 days for the refresh token. Both
  are configurable through `Settings` and env vars.
- **Revocation:** a `refresh_tokens` table records each issued refresh token by its
  `jti`. Rotation and logout revoke it, and a revoked or unknown token is rejected.
- **Libraries:** `PyJWT` for tokens and `bcrypt` (used directly) for password hashing.
- **Seeded user:** exactly one, taken from `SEED_USER_EMAIL` / `SEED_USER_PASSWORD`
  (`.env.example` placeholder: `admin@example.com`).
- **Testing scope:** backend pytest only. There are no frontend tests, no Playwright or
  E2E harness, and no dev-server testing. Backend `e2e` ACs are proven through the
  real HTTP surface (FastAPI `TestClient` against the app with a real database). Frontend
  stories' `e2e` ACs are checked by human review of the diff at verification.

---

## Story S-0003.01 — Default user is seeded
As an operator, I want a default user created automatically from configuration so that
the board can be used without a registration flow.

**Acceptance criteria:**
- [ ] AC-1 [behavior] — On backend startup, if no user with `SEED_USER_EMAIL` exists, one
  is created, and logging in with `SEED_USER_EMAIL` / `SEED_USER_PASSWORD` succeeds.
- [ ] AC-2 [behavior] — Restarting the backend when the seeded user already exists does
  not create a duplicate, does not fail, and does not change the existing password.
- [ ] AC-3 [invariant] — Passwords are stored only as bcrypt hashes. No plaintext password
  is persisted, and no API response includes the password or its hash.
- [ ] AC-4 [invariant] — Seed credentials and the JWT secret come from `Settings`/env and
  are never hardcoded in source (`.env.example` holds only placeholders).
- [ ] AC-5 [e2e] — Against a fresh database, starting the app and calling
  `POST /api/auth/login` with the configured seed credentials returns tokens.

**Success metric:** A fresh `docker compose up` yields a usable login with zero manual DB steps.

## Story S-0003.02 — Log in
As the seeded user, I want to log in with my email and password so that I can access the board.

**Acceptance criteria:**
- [ ] AC-1 [behavior] — `POST /api/auth/login` with valid credentials returns `200` with
  an access token (JWT, `token_type: "bearer"`, 15-minute expiry) in the body. It also
  sets the refresh token as an `httpOnly` cookie (path `/api/auth`, 7-day max-age).
- [ ] AC-2 [behavior] — A wrong password, an unknown email, or an inactive user returns
  `401` with the same generic error message in every case, so callers can't tell which
  emails exist.
- [ ] AC-3 [behavior] — A malformed request body (missing email or password) returns `422`.
- [ ] AC-4 [e2e] — A client can log in via HTTP and use the returned access token on
  `GET /api/auth/me` to get the user's id and email.

**Success metric:** The seeded user can authenticate, and invalid credentials never yield a token.

## Story S-0003.03 — Task API requires authentication
As the product owner, I want every task operation to require a valid access token so that
only authenticated users can read or change tasks.

**Acceptance criteria:**
- [ ] AC-1 [behavior] — Every `/api/tasks` route (list, create, get, update, move, delete)
  returns `401` when the `Authorization: Bearer` header is missing, malformed, expired,
  carries an invalid signature, or holds a refresh token instead of an access token.
- [ ] AC-2 [behavior] — With a valid access token, every `/api/tasks` route behaves
  exactly as it did before this feature.
- [ ] AC-3 [behavior] — `GET /api/health` stays reachable without a token.
- [ ] AC-4 [e2e] — Log in, then create, list, move, and delete a task over HTTP using the
  access token. The same calls without the token are rejected.

**Success metric:** No task data is reachable without a valid access token.

## Story S-0003.04 — Silent token refresh
As a logged-in user, I want my session renewed automatically when the access token
expires so that I'm not interrupted every 15 minutes.

**Acceptance criteria:**
- [ ] AC-1 [behavior] — `POST /api/auth/refresh` with a valid refresh-token cookie returns
  a new access token and sets a new refresh-token cookie (rotation). The previous refresh
  token is revoked.
- [ ] AC-2 [behavior] — Refresh returns `401` and clears the cookie when the refresh token
  is missing, expired, revoked, already rotated (reuse), has an invalid signature, or is
  an access token.
- [ ] AC-3 [behavior] — Frontend: when an API call returns `401`, `lib/api.ts` calls
  refresh once and retries the original request with the new access token. If refresh
  fails, the auth state is cleared and the login screen is shown.
- [ ] AC-4 [behavior] — Frontend: on page load the app calls refresh to restore the
  session. With a valid cookie the board shows without a login prompt. Otherwise the
  login screen shows.
- [ ] AC-5 [e2e] — Over HTTP: log in, refresh using the cookie, use the new access token
  on `/api/tasks`, and confirm the original refresh token is rejected on reuse.

**Success metric:** A user stays logged in across access-token expiry and page reloads for
up to 7 days without re-entering credentials.

## Story S-0003.05 — Log out
As a logged-in user, I want to log out so that my session can't be used anymore.

**Acceptance criteria:**
- [ ] AC-1 [behavior] — `POST /api/auth/logout` revokes the refresh token in the cookie,
  clears the cookie, and returns `204`. It is idempotent: it returns `204` even with no
  cookie or an already-revoked token.
- [ ] AC-2 [behavior] — After logout, `POST /api/auth/refresh` with the old refresh token
  returns `401`.
- [ ] AC-3 [behavior] — Frontend: a logout button in the board header calls logout,
  discards the in-memory access token, and shows the login screen.
- [ ] AC-4 [e2e] — Over HTTP: log in, log out, then show that refresh with the pre-logout
  cookie fails.

**Success metric:** A logged-out session can't be revived without re-entering credentials.

## Story S-0003.06 — Login screen
As the seeded user, I want a login screen so that I can sign in from the browser.

**Acceptance criteria:**
- [ ] AC-1 [behavior] — Unauthenticated users see a login form (email, password, submit)
  built from the existing shadcn/ui primitives, and the board isn't rendered.
- [ ] AC-2 [behavior] — Submitting valid credentials shows the board. Invalid credentials
  show an error toast (`sonner`) and keep the user on the form.
- [ ] AC-3 [invariant] — Components access auth only through an auth hook (like
  `useTasks`). All auth HTTP calls go through `lib/api.ts`, and requests to the auth
  endpoints include credentials so the cookie is sent.
- [ ] AC-4 [e2e] — A user can open the app, log in, see the board, and log out, using the
  running system. Verified by human review at verification (no automated frontend tests,
  per the testing scope).

**Success metric:** The seeded user can complete login → board → logout in the browser.

---

## Out of scope
- Registration/sign-up, password reset or change, email verification, MFA, OAuth/SSO.
- Roles, permissions, per-user task ownership, and user-management UI or endpoints.
- Frontend test runner, Playwright/E2E harness, and dev-server testing.
- A migration tool. The new `users` and `refresh_tokens` tables are created by `create_all`.
