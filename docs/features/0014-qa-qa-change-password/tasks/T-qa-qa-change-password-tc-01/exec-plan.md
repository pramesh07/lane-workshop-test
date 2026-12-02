---
approved_by: ""
approved_at: ""
# planned_behaviors — machine-read count of RED→GREEN cycles (B-N). Leave empty to let
# lane infer from B-N labels below; SET it when an AC becomes a regression guard so
# `lane next` knows the remaining count (frontmatter edits need no re-approval).
planned_behaviors: ""
---
## Exec Plan — Task T-qa-qa-change-password-tc-01
> No plan gate on qa — the approved TEST-CASES.md (TC-01 / snapshot-TSD.md) bounds this plan.

**Case:** TC-01 — "Change password" button opens dialog with correct fields (S-0005.02 AC-1)

**Exploration:** Manually walk the test steps in the browser against the running app: confirm the "Change password" button is visible in the board header next to "Log out", click it, and verify the dialog opens with exactly the three expected fields and a Submit button. Record verdict and screenshot in STORYBOARD.md.

**Environment:**
- App: BASE_URL from `qa-automation/.env` (default `http://localhost:5173`) — never boot the app here
- Browser: Chrome

**Test data:** Register a unique user (`email-{uuid}@example.com` / `OldPass1!`) at the start of the run; log in before the test step.

**Automation (after PASS storyboard):**
- E2E file: `qa-automation/cypress/e2e/spec/change-password/tc-01-button-opens-dialog.cy.ts`
- Approach: register user via UI, navigate to board, assert button presence, click, assert dialog fields

**Open questions:** None.
