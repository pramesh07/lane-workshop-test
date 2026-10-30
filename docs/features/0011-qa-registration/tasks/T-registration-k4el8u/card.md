## Task T-registration-k4el8u — TC-03: Form blocks a confirm-password mismatch and a short password
**Parent:** story S-0011.03 · QA feature 0011 · tests 0004
**Tests:** N/A — QA acceptance case: proof is the storyboard + the e2e, signed in the QA report; the e2e runs in CI
**Exec plan:** short and unsigned — explore the case against the running app at BASE_URL (http://localhost:5173) with a Cypress script, recording STORYBOARD.md; only after a PASS storyboard, automate it. Environment: the already-running app, Chrome, cookies and storage cleared first. Test data: a unique email per run, registered through the Create account form. Spec to write later: `qa-automation/cypress/e2e/spec/registration/tc03-client-validation.cy.ts`; no B-N behaviours (no TDD ledger on a QA case).
