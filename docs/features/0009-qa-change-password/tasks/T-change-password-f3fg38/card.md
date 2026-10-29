## Task T-change-password-f3fg38 — TC-03: Change, log out and sign in with the new password
**Parent:** story S-0009.03 · QA feature 0009 · tests 0005
**Tests:** N/A — QA acceptance case: proof is the storyboard + the e2e, signed in the QA report; the e2e runs in CI
**Exec plan:** short and unsigned — explore the case with a throwaway Cypress script against `BASE_URL`, then (only after a PASS storyboard) automate it as `qa-automation/cypress/e2e/spec/change-password/tc03-*.cy.ts`; the run registers its own unique user (starting password `OldPass#123`); no B-N behaviours (no TDD ledger on a QA case)
