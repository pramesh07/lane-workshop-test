---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-29"
approved_sha256: "10e02268160a7273fdd86456e2035907c8251747a9150b71bf63358c2ddf3d04"
---
# Test Cases 0009 — Change password (signed-in user)
> One `## TSD S-0009.nn — TC-nn: <title>` section per test case, each with its OWN story id
> (S-0009.01, S-0009.02, … — never repeated). Each section becomes ONE QA task, and
> `lane start` freezes that section as the task's `snapshot-TSD.md` — the case the exploration
> and the e2e are judged against. Use `###` (never `##`) inside a case: a `##` heading ends the
> section. Black-box only: every expected result is observable through the UI or the public API
> — never through the code's internals. Gate 2 of 3.
> After gate 2 — the breakdown is mechanical: one card per case, exactly as
> `.lane/assists/qa-test-cases.md` § "After gate 2" says. The dev breakdown assist
> (`assist_breakdown`, slicing into vertical slices) does not apply to a qa feature.

Common test data for every case: the run registers its own user through the registration form
(a unique username per run, a valid initial password) and signs in as that user. Passwords below
are written as OLD (the initial one) and NEW (a different valid one). Toasts are judged by type
(success / error), never by wording.

## TSD S-0009.01 — TC-01: Full journey — change, log out, old rejected, new accepted
| Field | Value |
|-------|-------|
| Covers | S-0005.02 AC-5 (e2e) |
| Priority | P1 |
| Automation | automated |
| Preconditions / Test data | A registered user with password OLD; chosen NEW valid and different |
| Steps (Given / When / Then) | Given the user signs in with OLD / When the user changes the password from OLD to NEW through the dialog / Then the user stays on the board / When the user logs out / And tries to sign in with OLD / Then sign-in is refused with an error and the user stays on the login page / When the user signs in with NEW / Then the board is shown |
| Expected result | After the change the user remains signed in; OLD no longer signs in; NEW signs in and reaches the board |

## TSD S-0009.02 — TC-02: Wrong current password shows an error and keeps the user signed in
| Field | Value |
|-------|-------|
| Covers | S-0005.02 AC-2 |
| Priority | P1 |
| Automation | automated |
| Preconditions / Test data | A registered user signed in with password OLD; WRONG is a string that is not OLD; NEW valid |
| Steps (Given / When / Then) | Given the user opened the "Change password" dialog / When the user enters WRONG as the current password, NEW as the new password and NEW as the confirmation / And the user submits / Then an error toast appears / And the dialog stays open with the entered values kept / And the user is still on the board, not signed out |
| Expected result | Error-type toast, dialog open with the three values kept, no redirect to login; signing out and in again with OLD still works |

## TSD S-0009.03 — TC-03: Double click sends one request
| Field | Value |
|-------|-------|
| Covers | S-0005.02 AC-3 |
| Priority | P1 |
| Automation | automated |
| Preconditions / Test data | A registered user signed in with password OLD; NEW valid; the change request is observed by the test so its calls can be counted |
| Steps (Given / When / Then) | Given the user opened the "Change password" dialog and filled valid values / When the user double-clicks submit / Then the submit button is disabled while the request is in flight / And exactly one change request is sent / And exactly one success toast appears / And the dialog closes |
| Expected result | One request, one success-type toast, button disabled during the request, dialog closed, user still on the board |
