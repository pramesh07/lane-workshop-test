---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-29"
approved_sha256: "ca44629fb87fdbb291815f64dee4ffaa108dad6d1204226bdc3ab30c59f27372"
---
# Test Plan 0009 — Change password (signed-in user)
**Source PRD:** docs/features/0005-enhancement-change-password/PRD.md (sha256 85bee696bbf1)
**Source TSD:** docs/features/0005-enhancement-change-password/TSD.md (sha256 e036346a77c2)

**Is the feature already built?** (tick exactly one)
- [ ] No — the dev team will build it (each QA task waits for the dev tasks to land)
- [x] Yes — it is already on trunk (QA explores now)
**Answer:** Yes — 0005's three tasks (T-change-password-eymo2d, T-change-password-zm4yrk,
T-change-password-2f54bj) are all landed and the feature has no open task, so QA explores now.

> The QA track of an approved dev feature. Written FROM the PRD, never from the code: the tests
> this plan leads to are a second, independent check of what the developers build. The lines
> above are part of what you sign — the drafting session writes them (`.lane/assists/qa-test-plan.md`),
> the human ratifies them. Gate 1 of 3 (test plan → test cases → per case: the QA report).

## Scope
**In:** S-0005.02 — the change-password dialog, driven through the browser: opening it from the
board header, the happy path (password changed, dialog closes, success toast, user stays signed
in on the board), the server-side rejections surfaced as an error toast with the dialog kept
open, the checks the form makes before any request (confirm mismatch, new password under 8
characters, new password equal to the current one), the in-flight disabled submit, the field
clearing on cancel/close, and the full round trip of S-0005.02 AC-5 (change → log out → old
password rejected → new password signs in).

**Out:**
- **S-0005.01 (the whole story, AC-1 … AC-7) — the `POST /api/auth/change-password` endpoint
  itself.** This track tests through the browser UI only; the endpoint's status codes (200 /
  400 / 422 / 401), its `TokenOut` body and its refresh-cookie behaviour are covered by the
  dev backend pytest suite, including AC-7's two-cookie-jar HTTP flow.
- **S-0005.02 AC-4** — an invariant about `useAuth`, `api.ts` and where the access token is
  held. Not observable in the browser without reading the code; left to code review and the
  backend suite.
- **Cross-device session revocation** (S-0005.01 AC-5 seen from the UI): proving a *second*
  browser session is signed out needs two independent cookie jars at once, which a single
  Cypress run cannot hold. Covered at HTTP level by the dev suite (AC-7).
- Everything the PRD itself puts out of scope: password reset by email, MFA, admin password
  changes, strength rules beyond the length limits, rate limiting/lockout.

## Stories under test
| Story | Acceptance criteria covered | Notes |
|-------|-----------------------------|-------|
| S-0005.02 | AC-1 — header button, dialog with the three fields | Dialog is built from shadcn/ui primitives; queried by role and label, never by CSS |
| S-0005.02 | AC-2 — happy path: password changed, dialog closes, success toast, still on the board | The toast is asserted by type, never by wording (the PRD fixes none) |
| S-0005.02 | AC-2 — wrong current password / server error: error toast, dialog stays open with the entered values | The PRD requires a wrong current password NOT to sign the user out (a `400`, not a `401`) |
| S-0005.02 | AC-2 — caught in the form before any request: confirm mismatch, new password < 8 characters, new password equal to the current one | Distinguished from a server rejection by no navigation/no toast-from-server; see Risks |
| S-0005.02 | AC-3 — submit disabled while in flight (one request per double click); cancel/close clears all three fields | |
| S-0005.02 | AC-5 — the round trip: change → still on board → log out → old password rejected → new password signs in | The one case that proves the change actually persisted |
| S-0005.01 | — | Out: API-level only, covered by the dev backend pytest suite |

Boundary and negative cases the PRD implies but does not spell out, each its own case:
- a new password of **exactly 8 characters** is accepted (the limit itself);
- a new password of **7 characters** is rejected by the form;
- a new password **longer than 72 bytes** — past bcrypt's input limit, which the form does not
  check — is rejected by the server and surfaces as an error toast;
- **empty** required fields do not submit;
- a **double click** on submit sends one request (AC-3).

## Test types
- **functional e2e** — the dialog's happy path and the full change → re-login round trip.
- **negative / boundary** — wrong current password, confirm mismatch, 7 / 8 / >72 characters,
  new password equal to the current one, empty fields, double submit.
- **smoke** — the existing `cypress/e2e/smoke.cy.ts` stays green alongside the new specs.
- Not covered here: accessibility audits and cross-browser matrices (Chrome only, see below),
  visual regression.

## Environments and test data
- The build under test is **already running** and is reached at `BASE_URL`
  (`http://localhost:5173` from `qa-automation/.env`; the shell value wins). The harness never
  boots the frontend, the backend, a database or a mock server, and never stubs network calls.
