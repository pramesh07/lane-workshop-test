---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-02"
# planned_behaviors — machine-read count of RED→GREEN cycles (B-N). Leave empty to let
# lane infer from B-N labels below; SET it when an AC becomes a regression guard so
# `lane next` knows the remaining count (frontmatter edits need no re-approval).
planned_behaviors: "2"
approved_sha256: "ce66d2a7f441b887d85f0b774be470ce92039249fe275662729f2c43d0782036"
---
## Exec Plan — Task T-auth-82ieun
> Authored during planning, before any code. ★GATE: DEV/SA approve via `lane approve` BEFORE any code (lane writes the stamp). Resolve all ambiguities first.

**Will build:** (mapped to each AC)
- AC-1: `POST /api/auth/logout` in `app/routers/auth.py`. It reads the `refresh_token` cookie and, when the token is valid, revokes its `refresh_tokens` row through a new `crud.revoke_refresh_token`. It returns 204 and clears the cookie, the same way the refresh rejection path does.
- AC-2: logout never fails. A missing, malformed, expired or already-revoked token still returns 204 and clears the cookie.
- AC-3 (frontend, reviewed by you): `api.logout()` in `frontend/src/lib/api.ts` posts to `/api/auth/logout` with credentials, and clears the in-memory access token in a `finally`, so a failed request still clears it. It does NOT call the `onAuthFailure` listeners: a deliberate logout isn't a session failure, and the auth hook in T-auth-9qtrvk sets its own state.
- AC-4 (e2e): login, then logout, then refresh with the pre-logout cookie returns 401.

**Approach:** high-level only — NOT implementation prescription
- The cookie-clearing code is shared with the refresh rejection path (one small helper), so both clear it the same way.
- Expiry is checked loosely here: an expired-but-genuine token is still revoked. Decoding uses the injected clock, but failing to decode just skips the revoke.

**Boundaries & mocks:** (from TSD Boundaries) what's FAKED (network/external services, clock, randomness, filesystem) vs REAL. Each fake = an injected port. Boundaries non-empty ⇒ name the smoke AC that hits the real one in a realistic environment.
- TSD Boundaries: none. Real Postgres and the real clock. Cookies are sent explicitly through the `Cookie` header, as in T-auth-rjoo8l.

**Behaviors (TDD order):** B-1 first (tracer bullet), then B-2, B-3 … ; include the `e2e` behavior. One B-N per behavior that needs NEW code; invariants are asserted in the test of the B-N that creates them
- B-1 (AC-1, plus AC-4 asserted here): after login, logout with the cookie returns 204, `set-cookie` clears `refresh_token` (`Max-Age=0`, `Path=/api/auth`), and the token's row has `revoked_at` set. The e2e is in the same test: refreshing with the pre-logout cookie returns 401. It comes from the same code, so it would pass at RED on its own.
- B-2 (AC-2): logout with no cookie returns 204, logout with a malformed token returns 204, and logging out twice with the same cookie returns 204 both times. B-1's code handles only the valid-cookie path, so these fail at RED.
- AC-3's frontend change lands in B-2's GREEN commit. It has no automated test, by stakeholder decision, and `npm run build` must pass.

**PR will contain:**
- Backend: `backend/app/routers/auth.py` (logout, plus the shared cookie-clear helper) and `backend/app/crud.py` (`revoke_refresh_token`).
- Frontend: `frontend/src/lib/api.ts` (`api.logout`).
- Tests: `backend/tests/T-auth-82ieun/test_logout.py`.

**Open questions / ambiguities:** (MUST be resolved before execution)
- None. The header logout button belongs to T-auth-9qtrvk, as the card says.

**Path:** L (lean, default)
**Escalation signals hit (≥2 → R):** security (session revocation). That's 1, so the path is L.
**If overriding R→L:** n/a
- [ ] Refactor pass done (on green; tests unchanged) — before PR
