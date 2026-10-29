---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-29"
approved_sha256: "c1cdc6caf6baebccf25abcea9ada62cec328ab6b7e5b6eafb6b16a0970c60afe"
---
# Test Plan 0009 — Change password (signed-in user)
**Source PRD:** docs/features/0005-enhancement-change-password/PRD.md (sha256 85bee696bbf1)
**Source TSD:** docs/features/0005-enhancement-change-password/TSD.md (sha256 e036346a77c2)

**Is the feature already built?** (tick exactly one)
- [ ] No — the dev team will build it (each QA task waits for the dev tasks to land)
- [x] Yes — it is already on trunk (QA explores now)
**Answer:** Yes — all three 0005 tasks are landed and 0005 has no open task.

> The QA track of an approved dev feature. Written FROM the PRD, never from the code: the tests
> this plan leads to are a second, independent check of what the developers build. The lines
> above are part of what you sign — the drafting session writes them (`.lane/assists/qa-test-plan.md`),
> the human ratifies them. Gate 1 of 3 (test plan → test cases → per case: the QA report).

## Scope
**In:** the browser flow of story S-0005.02 — the "Change password" button on the board header,
its dialog (current / new / confirm fields), success and error feedback, in-form validation,
double-submit protection, clearing on cancel, and the sign-out / sign-in round trip that proves
the password really changed while the user stays signed in.
**Out:** all of S-0005.01 (AC-1 … AC-7, the `POST /api/auth/change-password` endpoint, refresh-token
revocation, the two-cookie-jar e2e) — the QA track tests through the UI only, so the HTTP-level
behaviour stays with the dev backend pytest; S-0005.02 AC-4 (an invariant about the `useAuth` hook
and where the token lives — not observable through the UI); cross-session revocation of other
browsers (needs a second browser session and API-level observation).

## Stories under test
| Story | Acceptance criteria covered | Notes |
|-------|-----------------------------|-------|
| S-0005.02 | AC-1 | Button next to "Log out", dialog with three labelled fields. |
| S-0005.02 | AC-2 | Success toast + dialog closes + still on the board; wrong current password / server error keeps the dialog open with values; confirm mismatch, < 8 chars, new = current are caught before any request. Success vs error toast is told apart by the toast library's `data-type`, never by wording (the PRD fixes none). |
| S-0005.02 | AC-3 | Submit disabled while in flight (double click = one request); cancel / close clears all three fields. |
| S-0005.02 | AC-5 [e2e] | Log in → change → stay on board → log out → old password fails → new password signs in. |

## Test types
- **Functional e2e** — the happy path and the AC-5 round trip.
- **Negative / boundary** — wrong current password; confirm mismatch; new password of 7 characters
  (one under) and of 8 (the limit); new password equal to the current one; empty fields; the 72-byte
  upper limit and one past it; double submit; cancel / close then reopen shows empty fields.
- Accessibility, cross-browser and smoke are not in this plan beyond querying by role and label.

## Environments and test data
- **App:** an already-running build under test, reached through `BASE_URL` (the frontend; local default
  `http://localhost:5173` from `qa-automation/.env.example`). The harness never boots the app, a database
  or a mock server.
- **Harness:** Cypress in `qa-automation/`, run with `qa-automation/run.sh`; specs live in
  `qa-automation/cypress/e2e/spec/change-password/`. Browser: Chrome headless (`BROWSER` can override).
- **Test data:** every run creates its own user — a unique email per run, registered through the
  shipped registration screen with a known starting password — and signs in with it. No hand-seeded
  database and no shared account; the seeded user is never changed by these tests.

## Entry and exit criteria
**Entry:** the PRD and TSD of 0005 are signed (they are); the three 0005 tasks are landed; `BASE_URL`
serves a build of trunk; registration and login work on it; the Cypress harness is on trunk.
**Exit:** every case explored PASS, its Cypress spec green against `BASE_URL`, the whole suite green,
no open defect.

## Risks
- **Toast wording is not fixed** — assert success vs error only by the toast library's `data-type` inside
  the Notifications region, never by text. Mitigation: documented exception in `qa-automation/README.md`.
- **Shared state** — changing a password mutates the account. Mitigation: a fresh unique user per test.
- **Timing** — the request in flight / dialog closing is asynchronous. Mitigation: Cypress retry-ability
  on role/label queries; no fixed waits; retries 0 so a flake fails loudly.
- **Double-submit check** — counting requests needs a network observation. Mitigation: observe through the
  UI (submit disabled; password changes once and the user stays signed in) rather than asserting on the API.

## Automation strategy
Every case is automated as a Cypress spec, written only after its exploration storyboard PASSes. Retries 0.
No case needs a human eye, so none stays manual.
