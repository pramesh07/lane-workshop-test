---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-05"
approved_sha256: "0d2f999eb6f60c999a205cafaa3bc59dfa1e61722392da349bd5cf2f617d9473"
---
# TSD 0004 — Self-service registration (sign up from the login screen)
> Behavior + contracts ONLY. Never name the library/method/pattern (over-spec = defeats spec-first).
> One section per PRD story. Critic anchors to this as the external executable spec.
> Story IDs are S-0004.nn — the 0004 prefix is what resolves this folder (docs/features/0004-*/),
> so the `## TSD S-0004.nn` header below must match the story ID exactly.

**Grounding:** These are the constraints this TSD follows:
- **From BLUEPRINT and CONSTITUTION:**
  - Routers do HTTP only and call `app/crud.py` for all persistence and commits. The new
    route reuses the existing user-creation and token-issuing paths rather than adding
    parallel ones.
  - Request and response shapes live in `app/schemas.py`, separate from the ORM models.
    The register response reuses the existing token response shape.
  - Passwords are hashed only through `app/security.py`. No password or hash appears in any
    response.
  - The access token lives in `frontend/src/lib/api.ts` module memory. The refresh token
    lives only in the `httpOnly` cookie scoped to `/api/auth`.
  - Components reach auth only through `useAuth`, which is the only caller of the auth
    functions in `lib/api.ts`. Shared UI primitives stay in `components/ui/`, and feature
    components go directly under `components/`.
  - No new tables or columns. The existing `users` table (unique `email`, stored
    lower-cased) is enough, and `create_all` stays the only schema mechanism.
- **From the PRD's decisions:** open sign-up, signed in on success, normalised email, a
  password of 8 characters to 72 bytes, `409` on a duplicate, backend pytest only.

**Boundary-rule change:** `/api/auth/register` joins `login`, `refresh`, and `logout` as a
public `/api/auth` route. `BLUEPRINT.md` gets this in the post-landing fold, not during the
feature.

**No new config.** Registration uses the existing token lifetimes, cookie settings, and JWT
secret from `Settings`.

---

## TSD S-0004.01 — Register an account over the API  (PRD §S-0004.01)
| Aspect | Spec |
|--------|------|
| Interfaces | `POST /api/auth/register`, JSON body `{email: string, password: string}`. Unknown extra fields are ignored. **201** returns the same body as login, `{access_token, token_type: "bearer", expires_in}`, and sets the same `refresh_token` cookie as login (`HttpOnly; SameSite=Lax; Path=/api/auth; Max-Age=<refresh lifetime>`, plus `Secure` when configured). **409** returns `{detail: "An account with this email already exists"}`. **422** uses the API's standard validation-error shape. |
| Data / State | `users`: inserts one row (`email` normalised, `password_hash`, `is_active` = true). `refresh_tokens`: inserts one row for the issued refresh token, exactly as login does. Nothing else is written. |
| Behavior | **Normalise:** trim surrounding whitespace from the email, then lower-case it. **Validate** (any failure → 422, nothing written): the normalised email is 1–320 characters, contains no whitespace, has exactly one `@`, a non-empty local part, and a domain part containing at least one `.` with non-empty labels on both sides; the password is at least 8 characters and at most 72 bytes when UTF-8 encoded; both fields are present and are strings. **Duplicate:** if a user with the normalised email already exists (case-insensitive, active or not) → 409, and the existing row is unchanged. Two concurrent registrations of the same new email produce exactly one user: one gets 201 and the other 409, never a 500. **Success:** store a one-way, salted, adaptive hash of the password (never the plaintext), then issue tokens exactly as a successful login would. The issued access token works on `GET /api/auth/me` and `/api/tasks`. Login with the same credentials, and refresh and logout with the issued cookie, behave as specified in TSD 0003. Neither the password nor its hash appears in any response or log line. |
| Access | Public. Not behind the access-token dependency. |
| Boundaries | Clock (token issue and expiry), injected as in TSD 0003. |
| Tests | **unit:** the email normaliser and validator. Accepts `a@b.co` and ` Alice@Example.COM ` (normalised to `alice@example.com`). Rejects empty, no `@`, two `@`, empty local part, a domain with no `.`, a domain with an empty label (`a@b.`, `a@.b`), inner whitespace, and 321 characters. Password limits: rejects 7 characters, accepts 8, accepts exactly 72 bytes, rejects 73 bytes (including a multi-byte case that is under 72 characters but over 72 bytes). **integration:** register → 201, body shape, cookie attributes, one `users` row with a lower-cased email and a hash that isn't the plaintext, one `refresh_tokens` row; response body has no `password` or `password_hash` key. Duplicate of an existing user with different case and padding → 409, user count unchanged, existing hash unchanged. Each validation case above → 422, user count unchanged. Missing field and non-JSON body → 422. A duplicate that slips past the existence check and hits the database's unique constraint → 409 (simulate it by inserting the row between the check and the write, or by calling the write path directly). Register, then `POST /api/auth/login` with the same credentials → 200. Register, then refresh with the issued cookie → 200, then logout → 204. **e2e:** over the HTTP client against the real app and Postgres: register → `GET /api/auth/me` returns `{id, email}` for the new user → `POST /api/tasks` then `GET /api/tasks` with that token succeed. |

## TSD S-0004.02 — Sign-up screen  (PRD §S-0004.02)
| Aspect | Spec |
|--------|------|
| Interfaces | **`lib/api.ts`:** a new `register(email, password)` that posts to `/api/auth/register` through the existing auth-route path (credentials included). On success it stores the access token in module memory exactly like `login`. On failure it throws an `Error` whose message is readable text (see Behavior). **`useAuth`:** gains `register(email, password)`. On success it loads the current user and moves to `authenticated`, the same as `login`. It remains the only caller of the auth functions in `api.ts`. **New `register-form.tsx`** feature component in `frontend/src/components/`, built from the existing `ui/` primitives (Card, Label, Input, Button). The unauthenticated view in `App.tsx` switches between the login form and the register form. |
| Data / State | In-component state only: the current mode (sign in or create account) and the form fields. The confirm-password value is never sent to the API. Nothing goes to browser storage. |
| Behavior | Unauthenticated users see the sign-in form by default, with a control to switch to "Create account", and the register form has a control to switch back. The register form has email (`type=email`, `autocomplete=username`), password, and confirm-password fields (`autocomplete=new-password`). **Before sending:** if the passwords differ, or the password is under 8 characters, show an error toast and send no request. **While submitting:** the form is disabled. **On success:** the board shows with no second login. **On failure:** show an error toast and stay on the form with the email kept and both password fields cleared. The toast text is the server's `detail` when it's a string (so the 409 message shows as-is). When `detail` isn't a string (the 422 validation shape), show a fixed readable message, such as "Please check your email and password", never a raw object or `[object Object]`. The login form's own behavior doesn't change. |
| Access | Any visitor who isn't authenticated. |
| Boundaries | none |
| Tests | **No automated tests** (stakeholder decision: no frontend runner, Playwright, or dev-server testing). Verified by human review of the diff against this section, including the conventions in the Grounding list (no `api.*` calls from components, no browser storage, `@/` imports). The type check (`tsc -b` via `npm run build`) must pass. |
