## Task T-registration-e1b5d3 — TC-03: Registering an already-registered email shows an error and stays on the form
**Parent:** story S-0011.03 · QA feature 0011 · tests 0004
**Tests:** N/A — QA acceptance case: proof is the storyboard + the e2e, signed in the QA report; the e2e runs in CI
**Exec plan:** Explore the case with a Cypress script against BASE_URL (`http://localhost:5173`, app already running, never booted here) to produce STORYBOARD.md. Test data: a unique email per run, created through the create-account form; no seeded or shared account. Only after a PASS storyboard, automate it as `qa-automation/cypress/e2e/spec/registration/tc03-duplicate-email.cy.ts` (Chrome, retries 0, toast judged by `data-type` in the Notifications region).
