---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-29"
approved_sha256: "25718cb07bb770ef12e7b9f2ef8c1161abf65922a699d1bf0d5d45d845a8a0f1"
---
# Test Cases 0009 — Change password (signed-in user)
> One `## TSD S-0009.nn — TC-nn: Change password (signed-in user)` section per test case, each with its OWN story id
> (S-0009.01, S-0009.02, … — never repeated). Each section becomes ONE QA task, and
> `lane start` freezes that section as the task's `snapshot-TSD.md` — the case the exploration
> and the e2e are judged against. Use `###` (never `##`) inside a case: a `##` heading ends the
> section. Black-box only: every expected result is observable through the UI or the public API
> — never through the code's internals. Gate 2 of 3.
> After gate 2 — the breakdown is mechanical: one card per case, exactly as
> `.lane/assists/qa-test-cases.md` § "After gate 2" says. The dev breakdown assist
> (`assist_breakdown`, slicing into vertical slices) does not apply to a qa feature.

## TSD S-0009.01 — TC-01: Change-password button opens the dialog
| Field | Value |
|-------|-------|
| Covers | S-0005.02 AC-1 |
| Priority | P1 |
| Automation | automated |
| Preconditions / Test data | A user registered by the run itself (unique email, starting password `OldPass#123`), signed in, on the board. |
| Steps (Given / When / Then) | Given the user is on the board / When they look at the board header / Then a "Change password" button is shown next to "Log out" / When they click "Change password" / Then a dialog opens with current-password, new-password and confirm-new-password fields and a submit button |
| Expected result | The "Change password" button sits next to "Log out"; clicking it opens a dialog with three empty, labelled password fields and a submit button; the user is still on the board. |

## TSD S-0009.02 — TC-02: Change password successfully
| Field | Value |
|-------|-------|
| Covers | S-0005.02 AC-2 |
| Priority | P1 |
| Automation | automated |
| Preconditions / Test data | A user registered by the run itself (unique email, starting password `OldPass#123`), signed in, on the board. |
| Steps (Given / When / Then) | Given the user is on the board / When they open "Change password" / And they enter the current password, a valid new password `NewPass#456` (8+ characters, different) and the same value as confirmation / And they submit / Then the dialog closes |
| Expected result | The dialog closes, a success toast appears (the toast library's `data-type` is `success`), and the user stays on the board, still signed in. |

## TSD S-0009.03 — TC-03: Change, log out and sign in with the new password
| Field | Value |
|-------|-------|
| Covers | S-0005.02 AC-5 |
| Priority | P1 |
| Automation | automated |
| Preconditions / Test data | A user registered by the run itself (unique email, starting password `OldPass#123`), signed in, on the board. |
| Steps (Given / When / Then) | Given the user is on the board / When they change the password from `OldPass#123` to `NewPass#456` / And they log out / And they try to sign in with `OldPass#123` / Then sign-in is rejected / When they sign in with `NewPass#456` / Then they reach the board |
| Expected result | After the change the user is still on the board; after logging out the old password is rejected and the new password signs in and shows the board. |
