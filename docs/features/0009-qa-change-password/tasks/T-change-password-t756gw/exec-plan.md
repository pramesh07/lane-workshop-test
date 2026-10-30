---
approved_by: ""
approved_at: ""
# planned_behaviors — machine-read count of RED→GREEN cycles (B-N). Leave empty to let
# lane infer from B-N labels below; SET it when an AC becomes a regression guard so
# `lane next` knows the remaining count (frontmatter edits need no re-approval).
planned_behaviors: ""
---
## Exec Plan — Task T-change-password-t756gw
> QA case TC-02: no plan gate on qa; the approved TEST-CASES.md bounds this plan. No TDD ledger (Tests: N/A).

**Will build:** (mapped to each AC)
- AC-2 error path: a Cypress-driven STORYBOARD.md for the case, and, only after a PASS storyboard, the e2e spec `qa-automation/cypress/e2e/spec/change-password/tc02-wrong-current-password.cy.ts`.
**Approach:** explore a wrong current password (error toast, dialog open with values kept, user not signed out), black-box through the UI only. The storyboard is driven by a Cypress script (never playwright-cli). Toasts are judged by the Notifications region's `data-type`, never by text. Retries 0 so a flake fails loudly.
**Boundaries & mocks:** nothing faked. The real running app at BASE_URL (http://localhost:5173) with its real backend; this track never boots the frontend, a database or a mock. The case registers its own fresh user, never the seeded or a shared account. The double-click case observes the change request with `cy.intercept` only to count calls, without stubbing it.
**Behaviors (TDD order):** none (QA case, no B-N). Order: explore, storyboard PASS, then automate.
**PR will contain:** STORYBOARD.md, and the spec `tc02-wrong-current-password.cy.ts` once the storyboard passes.
**Open questions / ambiguities:**
- none (BASE_URL http://localhost:5173 is reachable; storyboard explored PASS).
**Path:** L (lean, default)
**Escalation signals hit (≥2 → R):** none
- [ ] Refactor pass done (on green; tests unchanged) — before PR
