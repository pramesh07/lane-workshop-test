---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-05"
approved_sha256: "9ff54671cf5fb01118ec3e7eab91d9d70c15b54b83d2831840b4853a4dd149b1"
---
# Mini PRD 0004 — Self-service registration (sign up from the login screen)
> A small, scoped improvement on top of what already ships (LANE §8). Lighter than a full
> product spec: usually one story, no full success-metrics apparatus. Paired with the technical
> document this kind signs next — `lane` names it. If it grows past a couple of stories it has
> outgrown this document: say so when you hand the gate over, and see `lane kinds` for what
> else this repo offers.

**Parent:** 0003 — JWT authentication (login / logout, seeded user). Registration was listed
under that feature's "Out of scope"; this feature adds it on top of the shipped auth.
**Source:** real-usage feedback — today the only account is the one seeded from
`SEED_USER_EMAIL` / `SEED_USER_PASSWORD`, so nobody else can use the board without an
operator creating a user by hand.

---

## Product-scope change
`docs/context/PRODUCT.md` currently says "No registration". This feature reverses that one
line. The rest of the product stays the same: there is still one shared workspace, no
roles, no task ownership, and no per-user data isolation. A newly registered user can see
and change every task, just like the seeded user. Updating `PRODUCT.md` (and `BLUEPRINT.md`,
which lists the public `/api/auth` routes) is a separate context-doc fold after this
feature lands, not part of the feature's work.

## Decisions taken in this PRD (confirm or change at the stamp)
- **Open sign-up:** anyone who can reach the app can register. There is no invite code,
  allow-list, or on/off switch in this feature.
- **Signed in on success:** a successful registration behaves like a login. It returns an
  access token and sets the refresh-token cookie, so the user lands on the board straight away.
- **Email:** trimmed and lower-cased before storage, the same normalisation the seed uses. It
  must look like an email address (`local@domain`), and it can be at most 320 characters
  (the `users.email` column limit).
- **Password:** between 8 characters and 72 bytes long. The upper limit is bcrypt's input
  limit: `verify_password` can never match a longer password, so accepting one would create
  an account that can't log in.
- **Duplicate email:** returns `409` with a clear message. This reveals that the email is
  registered. That is accepted for open sign-up, and login keeps its generic `401`.
- **Testing scope (unchanged from 0003):** backend pytest only, against the real database
  through FastAPI `TestClient`. There are no frontend tests, no Playwright, and no dev-server
  runs. The frontend story's `e2e` AC is checked by human review at verification, plus the
  `npm run build` type check.

---

## Story S-0004.01 — Register an account over the API
As a new user, I want to create an account with my email and a password so that I can sign
in to the board without an operator setting me up.

**Acceptance criteria:**
- [ ] AC-1 [behavior] — `POST /api/auth/register` with a new email and a valid password
  returns `201`, creates an active user whose email is stored trimmed and lower-cased, and
  responds exactly like a successful login: an access token in the body (`TokenOut`) and the
  refresh token set as the `httpOnly` cookie (path `/api/auth`).
- [ ] AC-2 [behavior] — Registering an email that already exists, compared case-insensitively
  and after trimming (so `Admin@Example.com ` matches the seeded `admin@example.com`), returns
  `409`. No second user is created, and the existing user's password doesn't change.
- [ ] AC-3 [behavior] — A missing email or password, an email that isn't shaped like an email
  address, an email longer than 320 characters, a password shorter than 8 characters, or a
  password longer than 72 bytes returns `422`. No user is created.
- [ ] AC-4 [invariant] — The password is stored only as a bcrypt hash (via
  `app/security.py::hash_password`), and the register response never contains the password
  or its hash. The user is written through `app/crud.py`, not inline in the router.
- [ ] AC-5 [behavior] — The new account works with the existing auth: logging in with the
  registered credentials via `POST /api/auth/login` succeeds, and `/api/auth/refresh` and
  `/api/auth/logout` work with the cookie issued at registration.
- [ ] AC-6 [e2e] — Over HTTP against the real app and database: register, call
  `GET /api/auth/me` with the returned access token and get the new user's id and email,
  then create and list a task on `/api/tasks` with that token.

**Success metric:** A brand-new person can get a working session in one request, and no
input the endpoint accepts yields an account that can't log in.

## Story S-0004.02 — Sign-up screen
As a new user in the browser, I want a "Create account" option on the login screen so that
I can register and land on the board without leaving the app.

**Acceptance criteria:**
- [ ] AC-1 [behavior] — The unauthenticated screen offers a way to switch between "Sign in"
  and "Create account". The create-account form has email, password, and confirm-password
  fields and is built from the existing shadcn/ui primitives, matching the login form's look.
- [ ] AC-2 [behavior] — Submitting valid details registers the user and shows the board
  without a second login. A duplicate email, invalid input, or a server error shows the
  server's message in an error toast (`sonner`) and keeps the user on the form. A
  confirm-password mismatch, or a password under 8 characters, is caught in the form before
  any request is sent.
- [ ] AC-3 [invariant] — Components reach registration only through the `useAuth` hook,
  which is the only caller of the new `api.ts` register function. The register request goes
  through `authFetch` (credentials included, so the cookie is set), and the access token
  stays in `api.ts` module memory. It is never put in browser storage.
- [ ] AC-4 [e2e] — Using the running system, a user can open the app, switch to "Create
  account", register, see the board, log out, and sign back in with the new credentials.
  Verified by human review at verification (no automated frontend tests, per the testing scope).

**Success metric:** A new user can go from the login screen to a working board in the browser
with no operator involvement.

---

## Out of scope
- Email verification, password reset or change, MFA, OAuth/SSO, and CAPTCHA or rate limiting
  on sign-up.
- Invite codes, allow-lists, a registration on/off switch, or admin approval of new accounts.
- Roles, permissions, per-user task ownership, per-user boards, and user-management UI or
  endpoints. Registered users join the single shared workspace.
- Password-strength rules beyond the length limits above.
- Frontend test runner, Playwright/E2E harness, and dev-server testing.
- Editing `docs/context/*` during the feature (that's a fold after it lands).
