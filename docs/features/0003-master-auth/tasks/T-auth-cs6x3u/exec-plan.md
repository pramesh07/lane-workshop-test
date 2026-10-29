---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-02"
# planned_behaviors — machine-read count of RED→GREEN cycles (B-N). Leave empty to let
# lane infer from B-N labels below; SET it when an AC becomes a regression guard so
# `lane next` knows the remaining count (frontmatter edits need no re-approval).
planned_behaviors: "4"
approved_sha256: "a4a2707e90f9af8eadaba0d10463e4b1ff745836fd1778b4cb2f29d236a08a68"
---
## Exec Plan — Task T-auth-cs6x3u
> Authored during planning, before any code. ★GATE: DEV/SA approve via `lane approve` BEFORE any code (lane writes the stamp). Resolve all ambiguities first.

**Will build:** (mapped to each AC)
- AC-1, AC-3, AC-4: a new auth router (`app/routers/auth.py`) with `POST /api/auth/login`, included in the app. It has `LoginIn` and `TokenOut` schemas. A `RefreshToken` ORM model (`refresh_tokens` table, matching the TSD columns), with a crud function to insert one. Login returns the access token in the body and sets the refresh token as an `httpOnly` cookie.
- AC-2, AC-6: one generic 401 for an unknown email, a wrong password, or an inactive user. `verify_password` returns False instead of raising on input bcrypt rejects (passwords over 72 bytes), so a long password gets a 401, not a 500. Responses only ever use schemas that have no password field.
- AC-5: a token module (`app/tokens.py`) that issues and decodes access and refresh tokens with the claims `sub`, `type`, `iat`, `exp`, plus `jti` on refresh tokens. The current time is injected, and decoding checks the signature, expiry against that injected time, and `type`. Issuing refuses an empty `JWT_SECRET` (this settles the question from T-auth-h4t16t).
- AC-7: `GET /api/auth/me`, behind a reusable "current user" dependency. It reads `Authorization: Bearer` and returns 401 `{detail: "Not authenticated"}` with `WWW-Authenticate: Bearer`. T-auth-symnbg reuses this same dependency on `/api/tasks`.
- Dependency: `PyJWT` (pinned), per the PRD decision.

**Approach:** high-level only — NOT implementation prescription
- The router does HTTP only. User lookup and the refresh-token insert go through `crud.py`, which does the commit.
- **Clock:** a small injectable time source. The token functions take it as a parameter, and the HTTP layer gets it through a FastAPI dependency that tests replace with `app.dependency_overrides`.

**Boundaries & mocks:** (from TSD Boundaries) what's FAKED (network/external services, clock, randomness, filesystem) vs REAL. Each fake = an injected port. Boundaries non-empty ⇒ name the smoke AC that hits the real one in a realistic environment.
- **Clock:** faked only in the B-3 unit tests, which pass a fixed time. Everything else uses the real clock.
- **Postgres and hashing:** both real.
- **Smoke test:** B-4 (AC-7) runs login → `me` over the HTTP client with the real clock and real Postgres. The user it logs in as is seeded by the app's own startup, which also covers the end-to-end check deferred from T-auth-h4t16t.
- **Test setup:** an autouse fixture in this task's test module sets `settings.jwt_secret` with monkeypatch and empties `refresh_tokens` and `users`.

**Behaviors (TDD order):** B-1 first (tracer bullet), then B-2, B-3 … ; include the `e2e` behavior. One B-N per behavior that needs NEW code; invariants are asserted in the test of the B-N that creates them
- B-1 (AC-1, plus AC-3 and AC-4 asserted in the same test): valid login returns 200 with the body shape and `expires_in` = 900. The cookie has `HttpOnly`, `SameSite=Lax`, `Path=/api/auth` and `Max-Age` = 604800, and one `refresh_tokens` row exists. A missing field returns 422, and a mixed-case email logs in. AC-3 and AC-4 come from the same code as B-1, so on their own they would already pass at RED. That's why they're asserted here instead of getting their own cycles.
- B-2 (AC-2, plus the AC-6 invariant): a wrong password, an unknown email, an inactive user, and a password over 72 bytes each return 401 with the identical body, and no response contains the password or hash.
- B-3 (AC-5, unit, fixed clock): an access token decodes to the right `sub`, `type` and `exp`. A token with a different secret, one past `exp` at the injected time, or one of type `refresh` is rejected. Issuing with an empty secret raises.
- B-4 (AC-7, e2e/smoke): the app starts and seeds the user, login works, and `me` with the token returns `{id, email}`. `me` without a token returns 401 with the `WWW-Authenticate: Bearer` header.

**PR will contain:**
- New backend files:
  - `backend/app/tokens.py`: the token functions.
  - `backend/app/routers/auth.py`: the auth router.
- Edited backend files:
  - `backend/app/models.py`: adds `RefreshToken`.
  - `backend/app/crud.py`: the refresh-token insert.
  - `backend/app/schemas.py`: `LoginIn` and `TokenOut`.
  - `backend/app/security.py`: the safe verify.
  - `backend/app/main.py`: includes the auth router.
- Dependencies: `backend/pyproject.toml` and `uv.lock` add `PyJWT`.
- Tests: `backend/tests/T-auth-cs6x3u/test_login.py`.

**Open questions / ambiguities:** (MUST be resolved before execution)
- **Empty `JWT_SECRET`:** issuing tokens refuses an empty secret, so login returns 500 when it's unset. The app still starts. This is my proposal; raise an objection if startup should fail instead.
- **CORS:** `allow_credentials=True` is already set in `main.py`, so no change is needed for the cookie.

**Path:** L (lean, default)
**Escalation signals hit (≥2 → R):** security (credential handling). That's 1, so the path is L.
**If overriding R→L:** n/a
- [ ] Refactor pass done (on green; tests unchanged) — before PR
