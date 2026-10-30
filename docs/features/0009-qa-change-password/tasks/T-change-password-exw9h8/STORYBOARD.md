---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-30"
approved_sha256: "5a4ad9e69e8e89a61212c757666ee2479e9c2284f56a00ecfd661837139c25f2"
---
# Exploration storyboard — Task T-change-password-exw9h8 — TC-01: Full journey — change, log out, old rejected, new accepted
> The frozen case (`snapshot-TSD.md`, beside this file) walked on the running app, one section
> per step, a screenshot each. A task step of the `qa` kind: `lane done` refuses while this file
> is missing or still carries a `<…>` placeholder. It has no stamp of its own — QA signs it at
> the report gate, where `verification.md` carries this file's sha256.
> How to explore: `.lane/assists/qa-storyboard.md` (`lane next T-change-password-exw9h8` serves it).

**Case:** S-0009.01 — TC-01 (frozen in `snapshot-TSD.md`)
**Explored-At:** 3cd4dad641126e42290014e8c4bd50fac32eca28 (qa-flow)
**Source:** 0005 (change-password) — dev tasks landed: none — already built (TEST-PLAN Answer: Yes; T-change-password-2f54bj, -eymo2d, -zm4yrk landed)
**Environment:** http://localhost:5173 · Chrome 156 (headless, via Cypress 16.1.1) · 1000x660 (Cypress default)
**Explorer:** Claude (Sonnet 5.5) + Cypress 16.1.1 throwaway script (kept in scratchpad, not in the repo)

**Precondition / test data (setup, not a case step):** fresh user registered through the Create account form (fields observed: Email, Password, Confirm password) as `tc01-1793290477096@example.com` with OLD = `OldPassw0rd!x1`; registration signed the user in, so the user was logged out before Step 1. NEW = `NewPassw0rd!y2` (valid, different). Evidence: 00a, 00b.
![precondition register form](exploration/00a-precondition-register-form.png)
![precondition registered](exploration/00b-precondition-registered.png)

## Step 1 — Given the user signs in with OLD
**Did:** On the Sign in form typed the email and OLD, clicked Sign in.
**Saw:** The TODO Board was shown (heading "TODO Board", user email in the header, Change password and Log out buttons). No error toast.
**Verdict:** pass
![step 1](exploration/01b-signed-in-board.png)
![step 1 form](exploration/01a-login-form-filled-old.png)

## Step 2 — When the user changes the password from OLD to NEW through the dialog
**Did:** Clicked Change password; in the dialog filled Current password = OLD, New password = NEW, Confirm new password = NEW; clicked the dialog's Change password submit.
**Saw:** The dialog closed and a toast appeared in the Notifications region with data-type="success". No error shown.
**Verdict:** pass
![step 2 filled](exploration/02a-dialog-filled.png)
![step 2 submitted](exploration/02b-after-submit.png)

## Step 3 — Then the user stays on the board
**Did:** Re-read the page after the submit.
**Saw:** Still at http://localhost:5173/ showing the TODO Board with the user's email in the header; no login form.
**Verdict:** pass
![step 3](exploration/03-still-on-board.png)

## Step 4 — When the user logs out
**Did:** Clicked Log out.
**Saw:** The Sign in form was shown; the board was gone.
**Verdict:** pass
![step 4](exploration/04-logged-out.png)

## Step 5 — And tries to sign in with OLD
**Did:** Typed the email and OLD, clicked Sign in.
**Saw:** A toast appeared in the Notifications region with data-type="error". The password field was emptied; the Sign in form remained.
**Verdict:** pass
![step 5 form](exploration/05a-login-form-old.png)
![step 5 submitted](exploration/05b-after-old-attempt.png)

## Step 6 — Then sign-in is refused with an error and the user stays on the login page
**Did:** Re-read the page after the OLD attempt.
**Saw:** An error-type toast (data-type="error") was present; the Sign in form was still shown at http://localhost:5173/; no board.
**Verdict:** pass
![step 6](exploration/06-old-refused.png)

## Step 7 — When the user signs in with NEW
**Did:** Cleared and typed the email and NEW, clicked Sign in.
**Saw:** The TODO Board was shown.
**Verdict:** pass
![step 7 form](exploration/07a-login-form-new.png)
![step 7 submitted](exploration/07b-after-new-signin.png)

