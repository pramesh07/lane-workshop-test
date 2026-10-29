---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-12"
# planned_behaviors — machine-read count of RED→GREEN cycles (B-N). Leave empty to let
# lane infer from B-N labels below; SET it when an AC becomes a regression guard so
# `lane next` knows the remaining count (frontmatter edits need no re-approval).
planned_behaviors: "3"
approved_sha256: "09046aedd8214ac58e1cb72b0be85c37bd04ea67dbe131218894e1d5c12f5b36"
---
## Exec Plan — Task T-change-password-eymo2d
> Authored during planning, before any code. ★GATE where this kind signs the plan — run `lane` and read the step: at `approve-plan` a DEV/SA approves via `lane approve` BEFORE any code (lane writes the stamp). When `lane` says there is no plan gate on this kind, this document is drafted and never signed, and the approved spec is what bounds it. Resolve all ambiguities first either way.

**Will build:** (mapped to each AC)
- AC-1 → new `POST /api/auth/change-password` behind `get_current_user`. On success it returns `TokenOut` and sets the `refresh_token` cookie through the same cookie/body code login uses.
- AC-2 → the handler checks `current_password` with `verify_password` and stores `hash_password(new_password)` on the caller. So login works with the new password and fails with the old one, and the returned access token works on `/api/auth/me` and `/api/tasks`.
- AC-7 (e2e) and AC-3 → every refresh token of the caller that isn't revoked yet gets `revoked_at = now`, and the new refresh token row is added. Other users' rows aren't touched (the update is filtered on `user_id`).
- AC-5 → the hash update, the revocation and the new token row are written in **one** commit in `crud.py`, which rolls back on failure. A failed write leaves the old password and the old sessions working.
- AC-4 → a property of B-1 (hash stored via `security.py`, not the plaintext, differs from before; body is `TokenOut` only). No new log lines.
- AC-6 → already true: `seed_default_user` returns early when the user exists. Locked by a guard test.
**Approach:**
- `app/schemas.py`: `ChangePasswordIn {current_password: str, new_password: str}`. In this task they're plain required strings. The length rule shared with `RegisterIn`, the "must differ" rule and the 422 cases are T-change-password-zm4yrk.
- `app/crud.py`: `change_password(db, user, password_hash, new_jti, expires_at, now) -> RefreshToken`. It sets `user.password_hash`, sets `revoked_at` on the caller's unrevoked `refresh_tokens`, adds the new row, and commits once. On an exception it calls `db.rollback()` and re-raises.
- `app/routers/auth.py`: split `_issue_tokens` so that setting the cookie and building `TokenOut` is a helper shared by login, register, refresh and change-password. Login, register and refresh behave exactly as before. The new handler takes `Depends(get_current_user)` and `Depends(get_now)`, and the clock is the injected port. It returns 400 `"Current password is incorrect"` when `verify_password` fails, because the endpoint must never change a password without it. T-change-password-zm4yrk owns the tests for that path. Otherwise it creates the refresh token (`tokens.create_refresh_token`), persists everything through `crud.change_password`, and returns the cookie and body.
**Boundaries & mocks:** real Postgres through `TestClient`, as in the 0003/0004 tests. Clock: the real clock for these behaviors (no expiry is involved). For AC-5 the failure is real, not a mock: the new token's `jti` is forced to an id another user's existing token already has, so Postgres raises a primary-key violation on the commit.
**Behaviors (TDD order):** B-1 first (tracer bullet), then B-2, B-3 … ; include the `e2e` behavior
- B-1 (AC-1 + AC-2): log in → change → 200, `TokenOut` keys, cookie attributes as login's. Login with the new password → 200, with the old → 401. `/api/auth/me` returns the same user with the new token, and `GET /api/tasks` → 200. Hash ≠ plaintext and ≠ the old hash, and the body has no password keys (AC-4).
- B-2 (AC-7, e2e): two `TestClient` cookie jars logged in as the same user → change from jar 1 → jar 2 refresh → 401, jar 1 refresh → 200, new password login → 200, old → 401, then `POST /api/tasks` and `GET /api/tasks` with the new token succeed. This is what drives the revocation.
- B-3 (AC-5): force the new token's insert to fail (a duplicate `jti`) → the request fails (500), the old password still logs in, the new one doesn't, and the pre-change cookie still refreshes. This drives the single all-or-nothing commit: B-1/B-2's first cut writes in steps.
- Guard (AC-3, `lane red --regression`): two logins for user A plus one login for user B → change A's password → both of A's old cookies → 401, the new cookie → 200, B's cookie → 200.
- Guard (AC-6, `lane red --regression`): seed a user → change their password over HTTP → run `seed_default_user` again with the original password → new password logs in, original → 401.
**PR will contain:**
- `backend/app/schemas.py`, `backend/app/crud.py`, `backend/app/routers/auth.py`
- `backend/tests/T-change-password-eymo2d/`: `test_change_password.py` (B-1, AC-3 guard), `test_change_password_e2e.py` (B-2), `test_change_password_atomic.py` (B-3), `test_change_password_seed.py` (AC-6 guard)
**Open questions / ambiguities:** (MUST be resolved before execution)
- None blocking. Note: the 400 wrong-current-password check ships in this task so the endpoint is never unguarded, but its tests belong to T-change-password-zm4yrk (card slice). Until then it's covered only by review.
**Path:** L (lean, default)
**Escalation signals hit (≥2 → R):** security (credential change + session revocation). That's 1 signal, so L.
**If overriding R→L:** n/a
- [ ] Refactor pass done (on green; tests unchanged) — before PR
