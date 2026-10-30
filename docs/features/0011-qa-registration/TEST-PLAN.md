---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-30"
approved_sha256: "dc18d1b5335b16c12af1be5bd6499f5d240c288c0093f1f569db1bf173f87208"
---
# Test Plan 0011 — Self-service registration (sign-up screen)
**Source PRD:** docs/features/0004-enhancement-registration/PRD.md (sha256 9ff54671cf5f)
**Source TSD:** docs/features/0004-enhancement-registration/TSD.md (sha256 0d2f999eb6f6)

**Is the feature already built?** (tick exactly one)
- [ ] No — the dev team will build it (each QA task waits for the dev tasks to land)
- [x] Yes — it is already on trunk (QA explores now)
**Answer:** Yes — all three 0004 tasks (T-registration-0cmw9y, -9x89n7, -bzuw15) have landed; none is open.

> The QA track of an approved dev feature. Written FROM the PRD, never from the code: the tests
> this plan leads to are a second, independent check of what the developers build. The lines
> above are part of what you sign — the drafting session writes them (`.lane/assists/qa-test-plan.md`),
> the human ratifies them. Gate 1 of 3 (test plan → test cases → per case: the QA report).

## Scope
**In:** Three major cases of PRD 0004 story S-0004.02, all in the browser:
1. **Register and sign back in (happy path / AC-4 journey):** open the app, switch to "Create
   account", register with a new email, land on the board with no second login, log out, sign in
   with the new credentials.
2. **Duplicate email is rejected:** registering an email that already exists (the run's own first
   account, retried in a different case with surrounding whitespace) shows an error toast and
   keeps the user on the form.
3. **Client-side validation blocks bad input:** a confirm-password mismatch and a password under
   8 characters are caught in the form, with no request sent.
**Out:**
- Every other case: the rest of the S-0004.02 negative and boundary cases (empty fields, the
  72-byte limit, malformed emails, double submit, switching back and forth) and the form-layout
  check of AC-1. Deliberately narrowed to the three major cases above; they can be added later.
- S-0004.01 (all ACs, including the HTTP-level `e2e` AC-6): it is an API story. This track is UI
  only, with no `cy.request` cases.
- S-0004.02 AC-3 [invariant] (components reach registration only through `useAuth`; token kept in
  memory): a code-structure rule, and this track never reads the code.
- Email verification, password reset or change, MFA, OAuth/SSO, CAPTCHA or rate limiting,
  invite codes, roles and per-user data, as listed in the PRD's Out of scope.

## Stories under test
| Story | Acceptance criteria covered | Notes |
|-------|-----------------------------|-------|
| S-0004.02 | AC-2 (success: board shown with no second login) + AC-4 [e2e] | Case 1. Register, see the board, log out, sign in again. |
| S-0004.02 | AC-2 (duplicate email shows an error toast, stays on the form) | Case 2. The run registers the first account itself, then retries it as `Name@Example.com `. |
| S-0004.02 | AC-2 (confirm mismatch and password under 8 characters caught before any request) | Case 3. Intercept the register request and assert it was never sent. |

## Test types
- Functional e2e: case 1 (happy path and the AC-4 journey).
- Negative: case 2 (duplicate email) and case 3 (client-side validation).
- Accessibility and cross-browser: not in this plan. The PRD sets no accessibility criterion, and
  adding one would be inventing a requirement. Chrome only.

## Environments and test data
- **BASE_URL:** the already-running app's frontend, `http://localhost:5173` (from
  `qa-automation/.env`; the shell value wins). Exploration and e2e never boot the app, a database
  or a mock.
- **e2e folder:** `qa-automation/cypress/e2e/spec/registration/`.
- **Browser:** Cypress with Chrome (the default).
- **Test data:** every run registers its own users through the create-account form, with a unique
  email per run (a timestamp or random suffix on a reserved test domain). It never touches the
  seeded user or a shared account, and never hand-seeds the database. The duplicate-email case
  first registers a user in the run itself, then tries it again.

## Entry and exit criteria
**Entry:** PRD 0004 and TSD 0004 approved and not stale; all 0004 tasks landed on trunk; the app
(frontend and backend) reachable at BASE_URL; the Cypress harness in `qa-automation/` on trunk.
**Exit:** all three cases explored PASS with their e2e green in CI; no open defect.

## Risks
- **Shared state:** accounts persist in the real database between runs, so a fixed email would
  collide on the second run and look like a duplicate-email bug. Mitigation: a unique email per
  run, and the duplicate cases create their own first account.
- **Timing:** toasts disappear and the board loads asynchronously after sign-up. Mitigation: assert
  on the Notifications region and the toast's `data-type` (never its text), and use Cypress's
  retrying assertions, never fixed waits.
- **Selectors:** class-based or text-based selectors break on restyling. Mitigation: select by
  accessible role and label.
- **Leftover session:** a refresh cookie or token from an earlier case could skip the sign-up
  screen. Mitigation: clear cookies and storage before each case, and start every spec from the
  unauthenticated screen.

## Automation strategy
All three cases are automated as Cypress e2e under the spec folder above, with `retries: 0`
so a flake fails loudly. Exploration of each case produces its STORYBOARD.md first, driven by a
Cypress script. Cases stay manual only where the browser can't observe the outcome, and those go
under **Out** instead.
