## TSD S-0003.03 — Task API requires authentication  (PRD §S-0003.03)
| Aspect | Spec |
|--------|------|
| Interfaces | Every route under `/api/tasks` (list, create, `export`, get, update, move, delete) now needs `Authorization: Bearer <access token>`. Failures return **401** `{detail: "Not authenticated"}` with `WWW-Authenticate: Bearer`. Request and response shapes for valid calls don't change. `GET /api/health` doesn't change and stays public. |
| Data / State | none new |
| Behavior | A request is rejected with 401 when the header is missing, isn't `Bearer`, or the token is malformed, expired, wrongly signed, has `type` ≠ `access`, or names a user who no longer exists or is inactive. Otherwise the route behaves exactly as before. The check applies at the router level, so a future `/api/tasks` route is covered automatically. |
| Access | Any authenticated active user. Tasks stay globally shared. There's no per-user scoping. |
| Boundaries | Clock (token expiry), as in S-0003.02. |
| Tests | **integration:** for each of the 7 task routes, no token gives 401; for one representative route, each invalid-token case above gives 401, including an expired token from a controlled clock and a refresh token used as an access token; `/api/health` without a token gives 200. The existing task tests are updated to send a valid token and keep passing. **e2e:** log in → create → list → move → delete over HTTP with the token; the same list call without a token gives 401. |