## Step 8 — Then the board is shown
**Did:** Re-read the page after the NEW sign-in.
**Saw:** The TODO Board (heading, columns, user email in header, Change password / Log out buttons); no login form.
**Verdict:** pass
![step 8](exploration/08-board-shown.png)

## Step 9 — Expected result: After the change the user remains signed in; OLD no longer signs in; NEW signs in and reaches the board
**Did:** Compared steps 2-3 (still signed in after the change), 5-6 (OLD refused, error toast, stayed on login) and 7-8 (NEW signed in, board shown).
**Saw:** All three parts held as described.
**Verdict:** pass
![step 9](exploration/09-expected-result-board.png)

## Outcome
**Outcome:** PASS
**Classification:** —
> The e2e does not exist yet and is NOT written while exploring. Commit this file first.
> PASS (committed, every verdict pass) → only then write the e2e and the QA report (`.lane/assists/qa-storyboard.md`, "After a PASS").
> FAIL / BLOCKED → stop here; the same assist says what happens next. Never write the e2e.

### Bug
none

### Obstacles
- No Cypress trace exists: Cypress records none; evidence is the per-step screenshots and the video.
- The case's Step 1 presumes a registered user, so registration (and a logout, since registration auto-signs in) was done first as setup.
- Toasts were judged by type only (Notifications region, sonner data-type), not by text.

### Artifacts
- [video](exploration/video.mp4) — the Cypress run, one screenshot per step beside it (no trace: Cypress records none)

## Evidence manifest
| File | sha256 |
|------|--------|
| exploration/00a-precondition-register-form.png | c9121c68f00cf5737b16f3b5816a8e2c31817d3af0c621719cf1ea0970c7799b |
| exploration/00b-precondition-registered.png | f5f36a10e33849fa56bd51b108dc9246688d6cf1347253d6e57c1cca1a352bd3 |
| exploration/01a-login-form-filled-old.png | 4747ffadfd0601f953c98693c8c06c23567fa164584fc39edaab496b94348851 |
| exploration/01b-signed-in-board.png | f5f36a10e33849fa56bd51b108dc9246688d6cf1347253d6e57c1cca1a352bd3 |
| exploration/02a-dialog-filled.png | 3cc7666d8ee6b705a06f920e23e22d3ea4df474ae6aa74b9f0727d2572d7238d |
| exploration/02b-after-submit.png | 34881f923c9ddc9b52c2c77fb748f27206b8a35f3e702b20691cca599010b3b9 |
| exploration/03-still-on-board.png | 34881f923c9ddc9b52c2c77fb748f27206b8a35f3e702b20691cca599010b3b9 |
| exploration/04-logged-out.png | bf05dc6204b75ce310adf8a0715ff6236a8ed4cb2db5678010bba83eca3b5a0b |
| exploration/05a-login-form-old.png | f0cbb6130dee6bbf11e2710aa6c35c7e58724415fff67785aa945227a32ae123 |
| exploration/05b-after-old-attempt.png | b0c3ed2c948df13c8cfb3f2e15c08d0b0b91051811a2a29d33f8b1ea9ed162b5 |
| exploration/06-old-refused.png | b0c3ed2c948df13c8cfb3f2e15c08d0b0b91051811a2a29d33f8b1ea9ed162b5 |
| exploration/07a-login-form-new.png | b134467d96f4c5fdef48d903054d3e699348701fcf56fe3f54d688f9e89dbf29 |
| exploration/07b-after-new-signin.png | fa771d994b3dd031398d20af78a61c50b4d474a1e5aff6f7c4901935b3865e6c |
| exploration/08-board-shown.png | fa771d994b3dd031398d20af78a61c50b4d474a1e5aff6f7c4901935b3865e6c |
| exploration/09-expected-result-board.png | fa771d994b3dd031398d20af78a61c50b4d474a1e5aff6f7c4901935b3865e6c |
| exploration/video.mp4 | e827da2de74e9a0f757909a38fc111c48e3f227be61e5a06dfdfc33fc55c602e |
