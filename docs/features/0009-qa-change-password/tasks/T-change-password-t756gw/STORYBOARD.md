---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-30"
approved_sha256: "d7a2250a6a42079adbbfba3e3c9ac42de08217d1a566b17cd4c8439f30d2f714"
---
# Exploration storyboard — Task T-change-password-t756gw — TC-02: Wrong current password shows an error and keeps the user signed in
> The frozen case (`snapshot-TSD.md`, beside this file) walked on the running app, one section
> per step, a screenshot each. A task step of the `qa` kind: `lane done` refuses while this file
> is missing or still carries a `<…>` placeholder. It has no stamp of its own — QA signs it at
> the report gate, where `verification.md` carries this file's sha256.
> How to explore: `.lane/assists/qa-storyboard.md` (`lane next T-change-password-t756gw` serves it).

**Case:** S-0009.02 — TC-02 (frozen in `snapshot-TSD.md`)
**Explored-At:** 3cd4dad641126e42290014e8c4bd50fac32eca28 (qa-flow)
**Source:** 0005-enhancement-change-password — dev tasks landed: T-change-password-2f54bj, T-change-password-eymo2d, T-change-password-zm4yrk (TEST-PLAN Answer: Yes — already built)
**Environment:** http://localhost:5173 · Chrome 156 (headless) · 1000x660
**Explorer:** Claude (Sonnet 5.5) + Cypress 16.1.1

Test data: fresh user registered through the registration form (Email / Password / Confirm password), email `tc02-<timestamp>@example.com`; OLD = `OldPass#123`, WRONG = `WrongPass#999`, NEW = `NewPass#456`. Registering signs the user in on the board.

## Step 1 — Given the user opened the "Change password" dialog
**Did:** Registered a fresh user (signed in on the board), clicked the "Change password" button.
**Saw:** A "Change password" dialog over the board with empty Current password, New password and Confirm new password fields, Cancel and Change password buttons.
**Verdict:** pass
![step 1](exploration/01-dialog-open.png)

## Step 2 — When the user enters WRONG as the current password, NEW as the new password and NEW as the confirmation
**Did:** Typed WRONG into Current password, NEW into New password, NEW into Confirm new password.
**Saw:** All three fields filled (masked), Change password button enabled.
**Verdict:** pass
![step 2](exploration/02-values-entered.png)

## Step 3 — And the user submits
**Did:** Clicked the dialog's "Change password" submit button.
**Saw:** The request was sent and a toast appeared in the bottom-right corner; the dialog stayed on screen.
**Verdict:** pass
![step 3](exploration/03-submitted.png)

## Step 4 — Then an error toast appears
**Did:** Waited for a toast in the Notifications region and read its `data-type`.
**Saw:** One toast with `data-type="error"` (red circled-x icon) in the Notifications region.
**Verdict:** pass
![step 4](exploration/04-toast.png)

## Step 5 — And the dialog stays open with the entered values kept
**Did:** Read the three inputs' values and whether the dialog was present.
**Saw:** Dialog still open; Current password = WRONG, New password = NEW, Confirm new password = NEW (all unchanged).
**Verdict:** pass
![step 5](exploration/05-dialog-kept.png)

## Step 6 — And the user is still on the board, not signed out
**Did:** Read the URL and the page behind the dialog.
**Saw:** URL still `http://localhost:5173/`; the board (TODO Board, user email, Export CSV, New tasks, Log out, columns) is rendered behind the dialog; no login page.
**Verdict:** pass
![step 6](exploration/06-still-on-board.png)

## Step 7 — Expected result: Error-type toast, dialog open with the three values kept, no redirect to login; signing out and in again with OLD still works
**Did:** Cancelled the dialog, clicked "Log out", signed in again with the same email and OLD.
**Saw:** Login page after Log out; signing in with OLD succeeded and showed the board for the same user. Error toast, dialog with kept values and no redirect to login were as in steps 4–6.
**Verdict:** pass
![step 7a](exploration/07a-signed-out.png)
![step 7](exploration/07-relogin-old-works.png)

## Outcome
**Outcome:** PASS
**Classification:** —
> The e2e does not exist yet and is NOT written while exploring. Commit this file first.
> PASS (committed, every verdict pass) → only then write the e2e and the QA report (`.lane/assists/qa-storyboard.md`, "After a PASS").
> FAIL / BLOCKED → stop here; the same assist says what happens next. Never write the e2e.

### Bug
none

### Obstacles
- No trace: Cypress records none.
- The error toast arrives after the request returns, so the script waits for the toast element before screenshotting (an earlier take shot too early and was discarded and re-run).

### Artifacts
- [video](exploration/video.mp4) — the Cypress run, one screenshot per step beside it (no trace: Cypress records none)

## Evidence manifest
| File | sha256 |
|------|--------|
| exploration/01-dialog-open.png | 9add9b8711c40887f6bb131aca3555645511fdbc8bba35666d81c88b0693f73b |
| exploration/02-values-entered.png | 450327dabe2ad44d1a43d437afa57990a71061f464082998fe65f6110f673861 |
| exploration/03-submitted.png | 22d65f5b753a1e63113adba50f84543581700d1552b9099b1797d12de8cd8d91 |
| exploration/04-toast.png | 22d65f5b753a1e63113adba50f84543581700d1552b9099b1797d12de8cd8d91 |
| exploration/05-dialog-kept.png | 22d65f5b753a1e63113adba50f84543581700d1552b9099b1797d12de8cd8d91 |
| exploration/06-still-on-board.png | 22d65f5b753a1e63113adba50f84543581700d1552b9099b1797d12de8cd8d91 |
| exploration/07-relogin-old-works.png | 74f290836b87ab65a1b5c8b07252a4246a392fc063a63a0cf5c5aa9ef66a2ab3 |
| exploration/07a-signed-out.png | 36d88e4e65ebd005355504735b21ce7752917973e513b44966579bef0f789ffb |
| exploration/video.mp4 | 9d1a9e9e5ce69f4cd214e53740633fe85bc6d6f0e00443017971b62a0aae5583 |
