---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-02"
approved_sha256: "73f16a23cdd72f8a7d11c43d0eb708db97f2981428e08175a6c0987d3bc97397"
---
# TSD 0003 — JWT authentication (login / logout, seeded user)
> Behavior + contracts ONLY. Never name the library/method/pattern (over-spec = defeats spec-first).
> One section per PRD story. Critic anchors to this as the external executable spec.
> Story IDs are S-<FEAT>.nn — the <FEAT> prefix is what resolves this folder (docs/features/<FEAT>-*/),
> so the `## TSD S-<FEAT>.nn` header below must match the story ID exactly.

**Grounding:** These are the constraints this TSD follows:
- **From BLUEPRINT and CONSTITUTION:**
  - Routers do HTTP only and call `app/crud.py` for all persistence and commits.
  - Request and response shapes in `app/schemas.py` are kept separate from the ORM models.
  - All config comes from `app/config.py::Settings` and env vars.
  - Frontend components get data only through hooks, and those hooks are the only
    callers of `frontend/src/lib/api.ts`.
  - Shared UI primitives stay in `components/ui/`.
  - Tables are created at startup with no migration tool.
- **From the PRD's decisions:**
  - The access token is held in frontend memory only.
  - The refresh token lives in an `httpOnly` cookie and is rotated and revocable.
  - Access tokens last 15 minutes and refresh tokens 7 days.
  - Testing is backend pytest only, against the real HTTP surface and real Postgres.
    There are no frontend tests.

**Shared config added to `Settings`:**

| Setting | Env var | Default |
|---|---|---|
| JWT signing secret | `JWT_SECRET` | none; `.env.example` holds a placeholder |
| Signing algorithm | `JWT_ALGORITHM` | `HS256` |
| Access-token lifetime | `ACCESS_TOKEN_EXPIRE_MINUTES` | `15` |
| Refresh-token lifetime | `REFRESH_TOKEN_EXPIRE_DAYS` | `7` |
| Seeded user's email | `SEED_USER_EMAIL` | — |
| Seeded user's password | `SEED_USER_PASSWORD` | — |
| Cookie `Secure` flag | `REFRESH_COOKIE_SECURE` | `false`, so local http works |

Docker Compose and `backend/.env.example` gain the matching variables.

**Token claims:**
- Every token carries `sub` (the user id), `type` (`"access"` or `"refresh"`), `iat`,
  and `exp`.
- Refresh tokens also carry a unique `jti`.
- A token whose `type` doesn't match where it's used is treated as invalid.

---

## TSD S-0003.01 — Default user is seeded  (PRD §S-0003.01)
| Aspect | Spec |
|--------|------|
| Interfaces | No new HTTP surface. A seeding step runs during backend startup, after tables are created. The way the app reads seed config from `Settings` must let tests override it. |
| Data / State | New `users` table: `id` (UUID PK), `email` (unique, not null, stored lowercased), `password_hash` (not null), `is_active` (bool, default true), `created_at`. A user's public output shape is `{id, email}`, defined as a schema separate from the ORM model. |
| Behavior | If both seed settings are set and no user with that email exists (case-insensitive), the step creates the user with a one-way, salted, adaptive hash of the password. If the user exists, it does nothing: no duplicate, no password change. If either seed setting is empty, it skips without error and logs a warning. Running it twice is safe. |
| Access | Internal to startup. Not exposed over HTTP. |
| Boundaries | none |
| Tests | **unit:** hashing a password gives a value that isn't the plaintext and verifies against it; a wrong password doesn't verify. **integration:** seeding on an empty `users` table creates 1 user, and seeding again leaves 1 user with an unchanged hash; with the seed settings empty, nothing is created and no error is raised. **e2e:** with the table empty, run the seed and then `POST /api/auth/login` with the seed credentials returns 200. |

## TSD S-0003.02 — Log in  (PRD §S-0003.02)
| Aspect | Spec |
|--------|------|
| Interfaces | `POST /api/auth/login`, JSON body `{email: string, password: string}`. Returns **200** with `{access_token: string, token_type: "bearer", expires_in: <seconds>}` and `Set-Cookie: refresh_token=<jwt>; HttpOnly; SameSite=Lax; Path=/api/auth; Max-Age=<refresh lifetime>` (plus `Secure` when configured). **401** `{detail: "Invalid email or password"}`. **422** for a malformed body. `GET /api/auth/me` with `Authorization: Bearer <access>` returns **200** `{id, email}`, or **401**. |
| Data / State | New `refresh_tokens` table: `jti` (PK), `user_id` (FK → users), `expires_at`, `revoked_at` (nullable), `created_at`. A successful login inserts one row. |
| Behavior | The email is matched case-insensitively. Success requires an existing, active user and a matching password. Unknown email, wrong password, and inactive user all give the identical 401 body. The access token expires `ACCESS_TOKEN_EXPIRE_MINUTES` after issue, and `expires_in` matches that. Password and hash never appear in any response. |
| Access | `login` is public. `me` requires a valid access token. |
| Boundaries | Clock (the current time, used for token issue and expiry). It's injected so tests can control it. |
| Tests | **unit:** an issued access token decodes to the right `sub`/`type`/`exp`; a token signed with a different secret, an expired one, or one of the wrong `type` is rejected. **integration:** successful login returns the body shape, sets the cookie attributes, and creates a `refresh_tokens` row; wrong password, unknown email, and inactive user each return the identical 401; a missing field returns 422; `me` with a login's token returns `{id, email}`. **smoke:** login → `me` over the HTTP client, using the real clock and real Postgres. |

