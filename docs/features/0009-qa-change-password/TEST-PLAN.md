---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-29"
approved_sha256: "18856339da4a152eb1c7d92d650cd523755eacb67d96e8493d30ce711fe9a8bc"
---
# Test Plan 0009 — Change password (signed-in user)
**Source PRD:** docs/features/0005-enhancement-change-password/PRD.md (sha256 85bee696bbf1)
**Source TSD:** docs/features/0005-enhancement-change-password/TSD.md (sha256 e036346a77c2)

**Is the feature already built?** (tick exactly one)
- [ ] No — the dev team will build it (each QA task waits for the dev tasks to land)
- [x] Yes — it is already on trunk (QA explores now)
**Answer:** Yes — all three 0005 tasks (T-change-password-2f54bj, -eymo2d, -zm4yrk) have landed; none is open.

> The QA track of an approved dev feature. Written FROM the PRD, never from the code: the tests
> this plan leads to are a second, independent check of what the developers build. The lines
> above are part of what you sign — the drafting session writes them (`.lane/assists/qa-test-plan.md`),
> the human ratifies them. Gate 1 of 3 (test plan → test cases → per case: the QA report).

## Scope
**In:** The browser flow of PRD 0005 story S-0005.02: the "Change password" button on the board
header, the dialog (current / new / confirm fields), client-side validation, the server-error and
success toasts, the in-flight double-submit guard, clearing the fields on cancel/close, and the
end-to-end journey (change password, stay signed in, log out, old password rejected, new password
accepted).
**Out:**
- S-0005.01 (all ACs, including the HTTP-level `e2e` AC-7): it is an API story. This track is UI
  only, with no `cy.request` cases. The two-cookie-jar refresh-revocation check (AC-5 of that
  story) is not observable from one browser session, so it stays with the dev track's pytest.
- S-0005.02 AC-4 [invariant] (only `useAuth` calls `api.ts`; access token kept in module memory,
  never in browser storage): a code-structure rule, and this track never reads the code. The
  browser-observable part (user stays signed in after a change) is covered by the cases for AC-2.
- Forgot-password, admin changes, token denylist, rate limiting, password-strength rules beyond
  length, as listed in the PRD's Out of scope.

## Stories under test
| Story | Acceptance criteria covered | Notes |
|-------|-----------------------------|-------|
| S-0005.02 | AC-1 (button + dialog fields) | Button sits next to "Log out"; dialog has three labelled fields. |
| S-0005.02 | AC-2 (success, error, client-side validation) | Success: dialog closes, success toast, still on board. Wrong current password / server error: error toast with the server message, dialog stays open, values kept. Confirm mismatch, new < 8 chars, new = current: blocked in the form with no request sent. |
| S-0005.02 | AC-3 (double submit, cancel clears) | Submit disabled while in flight, so a double click sends one request. Cancel/close clears all three fields. |
| S-0005.02 | AC-5 [e2e] (full journey) | Login, change, stay on board, log out, old password fails, new password works. |

Negative and boundary cases the PRD implies but does not spell out:
- All three fields empty; each single field empty.
- New password of 7 characters (rejected) and exactly 8 (accepted); the 72-byte limit and 73 bytes
  (the 72-byte rule is the API's, so 73 bytes is observed as an error toast from the server).
- A multi-byte new password where the character count is under 72 but the byte count is over.
- New password equal to the current one; confirm differing by one character or by case.
- Wrong current password: the user must stay signed in (a 400, not a session expiry).
- Double click on submit; reopening the dialog after cancel shows empty fields, and after a failed
  submit the entered values are kept.
- Another user's session is unaffected (not observable in one browser, so not tested).

## Test types
- Functional e2e: the happy path and the AC-5 journey.
- Negative / boundary: the cases listed above.
- Smoke: the board loads and the button opens the dialog after login.
- Accessibility: not in this plan. The PRD sets no accessibility criterion, and adding one would
  be inventing a requirement. Recorded as a gap, not a case.
- Cross-browser: not in this plan. Chrome only (see Environments).

## Environments and test data
- **BASE_URL:** the already-running app's frontend, `http://localhost:5173` (from
  `qa-automation/.env`; the shell value wins). Exploration and e2e never boot the app, a database
  or a mock.
- **e2e folder:** `qa-automation/cypress/e2e/spec/change-password/`.
- **Browser:** Cypress with Chrome (the default).
- **Test data:** each run creates its own user through the registration form (feature 0004), with a
  unique name per run, and changes only that account's password. It never touches the seeded user
  or a shared account, and never hand-seeds the database.

## Entry and exit criteria
**Entry:** PRD 0005 and TSD 0005 approved and not stale; all 0005 tasks landed on trunk; the app
reachable at BASE_URL; registration working so a case can create its own user; the Cypress harness
in `qa-automation/` on trunk.
**Exit:** every P1 case explored PASS with its e2e green in CI; every in-scope AC mapped to at least
one case; no open defect.

## Risks
- **Shared state:** changing the password of a shared account would break other specs. Mitigation:
  every spec registers its own user and never reuses one.
- **Timing:** toasts disappear and the dialog closes asynchronously. Mitigation: assert on the
  Notifications region and the toast's `data-type` (never its text), and use Cypress's retrying
  assertions, never fixed waits.
- **Selectors:** class-based or text-based selectors break on restyling. Mitigation: select by
  accessible role and label.
- **Double submit:** a fast double click may not reproduce the race. Mitigation: intercept the
  request, count the calls, and assert exactly one.
- **Cleared on close:** a stale value in the DOM can pass or fail depending on remounting.
  Mitigation: reopen the dialog and read the field values.

## Automation strategy
Every P1 and P2 case is automated as Cypress e2e under the spec folder above, with `retries: 0`
so a flake fails loudly. Exploration of each case produces its STORYBOARD.md first, driven by a
Cypress script. Cases stay manual only where the browser can't observe the outcome, and those go
under **Out** instead.
