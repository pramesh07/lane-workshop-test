---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-05"
approved_sha256: "349bfc6e725deb6ab95c1487f2d567d6205065a07913112810af6ce80d65da70"
---
## Task T-registration-9x89n7 — Register a new account (signed in on success)
**Parent:** story S-0004.01 · feature 0004 (docs/features/0004-enhancement-registration/ — its PRD.md + TSD.md)
**Slice:** backend `POST /api/auth/register` (public): request schema in `app/schemas.py`, the user written through `app/crud.py` with the password hashed via `app/security.py`, then tokens issued through the same path login uses (`TokenOut` body + `refresh_token` cookie). The happy path only; rejections (409/422) are T-registration-0cmw9y.
**Acceptance criteria:**
- [ ] AC-1 [behavior]: `POST /api/auth/register` with a new email and an 8+ character password returns 201 with `{access_token, token_type: "bearer", expires_in}` and sets the `refresh_token` cookie with the same attributes as login (`HttpOnly`, `SameSite=Lax`, `Path=/api/auth`, refresh-lifetime `Max-Age`).
- [ ] AC-2 [behavior]: The registered email is stored trimmed and lower-cased (` Alice@Example.COM ` → `alice@example.com`), and the user is active.
- [ ] AC-3 [invariant]: The stored password is a hash that verifies against the plaintext and isn't the plaintext; the response body has no `password` or `password_hash` key. No log line carries the password or hash, and no registration log event is emitted (PRD decision).
- [ ] AC-4 [behavior]: The new account interoperates with existing auth: `POST /api/auth/login` with the registered credentials → 200; refresh with the cookie issued at registration → 200; logout with it → 204.
**End-to-end AC:** AC-5 [e2e] — Over the HTTP client against the real app and Postgres: register → `GET /api/auth/me` returns the new user's `{id, email}` → `POST /api/tasks` then `GET /api/tasks` with that access token succeed.
**Tests:** AC-1, AC-5, AC-2, AC-3, AC-4  ← ordered; first = tracer bullet
**Test scope:** backend/tests/T-registration-9x89n7/
**Done =** reviewable PR, all tests pass, links to chain. One PR per task (default).
