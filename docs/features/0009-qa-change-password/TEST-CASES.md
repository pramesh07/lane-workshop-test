---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-29"
approved_sha256: "84189b356ed806f119f667125debd879ecaaec3a4e59f06d6154c038e98a1478"
---
# Test Cases 0009 — Change password (signed-in user)
> One `## TSD S-0009.nn — TC-nn: <title>` section per test case, each with its OWN story id
> (S-0009.01, S-0009.02, … — never repeated). Each section becomes ONE QA task, and
> `lane start` freezes that section as the task's `snapshot-TSD.md` — the case the exploration
> and the e2e are judged against. Use `###` (never `##`) inside a case: a `##` heading ends the
> section. Black-box, **UI only**: every expected result is observable in the browser — never
> through the code's internals, and never through a direct API call (API-level behaviour is the
> dev backend suite's). Gate 2 of 3.
> After gate 2 — the breakdown is mechanical: one card per case, exactly as
> `.lane/assists/qa-test-cases.md` § "After gate 2" says. The dev breakdown assist
> (`assist_breakdown`, slicing into vertical slices) does not apply to a qa feature.

**Four cases, by review decision.** QA asked at Gate 2 to focus on the major cases, so this
document covers the four behaviours that carry S-0005.02: the change works, it persists, a
wrong current password is refused safely, and invalid input never reaches the server. The
dialog's own shape (AC-1) is proved inside TC-01 rather than as a case of its own, and AC-2's
three form-level rejections are one case because the PRD states them as one rule. What is
deliberately **not** a case here, though TEST-PLAN § Stories under test lists it: the exact
8-character boundary, a new password past the 72-byte server limit, an empty submit, the
double-click single-request check (AC-3), and the field clearing on cancel (AC-3). Add them as
further cases later if the risk justifies it — that reopens this gate.

**Account under test:** every case signs in as `DEFAULT_EMAIL` with `DEFAULT_PASSWORD` (the
shared account from `qa-automation/.env`). It is shared, so **a case that changes the password
changes it back to `DEFAULT_PASSWORD` as its last step** — a teardown, never an assertion.
Cases that change the password are marked *restores* in their Preconditions. These cases run
serially against one `BASE_URL` (TEST-PLAN § Environments and § Risks).

**Toasts:** a toast is referred to by its kind — *a success toast* / *an error toast* — never by
its wording. The PRD fixes no toast text.

## TSD S-0009.01 — TC-01: A signed-in user changes their password from the board
| Field | Value |
|-------|-------|
| Covers | S-0005.02 AC-1, AC-2 (success path) |
| Priority | P1 |
| Automation | automated |
| Preconditions / Test data | Signed in as `DEFAULT_EMAIL` with `DEFAULT_PASSWORD`, on the board. New password `QaNewPass1!`. **Restores:** the last step changes the password back to `DEFAULT_PASSWORD`. |
| Steps (Given / When / Then) | Given I am signed in as `DEFAULT_EMAIL` and the board is shown / And the board header shows a "Change password" button next to "Log out" / When I click "Change password" / Then a dialog opens with three labelled password fields — current password, new password, and confirm new password — plus a submit control and a way to cancel / When I enter `DEFAULT_PASSWORD` as the current password, `QaNewPass1!` as the new password, and `QaNewPass1!` as the confirmation / And I submit the dialog / Then the dialog closes / And a success toast appears / And the board is still shown and I am still signed in / And finally I reopen the dialog and change the password from `QaNewPass1!` back to `DEFAULT_PASSWORD`, which also succeeds |
| Expected result | The board header offers "Change password" beside "Log out", and it opens a dialog with exactly the three labelled password fields. Submitting a correct current password with a matching, valid new password closes the dialog, shows a success toast, and leaves the user signed in on the board — no sign-out, no navigation away. Changing the password back the same way succeeds too, leaving the account on `DEFAULT_PASSWORD`. |

