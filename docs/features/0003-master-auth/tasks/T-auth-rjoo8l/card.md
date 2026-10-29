---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-02"
approved_sha256: "f2b6c017b3e41e07e616218ec17ab06fb157bff517749514a3fca4804451a682"
---
## Task T-auth-rjoo8l — Refresh with rotation + authenticated API client
**Parent:** story S-0003.04 · feature 0003-master-auth (docs/features/0003-master-auth/ — its PRD + TSD)
**Slice:** backend `POST /api/auth/refresh` with rotation/revocation and cookie clearing on failure; frontend `lib/api.ts` keeps the access token in memory, sends Bearer on task calls and `credentials: "include"` on auth calls, one shared refresh + single retry on 401, signals auth failure to a subscriber, CSV export via the authenticated path; `login`/`refresh` client functions.
**Acceptance criteria:**
- [ ] AC-1 [behavior]: After login, `POST /api/auth/refresh` with the cookie returns 200 with a new access token (usable on `/api/tasks`) and sets a new `refresh_token` cookie.
- [ ] AC-2 [behavior]: Presenting the pre-rotation refresh token again returns 401 `{detail: "Invalid refresh token"}` and clears the cookie.
- [ ] AC-3 [behavior]: Refresh returns 401 (cookie cleared) for: no cookie, malformed, wrong signature, expired (controlled clock), an access token in the cookie.
- [ ] AC-4 [behavior] (frontend, human-reviewed): a 401 on a task call triggers one refresh shared by concurrent callers, retries once on success, and on failure clears the token and notifies the auth subscriber; access token never written to persistent browser storage; export uses the authenticated path.
**End-to-end AC:** AC-5 [e2e] — Over HTTP: login → refresh → new access token works on `/api/tasks` → original refresh token rejected.
**Tests:** AC-1, AC-2, AC-3, AC-5  ← ordered; first = tracer bullet. AC-4 has no automated test (no frontend runner, by stakeholder decision) — verified by human review; `npm run build` type check must pass.
**Test scope:** backend/tests/T-auth-rjoo8l/
**Done =** reviewable PR, all tests pass, links to chain. One PR per task (default).
