---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-02"
approved_sha256: "f4b9bef376bb8a0695f1f82ec30fe40fd8d0416d78a42707ae06ab455c96d4a0"
---
## Task T-auth-symnbg — Protect all task routes
**Parent:** story S-0003.03 · feature 0003-master-auth (docs/features/0003-master-auth/ — its PRD + TSD)
**Slice:** router-level access-token dependency on `/api/tasks` (all 7 routes incl. `/export`), 401 with `WWW-Authenticate: Bearer`; existing CSV export tests updated to authenticate.
**Acceptance criteria:**
- [ ] AC-1 [behavior]: Each of the 7 `/api/tasks` routes returns 401 `{detail: "Not authenticated"}` with no Authorization header.
- [ ] AC-2 [behavior]: A task route returns 401 for: non-Bearer scheme, malformed token, expired token (controlled clock), wrong signature, a refresh token, a token for an inactive user.
- [ ] AC-3 [behavior]: With a valid access token, task routes behave exactly as before (existing export tests pass once authenticated).
- [ ] AC-4 [behavior]: `GET /api/health` returns 200 without a token.
**End-to-end AC:** AC-5 [e2e] — Over HTTP: login → create → list → move → delete with the token; list without a token is 401.
**Tests:** AC-1, AC-2, AC-4, AC-3, AC-5  ← ordered; first = tracer bullet
**Note:** After this task merges, the frontend can't load tasks until T-auth-rjoo8l + T-auth-9qtrvk land (expected mid-feature state).
**Test scope:** backend/tests/T-auth-symnbg/
**Done =** reviewable PR, all tests pass, links to chain. One PR per task (default).
