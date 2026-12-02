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
