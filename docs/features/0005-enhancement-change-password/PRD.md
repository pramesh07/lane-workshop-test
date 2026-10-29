---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-14"
approved_sha256: "85bee696bbf1b8adc907331986ce029161f2f84b03478398fcb0c4ae5d542968"
---
# Mini PRD 0005 — Change password (signed-in user)
> A small, scoped improvement on top of what already ships (LANE §8). Lighter than a full
> product spec: usually one story, no full success-metrics apparatus. Paired with the technical
> document this kind signs next — `lane` names it. If it grows past a couple of stories it has
> outgrown this document: say so when you hand the gate over, and see `lane kinds` for what
> else this repo offers.

**Parent:** 0003 — JWT authentication (login / logout, seeded user), and 0004 — self-service
registration. Both listed "password change" under "Out of scope". This feature adds it on top
of the shipped auth and reuses 0004's password rules.
**Source:** real-usage feedback — once a password is set, there is no way to change it. The
seeded user keeps the password from `SEED_USER_PASSWORD` forever, and a registered user who
picked a weak or leaked password can only ask an operator to edit the database.

---

## Decisions taken in this PRD (confirm or change at the stamp)
- **Who:** only a signed-in user, changing their own password. The request is authenticated
  with the access token (`Authorization: Bearer`), the same as `/api/tasks`.
- **Re-authentication:** the current password is required. A valid access token alone is
  not enough, so an unattended, signed-in browser can't be used to take over the account.
- **Wrong current password:** returns `400` with a clear message, not `401`. The frontend
  treats any `401` as an expired session (refresh, retry, then sign out), so a typo in the
  current password must not log the user out.
- **New password rules:** the same as registration: at least 8 characters and at most 72
  bytes (bcrypt's input limit). The new password must also differ from the current one.
  Breaking any of these returns `422`.
- **Sessions:** a successful change revokes **every** refresh token the user holds, so other
  browsers and devices are signed out at their next refresh. The current browser stays signed
  in: the response issues a fresh access token and a fresh refresh-token cookie, exactly like
  login. Access tokens already issued elsewhere stay valid until they expire (at most 15
  minutes), because access tokens are stateless. That window is accepted.
- **Seeded user:** after a change, restarting the backend doesn't reset the password back to
  `SEED_USER_PASSWORD`. The seed already leaves an existing user's password alone (0003
  S-0003.01 AC-2).
- **Testing scope:** backend pytest only, against the real database through FastAPI
  `TestClient`. This feature adds no frontend unit or component tests. The frontend story's
  `e2e` AC is covered by the QA (acceptance) track's Cypress flow in `qa-automation/`, plus
  the `npm run build` type check.

---

## Story S-0005.01 — Change password over the API
As a signed-in user, I want to change my password by confirming my current one so that I can
replace a weak, default, or leaked password without an operator.

**Acceptance criteria:**
- [ ] AC-1 [behavior] — `POST /api/auth/change-password` with a valid access token and a body
  of `current_password` + `new_password` returns `200`. The user's stored hash is replaced, so
  logging in via `POST /api/auth/login` succeeds with the new password and returns `401` with
  the old one. The response is the same as a successful login: an access token in the body
  (`TokenOut`) and a new refresh token set as the `httpOnly` cookie (path `/api/auth`).
- [ ] AC-2 [behavior] — A wrong `current_password` returns `400` with a clear message. The
  stored password doesn't change and no refresh token is revoked.
- [ ] AC-3 [behavior] — A missing field, a `new_password` shorter than 8 characters or longer
  than 72 bytes, or a `new_password` equal to `current_password` returns `422`. The stored
  password doesn't change.
- [ ] AC-4 [behavior] — Without an access token, or with a missing, malformed, expired, or
  refresh-type token, the endpoint returns `401` and changes nothing (the same rules as
  `/api/tasks`).
- [ ] AC-5 [behavior] — After a successful change, every refresh token the user held before
  the request is revoked: `POST /api/auth/refresh` with any pre-change cookie returns `401`.
  The refresh cookie issued by the change itself works on `/api/auth/refresh`. Other users'
  refresh tokens are untouched.
- [ ] AC-6 [invariant] — The new password is stored only as a bcrypt hash (via
  `app/security.py::hash_password`), checked with `verify_password`, and never returned in
  any response. The password update and the refresh-token revocation are done through
  `app/crud.py`, not inline in the router. The new-password rules are shared with
  `RegisterIn`, not copied.
- [ ] AC-7 [e2e] — Over HTTP against the real app and database: log in as user A in two
  "sessions" (two cookie jars), change A's password from the first, then show that the second
  session's refresh fails, the first session's new cookie refreshes, the new password logs in,
  the old password is rejected, and the new access token works on `/api/tasks`.

**Success metric:** A user can rotate their password in one request, and once it succeeds,
no other browser can renew a session with a pre-change refresh token.

## Story S-0005.02 — Change-password dialog
As a signed-in user in the browser, I want a "Change password" option on the board so that I
can update my password without leaving the app or signing in again.

**Acceptance criteria:**
- [ ] AC-1 [behavior] — The board header has a "Change password" button next to "Log out".
  It opens a dialog with current-password, new-password, and confirm-new-password fields,
  built from the existing shadcn/ui primitives (`Dialog`, `Input`, `Label`, `Button`) and
  matching the login and register forms' look.
- [ ] AC-2 [behavior] — Submitting valid details changes the password, closes the dialog,
  shows a success toast (`sonner`), and leaves the user on the board, still signed in. A
  wrong current password, invalid input, or a server error shows the server's message in an
  error toast and keeps the dialog open with the entered values. A confirm mismatch, a new
  password under 8 characters, or a new password equal to the current one is caught in the
  form before any request is sent.
- [ ] AC-3 [behavior] — While the request is in flight the submit button is disabled, so a
  double click sends one request. Cancelling or closing the dialog clears all three fields.
- [ ] AC-4 [invariant] — Components reach the change only through the `useAuth` hook, which
  is the only caller of the new `api.ts` change-password function. The request is
  bearer-authenticated and sent with credentials so the new refresh cookie is stored, and the
  returned access token replaces the one in `api.ts` module memory. It is never put in
  browser storage.
- [ ] AC-5 [e2e] — Using the running system, a user can log in, open "Change password",
  change it, stay on the board, log out, fail to sign in with the old password, and sign in
  with the new one. Covered by the QA (acceptance) track's Cypress flow in `qa-automation/`;
  this feature adds no frontend tests of its own.

**Success metric:** A signed-in user can go from the board to a changed password and back to
the board in the browser without being signed out.

---

## Out of scope
- Forgot-password / password reset by email, email verification, MFA, OAuth/SSO.
- An admin or operator changing another user's password, and any user-management UI or
  endpoints.
- Revoking access tokens that are already issued (a token denylist), or a "sign out
  everywhere" action separate from a password change.
- Password-strength rules beyond the length limits above, password history, and forced
  periodic rotation.
- Rate limiting or lockout on wrong current-password attempts.
- Frontend unit or component tests in this feature (the QA track's Cypress flow covers the UI).
- Editing `docs/context/*` during the feature (that's a fold after it lands).
