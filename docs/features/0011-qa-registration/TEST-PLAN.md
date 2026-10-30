---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-30"
approved_sha256: "4cef233d3b9596fc355b0187cf59b2c073bd38a1a49deec786453f91eff9ae30"
---
# Test Plan 0011 — Self-service registration (sign up from the login screen)
**Source PRD:** docs/features/0004-enhancement-registration/PRD.md (sha256 9ff54671cf5f)
**Source TSD:** docs/features/0004-enhancement-registration/TSD.md (sha256 0d2f999eb6f6)

**Is the feature already built?** (tick exactly one)
- [ ] No — the dev team will build it (each QA task waits for the dev tasks to land)
- [x] Yes — it is already on trunk (QA explores now)
**Answer:** Yes — all three 0004 tasks have landed (e.g. T-registration-0cmw9y); none is open.

> The QA track of an approved dev feature. Written FROM the PRD, never from the code: the tests
> this plan leads to are a second, independent check of what the developers build. The lines
> above are part of what you sign — the drafting session writes them (`.lane/assists/qa-test-plan.md`),
> the human ratifies them. Gate 1 of 3 (test plan → test cases → per case: the QA report).

## Scope
**In:** Three major cases of the PRD 0004 story S-0004.02 sign-up screen, all in the browser:
1. **Register and sign back in (journey):** open the app, switch from "Sign in" to "Create
   account", register with valid details, land on the board with no second login, log out, sign
   in again with the new credentials (AC-1, AC-2 success, AC-4).
2. **Client-side validation:** a confirm-password mismatch, and a password under 8 characters,
   are blocked in the form with an error toast and no request sent (AC-2).
3. **Duplicate email:** registering an email the run already registered shows the server's
   message in an error toast and keeps the user on the form (AC-2).
**Out:**
- Every other case. This plan deliberately stays on the three above: empty fields, malformed
  emails, the 72-byte password limit, whitespace and case variants of the email, the 422
  non-string `detail` toast, double submit, form state kept or cleared after a failure, and
  switching back and forth between the forms.
- S-0004.01 (all ACs, including the HTTP-level `e2e` AC-6): it is an API story. This track is UI
  only, with no `cy.request` cases. Its 409 / 422 / cookie / hashing / concurrency rules stay
  with the dev track's pytest.
- S-0004.02 AC-3 [invariant] (only `useAuth` reaches registration; token kept in module memory,
  never in browser storage): a code-structure rule, and this track never reads the code.
- Email verification, password reset or change, MFA, OAuth/SSO, CAPTCHA or rate limiting, invite
  codes, roles, per-user data, and password-strength rules beyond length (the PRD's Out of scope).

## Stories under test
| Story | Acceptance criteria covered | Notes |
|-------|-----------------------------|-------|
| S-0004.02 | AC-1, AC-2 (success), AC-4 [e2e] — case 1 | Default view is sign-in; the switch control opens a form with email, password and confirm-password. After sign-up the board shows with no second login; after logout the new credentials sign in. |
| S-0004.02 | AC-2 (client-side validation) — case 2 | Mismatch, and a 7-character password: error toast, no request sent. |
| S-0004.02 | AC-2 (server error) — case 3 | Same email registered twice in one run: error toast, still on the form. |

## Test types
- Functional e2e: the journey (case 1).
- Negative: client-side validation (case 2) and the duplicate email (case 3).
- Accessibility: not in this plan. The PRD sets no accessibility criterion, and adding one would
  be inventing a requirement. Recorded as a gap, not a case.
- Cross-browser: not in this plan. Chrome only (see Environments).

## Environments and test data
- **BASE_URL:** the already-running app's frontend, `http://localhost:5173` (from
  `qa-automation/.env`; the shell value wins). Exploration and e2e never boot the app, a
  database or a mock.
- **e2e folder:** `qa-automation/cypress/e2e/spec/registration/`.
- **Browser:** Cypress with Chrome (the default).
- **Test data:** each run creates its own account through the registration form, with a unique
  email per run (a timestamp or random suffix on a reserved test domain). The duplicate case
  registers that same email twice within the run. No case uses the seeded user, a shared
  account or a hand-seeded database. Open sign-up has no delete path, so test accounts remain
  in the database; the unique emails keep runs independent of each other.

## Entry and exit criteria
**Entry:** PRD 0004 and TSD 0004 approved and not stale; all 0004 tasks landed on trunk; the
app reachable at BASE_URL with its API behind it; the Cypress harness in `qa-automation/` on
trunk.
**Exit:** every P1 case explored PASS with its e2e green in CI; every in-scope AC mapped to at
least one case; no open defect.

## Risks
- **Shared state:** accounts persist and the email is unique across the whole database. A reused
  or hard-coded email makes a later run fail with a duplicate. Mitigation: a unique email per
  case and per run, never reused.
- **Timing:** toasts disappear and the board mounts asynchronously. Mitigation: assert on the
  Notifications region and the toast's `data-type` (never its text), and use Cypress's
  retrying assertions, never fixed waits.
- **Selectors:** class-based or text-based selectors break on restyling. Mitigation: select by
  accessible role and label.
- **Session carry-over:** a session left by an earlier case can skip the sign-up screen.
  Mitigation: each case starts with cleared cookies and storage, and the board is reached only
  through the form under test.
- **Client-side block:** "no request sent" can pass vacuously if the intercept is wrong.
  Mitigation: register the intercept before the action and assert zero calls after the toast
  appears.

## Automation strategy
All three cases are automated as Cypress e2e under the spec folder above, with `retries: 0`
so a flake fails loudly. Exploration of each case produces its STORYBOARD.md first, driven by a
Cypress script. Cases stay manual only where the browser can't observe the outcome, and those
go under **Out** instead.
