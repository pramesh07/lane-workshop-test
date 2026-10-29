---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-02"
approved_sha256: "ce6538fd6b3a44e3532a509f4958e6b1cb70cd88737adb990055c56980afd8b9"
---
## Task T-auth-cs6x3u — Log in and current-user endpoint
**Parent:** story S-0003.02 · feature 0003-master-auth (docs/features/0003-master-auth/ — its PRD + TSD)
**Slice:** `refresh_tokens` table, token issue/decode with injectable clock, `POST /api/auth/login` (body token + httpOnly refresh cookie), `GET /api/auth/me`, auth router wired into the app.
**Acceptance criteria:**
- [ ] AC-1 [behavior]: `POST /api/auth/login` with the seeded credentials returns 200 `{access_token, token_type: "bearer", expires_in}` and sets a `refresh_token` cookie with HttpOnly, SameSite=Lax, Path=/api/auth, Max-Age = refresh lifetime.
- [ ] AC-2 [behavior]: Wrong password, unknown email, and inactive user each return 401 with the identical body `{detail: "Invalid email or password"}`.
- [ ] AC-3 [behavior]: Missing email or password returns 422.
- [ ] AC-4 [behavior]: Email match is case-insensitive.
- [ ] AC-5 [behavior]: An access token decodes to the user's `sub`, `type: access`, and `exp` = issue time + configured minutes (controlled clock); tokens with wrong secret, past `exp`, or `type: refresh` are rejected.
- [ ] AC-6 [invariant]: No auth response contains the password or its hash.
**End-to-end AC:** AC-7 [e2e] — Over HTTP: login with seed credentials, then `GET /api/auth/me` with the access token returns `{id, email}`; without a token returns 401.
**Tests:** AC-1, AC-2, AC-3, AC-4, AC-5, AC-6, AC-7  ← ordered; first = tracer bullet
**Test scope:** backend/tests/T-auth-cs6x3u/
**Done =** reviewable PR, all tests pass, links to chain. One PR per task (default).
