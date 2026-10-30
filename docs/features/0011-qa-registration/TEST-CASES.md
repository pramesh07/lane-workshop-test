---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-30"
approved_sha256: "546e9a07dd189c7f73374da834573ddca14d8f3152a66b6474ee75c635edaccc"
---
# Test Cases 0011 — Self-service registration (sign-up screen)
> One `## TSD S-0011.nn — TC-nn: <title>` section per test case, each with its OWN story id
> (S-0011.01, S-0011.02, … — never repeated). Each section becomes ONE QA task, and
> `lane start` freezes that section as the task's `snapshot-TSD.md` — the case the exploration
> and the e2e are judged against. Use `###` (never `##`) inside a case: a `##` heading ends the
> section. Black-box only: every expected result is observable through the UI or the public API
> — never through the code's internals. Gate 2 of 3.
> After gate 2 — the breakdown is mechanical: one card per case, exactly as
> `.lane/assists/qa-test-cases.md` § "After gate 2" says. The dev breakdown assist
> (`assist_breakdown`, slicing into vertical slices) does not apply to a qa feature.

Common test data for every case: the run starts from the unauthenticated screen (cookies and
storage cleared) and registers its own users through the "Create account" form, each with a unique
email per run and a valid password of 8 or more characters, written below as PASS. Toasts are
judged by type (success / error), never by wording.

## TSD S-0011.01 — TC-01: Register, land on the board, log out, sign back in
| Field | Value |
|-------|-------|
| Covers | S-0004.02 AC-2 (success) and AC-4 (e2e) |
| Priority | P1 |
| Automation | automated |
| Preconditions / Test data | A unique email EMAIL never registered before; a valid password PASS (8+ characters); the app opened signed out |
| Steps (Given / When / Then) | Given the user opens the app and sees the sign-in screen / When the user switches to "Create account" / And enters EMAIL, PASS and PASS as the confirmation / And submits / Then the board is shown without a second login / When the user logs out / Then the sign-in screen is shown / When the user signs in with EMAIL and PASS / Then the board is shown |
| Expected result | Registration lands the user directly on the board; after logging out, the same credentials sign in and reach the board again |

## TSD S-0011.02 — TC-02: Duplicate email is rejected with an error toast
| Field | Value |
|-------|-------|
| Covers | S-0004.02 AC-2 (duplicate email) |
| Priority | P1 |
| Automation | automated |
| Preconditions / Test data | A user already registered by this run with email EMAIL and password PASS, then logged out; DUP is EMAIL in different letter case with a trailing space; a different valid password OTHER |
| Steps (Given / When / Then) | Given the user is on the "Create account" form after the first account was registered and logged out / When the user enters DUP, OTHER and OTHER as the confirmation / And submits / Then an error toast appears / And the user stays on the "Create account" form, not on the board / When the user switches to "Sign in" and signs in with EMAIL and PASS / Then the board is shown |
| Expected result | Error-type toast, the user remains on the create-account form and is not signed in; the original account still signs in with its original password |

## TSD S-0011.03 — TC-03: Form blocks a confirm-password mismatch and a short password
| Field | Value |
|-------|-------|
| Covers | S-0004.02 AC-2 (client-side validation) |
| Priority | P1 |
| Automation | automated |
| Preconditions / Test data | A unique email EMAIL; the register request is observed by the test so its calls can be counted; SHORT is a 7-character password; PASS is a valid password |
| Steps (Given / When / Then) | Given the user is on the "Create account" form / When the user enters EMAIL, PASS and a confirmation that differs from PASS / And submits / Then the form shows a validation message and the user stays on the form / And no register request is sent / When the user enters EMAIL, SHORT and SHORT as the confirmation / And submits / Then the form shows a validation message and the user stays on the form / And no register request is sent |
| Expected result | Both submissions are blocked in the form with a visible validation message, zero register requests are sent, and the board is never shown |
