---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-11-26"
approved_sha256: "cd5a21864c566669f5e82586db440dc5b398a7a43ae1995ed72e590821249891"
---
# Test Cases 0014 — Change password (signed-in user)
> Gate 2 of 3. One `## TSD S-0014.nn — TC-nn: <title>` section per case, each its own
> story id; each becomes one QA task, frozen at `lane start`. Use `###` or plain bold lines inside
> a case, never `##`. How to write and break them down: `.lane/assists/qa-test-cases.md`.
> Execution fields (Actual Result, Status, Executed Date, Screenshot / Evidence) are not written
> here — the case's storyboard and QA report record them.

## TSD S-0014.01 — TC-01: "Change password" button opens dialog with correct fields
**Description:** Verifies that a "Change password" button is present in the board header and that clicking it opens a dialog with current-password, new-password, and confirm-new-password fields.
**Prerequisites:** A unique registered user is logged in and viewing the board.

**Test Steps:**
1. Given I am logged in and on the board page
2. When I inspect the board header
3. Then I see a "Change password" button next to "Log out"
4. When I click **Change password**
5. Then a dialog opens containing "Current password", "New password", and "Confirm new password" fields

**Input Data:** N/A
**Expected Result:** A "Change password" button is visible in the board header; clicking it opens a modal dialog containing exactly three fields: "Current password", "New password", and "Confirm new password", plus a Submit button.
**Labels:** positive-flow,automated,ux
**References:** S-0005.02 AC-1

## TSD S-0014.02 — TC-02: Successful password change shows success toast and keeps user on board
**Description:** Verifies that submitting valid current and new passwords closes the dialog, shows a success toast, and leaves the user on the board still signed in.
**Prerequisites:** A unique registered user logged in with password `OldPass1!` is viewing the board; the "Change password" dialog is open.

**Test Steps:**
1. Given I am logged in and the "Change password" dialog is open
2. When I type `OldPass1!` in "Current password"
3. And I type `NewPass2@` in "New password"
4. And I type `NewPass2@` in "Confirm new password"
5. And I click **Submit**

**Input Data:** Current password: OldPass1!; New password: NewPass2@; Confirm new password: NewPass2@
**Expected Result:** A `data-type=success` toast appears in the Notifications region; the dialog is no longer visible; the board page remains loaded with the user still signed in.
**Labels:** positive-flow,automated
**References:** S-0005.02 AC-2

## TSD S-0014.03 — TC-03: Wrong current password shows error toast and keeps dialog open
**Description:** Verifies that an incorrect current password causes the server to return an error, displayed as an error toast, while the dialog stays open with the entered values intact.
**Prerequisites:** A unique registered user logged in with password `OldPass1!` is viewing the board; the "Change password" dialog is open.

**Test Steps:**
1. Given I am logged in and the "Change password" dialog is open
2. When I type `WrongPass9!` in "Current password"
3. And I type `NewPass2@` in "New password"
4. And I type `NewPass2@` in "Confirm new password"
5. And I click **Submit**

**Input Data:** Current password: WrongPass9!; New password: NewPass2@; Confirm new password: NewPass2@
**Expected Result:** A `data-type=error` toast appears in the Notifications region; the dialog stays open with the previously entered values visible; the user remains signed in and no password change occurs.
**Labels:** negative-flow,automated,security
**References:** S-0005.02 AC-2

## TSD S-0014.04 — TC-04: Old password rejected and new password accepted after change
**Description:** Verifies the full session cycle: after a successful password change, the old password is rejected on the login form and the new password is accepted.
**Prerequisites:** A unique registered user is logged in with password `OldPass1!` and the "Change password" dialog is open.

**Test Steps:**
1. Given I am logged in and the "Change password" dialog is open
2. When I type `OldPass1!` in "Current password", `NewPass2@` in "New password", and `NewPass2@` in "Confirm new password"
3. And I click **Submit** and the success toast appears and the dialog closes
4. When I click **Log out**
5. And I try to sign in with `OldPass1!`
6. And I sign in with `NewPass2@`

**Input Data:** Email: unique per run; Current (old) password: OldPass1!; New password: NewPass2@
**Expected Result:** Step 5 — the login form shows an authentication error and the user is not signed in; Step 6 — login succeeds and the board is loaded.
**Labels:** positive-flow,automated,security
**References:** S-0005.02 AC-5

