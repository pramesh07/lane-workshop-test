---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-02"
approved_sha256: "e1c66a95712b6587e1d5073aeec1e891f9f54338953d62edf3482298f7974a5a"
---
## Task T-auth-82ieun — Log out
**Parent:** story S-0003.05 · feature 0003-master-auth (docs/features/0003-master-auth/ — its PRD + TSD)
**Slice:** backend `POST /api/auth/logout` (revoke + clear cookie, always 204); frontend `api.logout()` client function that clears the in-memory token regardless of response. The header button lives in T-auth-9qtrvk (needs the auth hook).
**Acceptance criteria:**
- [ ] AC-1 [behavior]: After login, `POST /api/auth/logout` returns 204 and clears the `refresh_token` cookie.
- [ ] AC-2 [behavior]: Logout with no cookie returns 204; logging out twice returns 204 both times.
- [ ] AC-3 [behavior] (frontend, human-reviewed): `api.logout()` clears the in-memory access token even when the request fails.
**End-to-end AC:** AC-4 [e2e] — Over HTTP: login → logout → refresh with the pre-logout cookie returns 401.
**Tests:** AC-1, AC-4, AC-2  ← ordered; first = tracer bullet. AC-3 verified by human review; build type check must pass.
**Test scope:** backend/tests/T-auth-82ieun/
**Done =** reviewable PR, all tests pass, links to chain. One PR per task (default).
