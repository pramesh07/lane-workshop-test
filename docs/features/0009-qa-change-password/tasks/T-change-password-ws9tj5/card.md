## Task T-change-password-ws9tj5 — TC-02: Change password successfully
**Parent:** story S-0009.02 · QA feature 0009 · tests 0005
**Tests:** N/A — QA acceptance case: proof is the storyboard + the e2e, signed in the QA report; the e2e runs in CI
**Exec plan:** short and unsigned — explore the case with a throwaway Cypress script against `BASE_URL`, then (only after a PASS storyboard) automate it as `qa-automation/cypress/e2e/spec/change-password/tc02-*.cy.ts`; the run registers its own unique user (starting password `OldPass#123`); no B-N behaviours (no TDD ledger on a QA case)
