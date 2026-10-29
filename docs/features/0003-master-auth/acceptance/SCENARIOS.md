---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-02"
approved_sha256: "aab7126ed4a595b5f9628722f53e475541dcef724ac503b353968a163c18dbc7"
---
# Scenarios 0003 — Master auth (seeded user, login, token refresh, logout, protected task API)
> QA's first stamp: WHAT will be accepted, fixed before any test exists. Every scenario comes
> from the frozen spec below — never from what the code happens to do. The acceptance lives
> inside the feature and is done on QA's own branch: the three documents, the screenshots and
> the e2e tests reach the feature branch in ONE QA PR. Editing this file after the stamp
> reopens it.

## Frozen spec
> Written by lane at `lane accept`: the snapshot of each task of this feature, as it was
> frozen when that task started, with its hash. lane re-reads every line at each stamp and
> at `lane ready` — a snapshot that moved means these scenarios answer a spec that is gone.
- `docs/features/0003-master-auth/tasks/T-auth-82ieun/snapshot-TSD.md` — sha256 73d749e039cbff247eb52434ca0e91ab1188ae847f0dab287d54c93e8ca6fd7d
- `docs/features/0003-master-auth/tasks/T-auth-9qtrvk/snapshot-TSD.md` — sha256 16437bf68945240a5b63f89954a46edc594af1ade9bd954ee4e64854bdab5a96
- `docs/features/0003-master-auth/tasks/T-auth-cs6x3u/snapshot-TSD.md` — sha256 57f8434dfea7a001b82292cfa6c0b75bc3a588f8b6e70096176e4acb17d77b0e
- `docs/features/0003-master-auth/tasks/T-auth-h4t16t/snapshot-TSD.md` — sha256 ae4750b89f559b243f8b5c828cee9a2547d290ecb164b7fc3a4644fc9ab030c8
- `docs/features/0003-master-auth/tasks/T-auth-rjoo8l/snapshot-TSD.md` — sha256 6d0501dd12b9d980ad0c9d0c0390e89ed9491dfc05e9040ae47191028d0e2b76
- `docs/features/0003-master-auth/tasks/T-auth-symnbg/snapshot-TSD.md` — sha256 a2d8b88d0a4bf7936ffa40d6dbf0016a1a5dc57c04a90d670ea9931de1b3ebaa

