# Exploration storyboard — Task T-qa-qa-change-password-tc-01 — TC-01: "Change password" button opens dialog with correct fields
> The frozen case (`snapshot-TSD.md`) walked once, step by step — a screenshot for every step
> (UI). Signed
> at the report gate through its sha256. How to explore: `.lane/assists/qa-storyboard.md`.

**Outcome:** PASS — the "Change password" button sits next to "Log out" and opens a dialog with the three expected fields and a submit button
**Case:** [TC-01](../../TEST-CASES.md#tc-01) · **Report:** [verification.md](verification.md)
**Type:** UI
**Explored-At:** 50fa9d149612f0226b80d8e0b2b3d511a1268ee4 (check/qa-feedbacks)
**Source:** 0005-enhancement-change-password — dev tasks landed: T-change-password-eymo2d, T-change-password-zm4yrk, T-change-password-2f54bj
**Environment:** http://localhost:5173 · Electron 146 (headless) · 1000x660 · Claude Code + Cypress 16.1.1

## Step 1 — Given I am logged in and on the board page
**Did:** registered a new user through the Create account form, which signed in
**Saw:** the "TODO Board" page with the signed-in email and a "Log out" button
**Verdict:** pass
![step 1](exploration/01-board-signed-in.png)

## Step 2 — When I inspect the board header
**Did:** looked at the header area of the board
**Saw:** header holds the search box, the user's email, Export CSV, New task, then "Change password" and "Log out" on the next row
**Verdict:** pass
![step 2](exploration/02-board-header.png)

## Step 3 — Then I see a "Change password" button next to "Log out"
**Did:** located the button in the header
**Saw:** a "Change password" button with a key icon directly left of "Log out"
**Verdict:** pass
![step 3](exploration/03-change-password-button.png)

## Step 4 — When I click **Change password**
**Did:** clicked the "Change password" button
**Saw:** a modal titled "Change password" opened over a blurred board
**Verdict:** pass
![step 4](exploration/04-dialog-opened.png)

## Step 5 — Expected: A "Change password" button is visible in the board header; clicking it opens a modal dialog containing exactly three fields: "Current password", "New password", and "Confirm new password", plus a Submit button.
**Did:** checked the open dialog's contents
**Saw:** exactly three empty fields labelled "Current password", "New password", "Confirm new password"; buttons "Cancel" and "Change password" (the submit button)
**Verdict:** pass
![step 5](exploration/05-dialog-fields.png)

## If not PASS
**Classification:** —
**Bug:** none
**Obstacles:** Case step 5 (a Then restating the Expected) was merged into the Expected step. The case calls the submit button "Submit"; the app labels it "Change password". It is the only submit button, so judged pass; QA may want the case wording aligned. A new user also sees 14 tasks already on the board (outside this case).

> The Cypress spec is NOT written while exploring. PASS (committed) → the e2e and the report.
> FAIL / BLOCKED → stop; the assist says what happens next.

## Evidence
[video](exploration/video.mp4) (Cypress records no trace)

- `exploration/01-board-signed-in.png` — sha256 `8494f14fcefaa3b1d2a0f669a066484ac496fe1a3812fbaa7e02fb8dccb04dce`
- `exploration/02-board-header.png` — sha256 `8494f14fcefaa3b1d2a0f669a066484ac496fe1a3812fbaa7e02fb8dccb04dce`
- `exploration/03-change-password-button.png` — sha256 `8494f14fcefaa3b1d2a0f669a066484ac496fe1a3812fbaa7e02fb8dccb04dce`
- `exploration/04-dialog-opened.png` — sha256 `0612a8101fcda2565b1b3d7b10cc7b80a0630d0e172e3edfc9d348793b15df8a`
- `exploration/05-dialog-fields.png` — sha256 `0612a8101fcda2565b1b3d7b10cc7b80a0630d0e172e3edfc9d348793b15df8a`
- `exploration/video.mp4` — sha256 `44421a2bc63398d274b798c03b5ee5d72604b2136214bf563caadd780cb65ae1`
