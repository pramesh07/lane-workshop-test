---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-12"
approved_sha256: "3095457aba70e292c43c0c3abd147a8ec61a048e094becddb18f922f8c3571f4"
---
## Task T-change-password-eymo2d — Change the password and sign out other sessions
**Parent:** story S-0005.01 · feature 0005 (docs/features/0005-enhancement-change-password/ — its PRD.md + TSD.md)
**Slice:** backend `POST /api/auth/change-password` (behind the existing access-token dependency): request schema in `app/schemas.py`, current password checked and new one hashed via `app/security.py`, the password update plus revocation of every prior refresh token of the caller done through `app/crud.py` as one all-or-nothing write, then tokens issued through the same path login uses (`TokenOut` body + `refresh_token` cookie). The happy path and its session effects only; rejections (400/401/422) are T-change-password-zm4yrk.
**Acceptance criteria:**
- [ ] AC-1 [behavior]: Logged in, `POST /api/auth/change-password` with the right `current_password` and a valid, different `new_password` returns 200 with `{access_token, token_type: "bearer", expires_in}` and sets the `refresh_token` cookie with the same attributes as login (`HttpOnly`, `SameSite=Lax`, `Path=/api/auth`, refresh-lifetime `Max-Age`).
- [ ] AC-2 [behavior]: After the change, `POST /api/auth/login` with the new password → 200 and with the old password → 401. The returned access token works on `GET /api/auth/me` (same user) and `/api/tasks`.
- [ ] AC-3 [behavior]: Every refresh token the caller held before the change is revoked: with the user logged in twice (two cookies), both pre-change cookies → 401 on `POST /api/auth/refresh`, and the cookie from the change response → 200. A second user's refresh cookie still refreshes → 200.
- [ ] AC-4 [invariant]: The stored password is a hash that verifies against the new plaintext, isn't the plaintext, and differs from the pre-change hash. The response body has no `password`, `current_password`, `new_password`, or `password_hash` key. No log line carries a password or hash.
- [ ] AC-5 [invariant]: The success writes are all-or-nothing: if the write fails partway (e.g. issuing the new refresh token fails), the old password still logs in, the new one doesn't, and the pre-change refresh cookie still refreshes.
- [ ] AC-6 [behavior]: A seeded user who changes their password keeps it after the seed runs again: login with the new password → 200, with `SEED_USER_PASSWORD` → 401.
**End-to-end AC:** AC-7 [e2e] — Over the HTTP client against the real app and Postgres, with two separate cookie jars: log in as the same user in both → change the password from the first → the second jar's refresh → 401, the first jar's refresh → 200, login with the new password → 200, with the old → 401, and `POST /api/tasks` then `GET /api/tasks` with the new access token succeed.
**Tests:** AC-1, AC-7, AC-2, AC-3, AC-4, AC-5, AC-6  ← ordered; first = tracer bullet
**Test scope:** backend/tests/T-change-password-eymo2d/
**Done =** reviewable PR, all tests pass, links to chain. One PR per task (default).
