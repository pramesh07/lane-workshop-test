## Task T-change-password-exw9h8 — TC-01: Full journey — change, log out, old rejected, new accepted
**Parent:** story S-0009.01 · QA feature 0009 · tests 0005
**Tests:** N/A — QA acceptance case: proof is the storyboard + the e2e, signed in the QA report; the e2e runs in CI
**Exec plan:** short and unsigned — explore the case with a Cypress-driven storyboard against BASE_URL (http://localhost:5173, app already running), registering a fresh user for the run; only after a PASS storyboard, automate it as `qa-automation/cypress/e2e/spec/change-password/tc01-full-journey.cy.ts` (toasts judged by `data-type`, retries: 0); no B-N behaviours (no TDD ledger on a QA case)
