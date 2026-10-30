## TSD S-0009.01 — TC-01: Full journey — change, log out, old rejected, new accepted
| Field | Value |
|-------|-------|
| Covers | S-0005.02 AC-5 (e2e) |
| Priority | P1 |
| Automation | automated |
| Preconditions / Test data | A registered user with password OLD; chosen NEW valid and different |
| Steps (Given / When / Then) | Given the user signs in with OLD / When the user changes the password from OLD to NEW through the dialog / Then the user stays on the board / When the user logs out / And tries to sign in with OLD / Then sign-in is refused with an error and the user stays on the login page / When the user signs in with NEW / Then the board is shown |
| Expected result | After the change the user remains signed in; OLD no longer signs in; NEW signs in and reaches the board |
