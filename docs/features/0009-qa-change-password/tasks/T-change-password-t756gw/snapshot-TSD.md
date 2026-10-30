## TSD S-0009.02 — TC-02: Wrong current password shows an error and keeps the user signed in
| Field | Value |
|-------|-------|
| Covers | S-0005.02 AC-2 |
| Priority | P1 |
| Automation | automated |
| Preconditions / Test data | A registered user signed in with password OLD; WRONG is a string that is not OLD; NEW valid |
| Steps (Given / When / Then) | Given the user opened the "Change password" dialog / When the user enters WRONG as the current password, NEW as the new password and NEW as the confirmation / And the user submits / Then an error toast appears / And the dialog stays open with the entered values kept / And the user is still on the board, not signed out |
| Expected result | Error-type toast, dialog open with the three values kept, no redirect to login; signing out and in again with OLD still works |
