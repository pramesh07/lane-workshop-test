## Task T-registration-a8jgem — TC-01: Register, land on the board, log out and sign back in
**Parent:** story S-0011.01 · QA feature 0011 · tests 0004
**Tests:** N/A — QA acceptance case: proof is the storyboard + the e2e, signed in the QA report; the e2e runs in CI
**Exec plan:** Explore the case with a Cypress script against BASE_URL (`http://localhost:5173`, app already running, never booted here) to produce STORYBOARD.md. Test data: a unique email per run, created through the create-account form; no seeded or shared account. Only after a PASS storyboard, automate it as `qa-automation/cypress/e2e/spec/registration/tc01-register-and-sign-in.cy.ts` (Chrome, retries 0, toast judged by `data-type` in the Notifications region).