## TSD S-0009.02 — TC-02: The new password replaces the old one across a sign-out
| Field | Value |
|-------|-------|
| Covers | S-0005.02 AC-5 |
| Priority | P1 |
| Automation | automated |
| Preconditions / Test data | Signed in as `DEFAULT_EMAIL` with `DEFAULT_PASSWORD`. New password `QaRoundTrip1!`. **Restores:** the last step changes the password back to `DEFAULT_PASSWORD`. |
| Steps (Given / When / Then) | Given I am signed in and I have changed my password to `QaRoundTrip1!` through the dialog / When I log out / And I try to sign in with `DEFAULT_EMAIL` and the old password `DEFAULT_PASSWORD` / Then the sign-in is refused and the board is not shown / When I sign in with `DEFAULT_EMAIL` and `QaRoundTrip1!` / Then the board is shown / And finally I change the password back to `DEFAULT_PASSWORD` through the dialog |
| Expected result | After a successful change and a sign-out, the old password no longer signs the user in — the sign-in is refused and the board stays hidden — while the new password does sign in and reaches the board. The change therefore persists beyond the browser session that made it. |

## TSD S-0009.03 — TC-03: A wrong current password is refused without signing the user out
| Field | Value |
|-------|-------|
| Covers | S-0005.02 AC-2 (server rejection) |
| Priority | P1 |
| Automation | automated |
| Preconditions / Test data | Signed in as `DEFAULT_EMAIL`. Wrong current password `NotMyPassword9!`, new password `QaNewPass2!`. Password unchanged by this case. |
| Steps (Given / When / Then) | Given I am signed in and the change-password dialog is open / When I enter `NotMyPassword9!` as the current password, `QaNewPass2!` as the new password and the same value as the confirmation / And I submit the dialog / Then an error toast appears / And the dialog stays open with the values I entered still in its fields / And I am still signed in on the board behind the dialog / And the password is unchanged: after closing the dialog, logging out and signing in with `DEFAULT_PASSWORD`, the board is shown |
| Expected result | A wrong current password produces an error toast and keeps the dialog open with the entered values intact; the user stays signed in — a typo must never sign them out — and the stored password is unchanged, so `DEFAULT_PASSWORD` still signs in. |

## TSD S-0009.04 — TC-04: Invalid input is caught by the form before any request is sent
| Field | Value |
|-------|-------|
| Covers | S-0005.02 AC-2 (the three form-level rejections, stated as one rule in the PRD) |
| Priority | P1 |
| Automation | automated |
| Preconditions / Test data | Signed in as `DEFAULT_EMAIL`. Three attempts in one dialog session: a mismatch (`QaNewPass3!` / `QaNewPass4!`), a 7-character new password (`Qa1234!`), and a new password equal to the current one (`DEFAULT_PASSWORD`). Password unchanged by this case. |
| Steps (Given / When / Then) | Given I am signed in and the change-password dialog is open / When I enter `DEFAULT_PASSWORD` as the current password, `QaNewPass3!` as the new password and `QaNewPass4!` as the confirmation, and submit / Then the dialog stays open showing a validation message about the confirmation not matching, and no toast of either kind appears / When I replace both new-password fields with `Qa1234!` — seven characters — and submit / Then the dialog stays open showing a validation message about the new password being too short, and no toast of either kind appears / When I replace both new-password fields with `DEFAULT_PASSWORD`, the same as the current password, and submit / Then the dialog stays open showing a validation message about the new password having to differ from the current one, and no toast of either kind appears / And the password is unchanged: after closing the dialog, logging out and signing in with `DEFAULT_PASSWORD`, the board is shown |
| Expected result | Each of the three invalid inputs the PRD names — a mismatched confirmation, a new password under 8 characters, and a new password equal to the current one — is rejected by the form itself: the dialog stays open with a validation message naming that specific problem, and neither a success toast nor a server error toast appears, which is what shows no request was sent. After all three attempts the stored password is untouched and `DEFAULT_PASSWORD` still signs in. |