## TSD S-0003.03 — Task API requires authentication  (PRD §S-0003.03)
| Aspect | Spec |
|--------|------|
| Interfaces | Every route under `/api/tasks` (list, create, `export`, get, update, move, delete) now needs `Authorization: Bearer <access token>`. Failures return **401** `{detail: "Not authenticated"}` with `WWW-Authenticate: Bearer`. Request and response shapes for valid calls don't change. `GET /api/health` doesn't change and stays public. |
| Data / State | none new |
| Behavior | A request is rejected with 401 when the header is missing, isn't `Bearer`, or the token is malformed, expired, wrongly signed, has `type` ≠ `access`, or names a user who no longer exists or is inactive. Otherwise the route behaves exactly as before. The check applies at the router level, so a future `/api/tasks` route is covered automatically. |
| Access | Any authenticated active user. Tasks stay globally shared. There's no per-user scoping. |
| Boundaries | Clock (token expiry), as in S-0003.02. |
| Tests | **integration:** for each of the 7 task routes, no token gives 401; for one representative route, each invalid-token case above gives 401, including an expired token from a controlled clock and a refresh token used as an access token; `/api/health` without a token gives 200. The existing task tests are updated to send a valid token and keep passing. **e2e:** log in → create → list → move → delete over HTTP with the token; the same list call without a token gives 401. |

## TSD S-0003.04 — Silent token refresh  (PRD §S-0003.04)
| Aspect | Spec |
|--------|------|
| Interfaces | **Backend:** `POST /api/auth/refresh`, which takes no body and reads the `refresh_token` cookie. Returns **200** with the same body shape as login and sets a new `refresh_token` cookie. **401** `{detail: "Invalid refresh token"}` also clears the cookie (`Max-Age=0`, same path). **Frontend:** `lib/api.ts` keeps the current access token in module memory, never in persistent browser storage. It sends `Authorization: Bearer` on task calls and `credentials: "include"` on `/api/auth/*` calls. |
| Data / State | `refresh_tokens`: a successful refresh sets `revoked_at` on the presented `jti` and inserts a new row. Frontend: the access token is held in memory only. |
| Behavior | **Backend:** a refresh succeeds only if the cookie token is well-formed, correctly signed, `type` = `refresh`, unexpired, its `jti` exists and isn't revoked, and its user is active. Each success rotates the token: the old `jti` is revoked and a new one is issued. Presenting an already revoked or rotated token gives 401. **Frontend:** (a) if a task call returns 401, the client calls refresh once, and if that succeeds it stores the new token and retries the original call once. If refresh fails, it clears the token and tells the auth state the user is logged out. Concurrent 401s share one in-flight refresh. (b) On app load, the auth state calls refresh: success means authenticated and the board shows; failure shows the login screen. (c) CSV export goes through the same authenticated client path. |
| Access | Holder of a valid refresh cookie. |
| Boundaries | Clock (refresh expiry), as in S-0003.02. |
| Tests | **integration (backend):** login then refresh gives 200, a new access token that works on `/api/tasks`, and a rotated cookie; reusing the original cookie gives 401 with the cookie cleared; no cookie, a malformed or wrongly signed token, an expired token (controlled clock), and an access token placed in the cookie each give 401. **e2e (backend):** login → refresh → use the new access token on `/api/tasks` → old refresh token rejected. **Frontend (b)–(c): no automated tests.** They're verified by human review of the diff against this spec. |

## TSD S-0003.05 — Log out  (PRD §S-0003.05)
| Aspect | Spec |
|--------|------|
| Interfaces | **Backend:** `POST /api/auth/logout`, which takes no body and reads the `refresh_token` cookie. It always returns **204** and clears the cookie. **Frontend:** a logout control in the board header, exposed through the auth hook. |
| Data / State | `refresh_tokens`: sets `revoked_at` on the presented `jti`, if it exists and isn't already revoked. |
| Behavior | **Backend:** a valid cookie gets its token revoked. A missing, invalid, or already revoked cookie is still a 204, with no error. **Frontend:** logout calls the endpoint, clears the in-memory access token whatever the response, and shows the login screen. |
| Access | Public, so a stale or expired session can always log out. |
| Boundaries | none |
| Tests | **integration (backend):** login → logout gives 204, a cleared cookie, and a revoked row; logout with no cookie gives 204; logging out twice gives 204 both times. **e2e (backend):** login → logout → refresh with the pre-logout cookie gives 401. **Frontend: no automated tests**, verified by human review. |

## TSD S-0003.06 — Login screen  (PRD §S-0003.06)
| Aspect | Spec |
|--------|------|
| Interfaces | **New `useAuth` hook** in `frontend/src/hooks/`, which exposes `{status: "loading" \| "authenticated" \| "unauthenticated", user, login(email, password), logout()}`. It's the only caller of the auth functions in `lib/api.ts`. **New `login-form.tsx`** feature component in `frontend/src/components/`, built from the existing `ui/` primitives (Card, Label, Input, Button). `App.tsx` chooses what to render based on `status`. |
| Data / State | Auth state lives in the hook. Nothing is persisted to browser storage. |
| Behavior | While `loading`, a neutral loading state shows. While `unauthenticated`, only the login form shows. While `authenticated`, the board shows with a logout button in its header, and the board's task hook mounts only once authenticated. Submitting the form disables it until the request finishes. Bad credentials show an error toast and keep the form with the email still filled in. When the API client signals a failed refresh (S-0003.04a), the app goes to `unauthenticated`. |
| Access | Any visitor sees the login form. Only authenticated users see the board. |
| Boundaries | none |
| Tests | **No automated tests** (stakeholder decision: no frontend runner, Playwright, or dev-server testing). Verified by human review of the diff against this section. The type check (`tsc -b` via the existing build) must pass. |
