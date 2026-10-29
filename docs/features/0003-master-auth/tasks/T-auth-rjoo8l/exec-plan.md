---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-02"
# planned_behaviors — machine-read count of RED→GREEN cycles (B-N). Leave empty to let
# lane infer from B-N labels below; SET it when an AC becomes a regression guard so
# `lane next` knows the remaining count (frontmatter edits need no re-approval).
planned_behaviors: "2"
approved_sha256: "c3afd7ade63f4fde5c5a8d213746d0eacd74e5f9b8aabe652587040625324951"
---
## Exec Plan — Task T-auth-rjoo8l
> Authored during planning, before any code. ★GATE: DEV/SA approve via `lane approve` BEFORE any code (lane writes the stamp). Resolve all ambiguities first.

**Will build:** (mapped to each AC)
- AC-1: `POST /api/auth/refresh` in `app/routers/auth.py`. It reads the `refresh_token` cookie, checks the token (signature, `type` = refresh, expiry against the injected clock via `get_now`), checks that its `jti` row exists and isn't revoked, and checks that the user is active. On success it rotates the token: revokes the old `jti` and inserts a new row in one crud transaction. Then it returns the login body shape and sets the new cookie, reusing login's token-issuing helper.
- AC-2, AC-3: any failure returns 401 `{"detail": "Invalid refresh token"}` and clears the cookie (`Max-Age=0`, `Path=/api/auth`).
- AC-4 (frontend, reviewed by you, no automated test) in `frontend/src/lib/api.ts`:
  - **Token storage:** the access token lives in a module variable, never in local or session storage.
  - **Task calls:** every task call, including the CSV export, sends `Authorization: Bearer`.
  - **Auth calls:** `/api/auth/*` calls send `credentials: "include"` so the cookie goes along.
  - **401 handling:** a 401 starts one refresh, shared by any calls failing at the same time, then retries the original call once. If the refresh fails, the token is cleared and anyone who subscribed with `onAuthFailure(cb)` is notified.
  - **New exports:** `api.login`, `api.refresh` and `api.me` (T-auth-9qtrvk's `useAuth` will call these), plus a `UserInfo` type in `types.ts`.
- AC-5 (e2e): over HTTP, login → refresh → the new access token works on `/api/tasks` → the old refresh token is rejected.

**Approach:** high-level only — NOT implementation prescription
- New crud functions: get a refresh token by `jti`, and rotate one (revoke the old row and insert the new one, then commit). The router never commits.
- The cookie is read with FastAPI's `Cookie` parameter. The failure response clears the cookie on the response it returns.

**Boundaries & mocks:** (from TSD Boundaries) what's FAKED (network/external services, clock, randomness, filesystem) vs REAL. Each fake = an injected port. Boundaries non-empty ⇒ name the smoke AC that hits the real one in a realistic environment.
- **Clock:** faked only for the expired-token case, by overriding `get_now` to now + 8 days.
- **Smoke test:** the AC-5 e2e test uses the real clock, real login and real Postgres.
- **Cookies in tests:** the test client keeps cookies between calls. Specific tokens are sent explicitly through the `Cookie` header.

**Behaviors (TDD order):** B-1 first (tracer bullet), then B-2, B-3 … ; include the `e2e` behavior. One B-N per behavior that needs NEW code; invariants are asserted in the test of the B-N that creates them
- B-1 (AC-1): login, then refresh with the cookie returns 200 with the login body shape. The new access token works on `GET /api/tasks`, and `set-cookie` holds a new `refresh_token` value that's different from the original. In the database, the original `jti` now has `revoked_at` set, and a second row exists.
- B-2 (AC-2, AC-3, plus AC-5 asserted here): presenting the pre-rotation token after a rotation returns 401 `{"detail": "Invalid refresh token"}`, and its `set-cookie` clears `refresh_token` (`Max-Age=0`, `Path=/api/auth`). The same 401 and cleared cookie come back for: no cookie, a malformed token, a wrong signature, an expired token (clock override), an access token in the cookie, and an inactive user. Plus the e2e flow. B-1's code doesn't check revocation, so the reuse case fails at RED. All of these share one failure path, which is why they're one behavior.
- The frontend AC-4 change lands in B-2's GREEN commit: GREEN is the only way lane accepts source changes. It has no automated test, by stakeholder decision. `npm run build` (the type check) has to pass before that GREEN.

**PR will contain:**
- Backend: `backend/app/routers/auth.py` (refresh endpoint) and `backend/app/crud.py` (get/rotate refresh token).
- Frontend: `frontend/src/lib/api.ts` and `frontend/src/types.ts`.
- Tests: `backend/tests/T-auth-rjoo8l/test_refresh.py`.

**Open questions / ambiguities:** (MUST be resolved before execution)
- **Tokens in other tabs:** a rotated token that's reused is rejected, but this doesn't revoke the user's other tokens (no reuse-detection family). Not in the TSD, so out of scope.
- **Board still broken:** until T-auth-9qtrvk adds the login screen, nothing calls `api.login`, so the board still gets 401s after this task. That's expected.

**Path:** L (lean, default)
**Escalation signals hit (≥2 → R):** security (session tokens). That's 1, so the path is L.
**If overriding R→L:** n/a
- [ ] Refactor pass done (on green; tests unchanged) — before PR