## TSD S-0014.05 — TC-05: Mismatched confirm-password blocked before request
**Description:** Verifies that when "Confirm new password" does not match "New password", a client-side validation error appears and no network request is sent.
**Prerequisites:** A unique registered user is logged in; the "Change password" dialog is open.

**Test Steps:**
1. Given I am logged in and the "Change password" dialog is open
2. When I type `OldPass1!` in "Current password"
3. And I type `NewPass2@` in "New password"
4. And I type `Different3#` in "Confirm new password"
5. And I click **Submit**

**Input Data:** Current password: OldPass1!; New password: NewPass2@; Confirm new password: Different3#
**Expected Result:** A validation error message is shown inside the dialog before any network request is sent; the dialog stays open.
**Labels:** negative-flow,automated
**Comments:** AC-2 states "a confirm mismatch … is caught in the form before any request is sent."
**References:** S-0005.02 AC-2

## TSD S-0014.06 — TC-06: New password shorter than 8 characters blocked before request
**Description:** Verifies that a new password of 7 characters (one below the minimum) triggers a client-side validation error without sending a request.
**Prerequisites:** A unique registered user is logged in; the "Change password" dialog is open.

**Test Steps:**
1. Given I am logged in and the "Change password" dialog is open
2. When I type `OldPass1!` in "Current password"
3. And I type `Pass12!` in "New password"
4. And I type `Pass12!` in "Confirm new password"
5. And I click **Submit**

**Input Data:** Current password: OldPass1!; New password: Pass12! (7 characters); Confirm new password: Pass12!
**Expected Result:** A validation error message is shown inside the dialog before any network request is sent; the dialog stays open.
**Labels:** edge-case,automated
**References:** S-0005.02 AC-2

## TSD S-0014.07 — TC-07: New password same as current blocked before request
**Description:** Verifies that setting the new password equal to the current one triggers a client-side validation error without sending a request.
**Prerequisites:** A unique registered user is logged in; the "Change password" dialog is open.

**Test Steps:**
1. Given I am logged in and the "Change password" dialog is open
2. When I type `OldPass1!` in "Current password"
3. And I type `OldPass1!` in "New password"
4. And I type `OldPass1!` in "Confirm new password"
5. And I click **Submit**

**Input Data:** Current password: OldPass1!; New password: OldPass1! (same as current); Confirm new password: OldPass1!
**Expected Result:** A validation error message is shown inside the dialog before any network request is sent; the dialog stays open.
**Labels:** edge-case,automated
**Comments:** AC-2 states "a new password equal to the current one is caught in the form before any request is sent."
**References:** S-0005.02 AC-2

## TSD S-0014.08 — TC-08: Submit button disabled while request is in flight
**Description:** Verifies that the Submit button becomes disabled from the moment the request is sent until a response is received, preventing a double submission.
**Prerequisites:** A unique registered user is logged in; the "Change password" dialog is open.

**Test Steps:**
1. Given I am logged in and the "Change password" dialog is open with a network delay intercepted on the change-password request
2. When I type `OldPass1!` in "Current password", `NewPass2@` in "New password", and `NewPass2@` in "Confirm new password"
3. And I click **Submit**
4. Then the Submit button is disabled before the response arrives
5. When the intercepted request is released and the response arrives

**Input Data:** Current password: OldPass1!; New password: NewPass2@; Confirm new password: NewPass2@
**Expected Result:** The Submit button's disabled state is set while the request is pending; a second click during this window does not send a duplicate request; the button re-enables (or the dialog closes on success) once the response arrives.
**Labels:** edge-case,automated
**References:** S-0005.02 AC-3

## TSD S-0014.09 — TC-09: Cancelling the dialog clears all three fields
**Description:** Verifies that closing or cancelling the dialog resets all three fields so they are empty the next time the dialog is opened.
**Prerequisites:** A unique registered user is logged in and viewing the board.

**Test Steps:**
1. Given I am logged in and the "Change password" dialog is open
2. When I type `OldPass1!` in "Current password", `NewPass2@` in "New password", and `NewPass2@` in "Confirm new password"
3. And I click **Cancel** or the dialog close button
4. Then the dialog closes
5. When I click **Change password** again to reopen the dialog

**Input Data:** Current password: OldPass1!; New password: NewPass2@; Confirm new password: NewPass2@
**Expected Result:** The dialog closes on cancel; on reopening, all three fields are empty.
**Labels:** positive-flow,automated,ux
**References:** S-0005.02 AC-3
