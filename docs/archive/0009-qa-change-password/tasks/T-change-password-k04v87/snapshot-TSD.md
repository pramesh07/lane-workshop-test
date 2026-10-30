## TSD S-0009.03 — TC-03: Double click sends one request
| Field | Value |
|-------|-------|
| Covers | S-0005.02 AC-3 |
| Priority | P1 |
| Automation | automated |
| Preconditions / Test data | A registered user signed in with password OLD; NEW valid; the change request is observed by the test so its calls can be counted |
| Steps (Given / When / Then) | Given the user opened the "Change password" dialog and filled valid values / When the user double-clicks submit / Then the submit button is disabled while the request is in flight / And exactly one change request is sent / And exactly one success toast appears / And the dialog closes |
| Expected result | One request, one success-type toast, button disabled during the request, dialog closed, user still on the board |
