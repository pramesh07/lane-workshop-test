---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-30"
approved_sha256: "aee2bdd360afc2c4ec8a084dd7c02bd81a94ea88520c2c9ac3f6e6253142f12e"
---
# Exploration storyboard — Task T-change-password-k04v87 — TC-03: Double click sends one request
> The frozen case (`snapshot-TSD.md`, beside this file) walked on the running app, one section
> per step, a screenshot each. A task step of the `qa` kind: `lane done` refuses while this file
> is missing or still carries a `<…>` placeholder. It has no stamp of its own — QA signs it at
> the report gate, where `verification.md` carries this file's sha256.
> How to explore: `.lane/assists/qa-storyboard.md` (`lane next T-change-password-k04v87` serves it).

**Case:** S-0009.03 — TC-03 (frozen in `snapshot-TSD.md`)
**Explored-At:** 3cd4dad641126e42290014e8c4bd50fac32eca28 (qa-flow)
**Source:** 0005-enhancement-change-password — dev tasks landed: none — already built (TEST-PLAN Answer: Yes — already built)
**Environment:** http://localhost:5173 · Chrome 156 (headless, Cypress 16.1.1) · Cypress default viewport 1000x660
**Explorer:** Claude (claude-sonnet-5-5) + Cypress 16.1.1 throwaway script (scratchpad, not committed)

Test data: user `qa-tc03-1793290512963@example.com`, created fresh through the registration form (Email, Password, Confirm password), password OLD = `OldPass#12345`, NEW = `NewPass#67890`. Registration signed the user in to the board. The change request was observed with a pass-through `cy.intercept` (counting only; no stub, no assertion).

## Step 1 — Given the user opened the "Change password" dialog and filled valid values
**Did:** Registered a unique user via the form; on the board clicked "Change password"; typed OLD in "Current password", NEW in "New password" and in "Confirm new password".
**Saw:** The "Change password" dialog open over the board with the three password fields filled (masked) and the "Change password" submit button enabled.
**Verdict:** pass
![step 1](exploration/01-dialog-open-filled-valid.png)

## Step 2 — When the user double-clicks submit
**Did:** Double-clicked the dialog's "Change password" submit button (`dblclick`); screenshot right after.
**Saw:** The dialog still open with the submit button faded (disabled) while the request ran.
**Verdict:** pass
![step 2](exploration/02-after-double-click.png)

## Step 3 — Then the submit button is disabled while the request is in flight
**Did:** A DOM observer (read-only) logged the submit button's `disabled` state through the click.
**Saw:** Button enabled before the click; `disabled = true` from about 27 ms after the double click until the response arrived about 700 ms later, then enabled again about 8 ms before the dialog closed. Disabled for the whole in-flight period; step 2's screenshot shows it.
**Verdict:** pass
![step 3](exploration/02-after-double-click.png)

## Step 4 — And exactly one change request is sent
**Did:** Pass-through `cy.intercept` on `**/api/**` recorded every request made from the double click on.
**Saw:** Exactly one request: `POST http://localhost:8000/api/auth/change-password`. Count = 1.
**Verdict:** pass
![step 4](exploration/03-toast-shown.png)

## Step 5 — And exactly one success toast appears
**Did:** Read the Notifications region and the toast library's `data-type` (not the text) at every DOM change.
**Saw:** One toast with `data-type="success"` (screenshot shows it); never more than one toast, no error-type toast.
**Verdict:** pass
![step 5](exploration/03-toast-shown.png)

## Step 6 — And the dialog closes
**Did:** Waited for the dialog to go away, screenshot.
**Saw:** The dialog is gone and the board is visible.
**Verdict:** pass
![step 6](exploration/04-dialog-closed-board.png)

## Step 7 — Expected result: One request, one success-type toast, button disabled during the request, dialog closed, user still on the board
**Did:** Collected the final state: URL, toasts, dialog, request count.
**Saw:** One request; one success-type toast; button disabled during the request; dialog closed; URL `http://localhost:5173/` with the TODO Board showing the user's email (still signed in, still on the board).
**Verdict:** pass
![step 7](exploration/04-dialog-closed-board.png)

## Outcome
**Outcome:** PASS
**Classification:** —
> The e2e does not exist yet and is NOT written while exploring. Commit this file first.
> PASS (committed, every verdict pass) → only then write the e2e and the QA report (`.lane/assists/qa-storyboard.md`, "After a PASS").
> FAIL / BLOCKED → stop here; the same assist says what happens next. Never write the e2e.

### Bug
none

### Obstacles
- Cypress records no trace; the video and one screenshot per step are the evidence.
- Screenshots 03 and 04 are byte-identical (same page state, toast still visible after the dialog closed), and steps 3-4 reuse screenshots 02 and 03: the disabled state and the request count are not separately photographable, so they were read from a DOM observer and the intercept.
- The exploration script is plain JS in the scratchpad, selecting by element id and `[role=dialog]` (the throwaway script is not the e2e).

### Artifacts
- [video](exploration/video.mp4) — the Cypress run, one screenshot per step beside it (no trace: Cypress records none)

## Evidence manifest
| File | sha256 |
|------|--------|
| exploration/01-dialog-open-filled-valid.png | f026d76ab1f43c57f0aaf9e3f5386e823307919268d1e3a27087c9aa07c549c8 |
| exploration/02-after-double-click.png | ad4b7da1c04148c7351690698296e7c4e17364deb4edad2f2a0e4ae8911020f3 |
| exploration/03-toast-shown.png | 07dffbce056c053a250ebdf2f426625bb95fd5372cdcfc472ef9ce14934858db |
| exploration/04-dialog-closed-board.png | 07dffbce056c053a250ebdf2f426625bb95fd5372cdcfc472ef9ce14934858db |
| exploration/video.mp4 | bdb4361d391dc076ccf57feab50af3fdc1ae8d370df419c3dfab8af3feb08f64 |