## Scenarios
> One per rule of the frozen spec a user can observe, each with its test case. Keep the SC-n
> ids: the exploration and the results refer to them.
- SC-1 Default user seeded on first start — from: T-auth-h4t16t (S-0003.01) seed creates user — steps: with an empty `users` table and both seed settings set, start the backend; `POST /api/auth/login` with the seed email and password — expected: 200 with an access token; `users` holds exactly 1 row, email stored lowercased, `password_hash` ≠ the plaintext password
- SC-2 Re-seeding is a no-op — from: T-auth-h4t16t (S-0003.01) existing user untouched, safe to run twice — steps: note the seed user's `password_hash`; restart the backend (also with the seed email in different casing) — expected: still exactly 1 user; `password_hash` unchanged
- SC-3 Empty seed settings skip with a warning — from: T-auth-h4t16t (S-0003.01) either setting empty — steps: start the backend on an empty `users` table with the seed password (then, separately, the seed email) empty — expected: startup succeeds with no error; a warning is logged; `users` stays at 0 rows
- SC-4 Successful login — from: T-auth-cs6x3u (S-0003.02) 200 body + cookie + row — steps: `POST /api/auth/login` with the seed credentials — expected: 200 `{access_token, token_type: "bearer", expires_in}` with `expires_in` = `ACCESS_TOKEN_EXPIRE_MINUTES` × 60; `Set-Cookie: refresh_token=…; HttpOnly; SameSite=Lax; Path=/api/auth; Max-Age=<refresh lifetime>` (+ `Secure` when configured); one new `refresh_tokens` row for the user; no password or hash anywhere in the response
- SC-5 Email is case-insensitive — from: T-auth-cs6x3u (S-0003.02) case-insensitive match — steps: log in with the seed email in UPPER/mixed case and the right password — expected: 200, same as SC-4
- SC-6 Bad credentials are indistinguishable — from: T-auth-cs6x3u (S-0003.02) unknown email / wrong password / inactive user — steps: log in with (a) an unknown email, (b) the seed email + wrong password, (c) an inactive user's correct credentials — expected: all three return 401 with the byte-identical body `{"detail": "Invalid email or password"}`; no cookie set, no `refresh_tokens` row added
- SC-7 Malformed login body — from: T-auth-cs6x3u (S-0003.02) 422 — steps: `POST /api/auth/login` with `{email}` only, then `{password}` only — expected: 422 each time
- SC-8 Who am I — from: T-auth-cs6x3u (S-0003.02) `GET /api/auth/me` — steps: call `me` with the access token from SC-4, then with no token and with a garbage token — expected: 200 `{id, email}` (no other fields); 401 for both invalid calls
- SC-9 Task API refuses unauthenticated calls — from: T-auth-symnbg (S-0003.03) all 7 routes — steps: call list, create, `export`, get, update, move, delete under `/api/tasks` with no `Authorization` header — expected: each returns 401 `{"detail": "Not authenticated"}` with header `WWW-Authenticate: Bearer`
- SC-10 Task API refuses bad tokens — from: T-auth-symnbg (S-0003.03) invalid-token cases — steps: call `GET /api/tasks` with: `Basic` scheme, a malformed token, a wrongly signed token, an expired access token, a refresh token used as access, a token for a deleted user, a token for an inactive user — expected: 401 `{"detail": "Not authenticated"}` with `WWW-Authenticate: Bearer` in every case
- SC-11 Task API works when authenticated — from: T-auth-symnbg (S-0003.03) behaves as before — steps: with a valid access token: create a task → list → move it → delete it; then repeat the list without a token — expected: each authenticated call returns the same status and shape as before auth existed; the created task appears in the list and is gone after delete; the tokenless list returns 401
- SC-12 Health stays public — from: T-auth-symnbg (S-0003.03) `/api/health` unchanged — steps: `GET /api/health` with no token — expected: 200
- SC-13 Refresh rotates the token — from: T-auth-rjoo8l (S-0003.04) success + rotation — steps: log in; `POST /api/auth/refresh` with the cookie; use the new access token on `GET /api/tasks` — expected: refresh returns 200 with the login body shape and a new `refresh_token` cookie; the new access token gets 200 on `/api/tasks`; the presented `jti` now has `revoked_at` set and a new row exists
- SC-14 Reusing a rotated refresh token fails — from: T-auth-rjoo8l (S-0003.04) revoked/rotated → 401 — steps: after SC-13, call refresh again with the ORIGINAL cookie — expected: 401 `{"detail": "Invalid refresh token"}` and the cookie cleared (`Max-Age=0`, `Path=/api/auth`)
- SC-15 Invalid refresh cookies — from: T-auth-rjoo8l (S-0003.04) refresh validity rules — steps: call refresh with: no cookie, a malformed token, a wrongly signed token, an expired refresh token, an access token placed in the cookie, a valid token for a now-inactive user — expected: 401 `{"detail": "Invalid refresh token"}` with the cookie cleared in every case
- SC-16 Logout revokes the session — from: T-auth-82ieun (S-0003.05) valid cookie revoked — steps: log in; `POST /api/auth/logout`; then call refresh with the pre-logout cookie — expected: logout returns 204 and clears the cookie; the `refresh_tokens` row has `revoked_at` set; the refresh returns 401
- SC-17 Logout never errors — from: T-auth-82ieun (S-0003.05) missing/invalid/already revoked → 204 — steps: call logout with no cookie, with a garbage cookie, and twice in a row with the same cookie — expected: 204 every time, no error body
- SC-18 App load: no session shows login only — from: T-auth-9qtrvk (S-0003.06) + T-auth-rjoo8l (S-0003.04 b) — steps: in a fresh browser with no cookie, open the app — expected: a neutral loading state briefly, then only the login form (email, password, submit); no board, and no `/api/tasks` request is made
- SC-19 Login from the UI — from: T-auth-9qtrvk (S-0003.06) submit + authenticated view — steps: enter the seed credentials and submit — expected: the form is disabled while the request is in flight; then the board shows with a logout button in its header and the tasks load
- SC-20 Bad credentials in the UI — from: T-auth-9qtrvk (S-0003.06) error toast — steps: submit the seed email with a wrong password — expected: an error toast appears; the login form stays with the email still filled in; the board does not show
- SC-21 Session survives reload — from: T-auth-rjoo8l (S-0003.04 b) refresh on load; T-auth-9qtrvk no browser storage — steps: after SC-19, reload the page; inspect localStorage/sessionStorage — expected: the board shows again without logging in; no access token is stored in localStorage or sessionStorage
- SC-22 Silent refresh on an expired access token — from: T-auth-rjoo8l (S-0003.04 a) 401 → one refresh → retry — steps: logged in, wait past the access token lifetime (or shorten it), then perform a task action (e.g. create a task) — expected: the action succeeds with no visible interruption; the network shows the 401, exactly one `/api/auth/refresh`, then the retried call succeeding; concurrent failing calls share that single refresh
- SC-23 Failed refresh logs the user out — from: T-auth-rjoo8l (S-0003.04 a) + T-auth-9qtrvk (S-0003.06) — steps: logged in, revoke the session server-side (log out in another tab), wait for the access token to expire, then perform a task action — expected: the refresh returns 401 and the app goes to the login screen; the action is not retried in a loop
- SC-24 CSV export while logged in — from: T-auth-rjoo8l (S-0003.04 c) export uses the authenticated client — steps: logged in, trigger CSV export (also once after the access token has expired) — expected: the CSV downloads both times; no 401 reaches the user
- SC-25 Logout from the UI — from: T-auth-82ieun (S-0003.05) frontend logout — steps: logged in, click the header logout button; then reload the page — expected: the login screen shows right away; after the reload the login screen still shows (the session was revoked)
