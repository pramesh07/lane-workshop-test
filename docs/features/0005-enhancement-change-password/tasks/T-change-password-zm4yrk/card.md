---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-12"
approved_sha256: "262f82b4132898edcaf38be286ac4061c807798409330d0671f2d7a0eabb1da6"
---
## Task T-change-password-zm4yrk — Reject wrong, invalid, and unauthenticated password changes
**Parent:** story S-0005.01 · feature 0005 (docs/features/0005-enhancement-change-password/ — its PRD.md + TSD.md)
**Slice:** on `POST /api/auth/change-password` (from T-change-password-eymo2d): `400` for a wrong current password, `422` for the new-password rules (the length rule shared with `RegisterIn`, not copied, plus "must differ from current") and malformed bodies, and `401` for a missing or bad access token, checked before the body. Nothing is written on any rejection.
**Acceptance criteria:**
- [ ] AC-1 [behavior]: A wrong `current_password` returns 400 `{detail: "Current password is incorrect"}`. The stored hash is unchanged, the original password still logs in, and the caller's pre-request refresh cookie still refreshes → 200 (no session is revoked).
- [ ] AC-2 [behavior]: New-password length limits return 422 with nothing written: 7 characters rejected, 8 accepted; exactly 72 UTF-8 bytes accepted, 73 bytes rejected, including a multi-byte password under 72 characters but over 72 bytes. Registration's limits behave exactly as before (the rule is shared).
- [ ] AC-3 [behavior]: A `new_password` exactly equal to `current_password` returns 422 with nothing written. One that differs only in letter case is accepted.
- [ ] AC-4 [behavior]: A missing field, a non-string field, an empty `current_password`, or a non-JSON body returns 422 with nothing written.
- [ ] AC-5 [behavior]: No `Authorization` header, a malformed header, an expired access token (via the injected clock), a refresh token used as the bearer, or a token for an inactive user returns 401 with `WWW-Authenticate: Bearer`, and the stored hash is unchanged. An invalid body sent without a token gets 401, not 422.
**End-to-end AC:** AC-6 [e2e] — Over the HTTP client against the real app and Postgres: log in → change with a wrong current password → 400 → change with a 7-character new password → 422 → login with the original password → 200, and the original refresh cookie still refreshes → 200.
**Tests:** AC-1, AC-6, AC-2, AC-3, AC-4, AC-5  ← ordered; first = tracer bullet
**Test scope:** backend/tests/T-change-password-zm4yrk/
**Done =** reviewable PR, all tests pass, links to chain. One PR per task (default).