- Harness: **Cypress** (pinned, TypeScript) at `qa-automation/`, run with `npm test` /
  `./run.sh`. `retries: 0`, so a flake fails loudly. Browser: **Chrome** (default; Electron and
  Firefox are available through `BROWSER=`).
- Specs: `qa-automation/cypress/e2e/spec/0009-change-password/tc-NN-short-slug.cy.ts` — the `spec/`
  folder is the path lane counts as tests.
- Selectors: role and label through `@testing-library/cypress` (`cy.findByRole`,
  `cy.findByLabelText`). No CSS, no `data-cy`, and product code is never edited to add a test
  id. The one `data-*` read allowed is the toast library's own `data-type` (`success` /
  `error`), found through the **Notifications** region — because the PRD fixes no toast wording.
- **Test data: the shared account** from `qa-automation/.env` — `DEFAULT_EMAIL`
  (`test@gmail.com`) with `DEFAULT_PASSWORD` (`test@123`) — is the subject of every case. No
  case registers a user, and no row is seeded by hand.
- **Because that account is shared, every case leaves it exactly as it found it.** A case that
  actually changes the password MUST change it back to `DEFAULT_PASSWORD` before it ends, through
  the same dialog — a teardown step, never an assertion. The last step of such a case is the
  restore, and the case is only correct if the account signs in with `DEFAULT_PASSWORD` again
  afterwards. Credentials are read from the environment, never hard-coded in a spec.
- **One run at a time.** Two runs against the same backend would fight over that one account's
  password, so the specs for this feature are not run in parallel against the same `BASE_URL`.

## Entry and exit criteria
**Entry:** 0005's PRD and TSD are approved and not stale (both hashes are on the Source lines
above); 0005's three tasks are landed; this plan is stamped at Gate 1 and the test cases at
Gate 2; a build of that landed code is running and reachable at `BASE_URL`; self-service
the shared `DEFAULT_EMAIL` account exists there and signs in with `DEFAULT_PASSWORD`, since
every case depends on it.

**Exit:** every P1 case explored with a PASS storyboard and signed in its QA report; each of
those cases automated as one Cypress spec under
`qa-automation/cypress/e2e/spec/0009-change-password/`; the whole `qa-automation` suite green
against the build under test with `retries: 0`; no open `product` finding from an exploration.

## Risks
- **The toast is the oracle for the happy path and for server errors.** Toast text is not fixed
  by the PRD, so asserting wording would make the tests lie about requirements. *Mitigation:*
  assert only the toast's `data-type` (`success` / `error`) inside the Notifications region, and
  pair every toast assertion with a second, independent observation (the dialog closed / stayed
  open, the user is still on the board, the new password logs in).
- **Toasts auto-dismiss**, so a slow assertion can miss one. *Mitigation:* query the
  Notifications region with Cypress's retrying commands immediately after submit; never
  a fixed `cy.wait(…)`.
- **Form-level vs server-level rejection can look alike** — both leave the dialog open. The
  under-8-characters, mismatch and same-as-current cases must prove *no request was sent*.
  *Mitigation:* distinguish them by the absence of a server error toast and by the field-level
  message the form shows; where that is ambiguous in the running app, it is a `case` finding to
  raise at Gate 2, not something to guess.
- **The subject account is shared, and a password change is destructive to it.** This is the
  biggest risk in the plan: a case that changes the password and does not restore it leaves
  every later case and every later run unable to sign in. *Mitigation:* the restore step above
  is mandatory and is part of the case's Steps, so it is visible at Gate 2 and in the
  exploration storyboard; a case that fails midway is reported with the account's current
  password so it can be put back by hand before the next run.
- **Parallel or concurrent runs would collide** on that one account. *Mitigation:* this
  feature's specs run serially against a given `BASE_URL`; no case asserts a global count or
  list that another run could disturb.
- **A real, unstubbed backend means real latency.** *Mitigation:* no fixed sleeps anywhere; rely
  on Cypress retry-ability and the harness's `defaultCommandTimeout` of 10s.
- **The in-flight / double-click case (AC-3) is timing-sensitive** against a fast local backend:
  the disabled state may be gone before it can be observed. *Mitigation:* assert the outcome that
  does not race — two rapid clicks produce exactly one success toast and one password change —
  and record the disabled-state observation from the exploration storyboard as supporting
  evidence rather than the sole assertion.

## Automation strategy
Every case in "Stories under test" is **automated** as one Cypress spec — none needs a human
eye: all evidence is text, a toast type, or which screen is shown. Each spec is written only
after its case has a PASS exploration storyboard, walks that storyboard's steps, and asserts
only what the frozen case's *Expected result* says — never what a storyboard "Saw" line
recorded. Each spec signs in as the shared `.env` account, restores its password before it ends
if it changed it, drives the UI only (no `cy.request` assertions), uses role/label queries, and
contains no fixed sleeps. `retries: 0` stays, so a flake fails
loudly instead of being retried away.
