# qa-automation

Cypress acceptance suite. It runs against an **already-running** frontend — it never boots the
app, a database or a mock server. Point it at the build under test with `BASE_URL` — either in
the shell or in `.env` (`cp .env.example .env`; git-ignored, shell values win).

```sh
npm ci
BASE_URL=https://qa.example.com npm test                          # whole suite, headless Chrome
BASE_URL=https://qa.example.com npm test cypress/e2e/smoke.cy.ts  # selected specs
BASE_URL=https://qa.example.com npm run test:open                 # interactive runner
```

- Specs live in `cypress/e2e/**/*.cy.ts` (feature specs under `cypress/e2e/spec/`, the path lane counts as tests); retries are 0, so a flake fails loudly.
- Query by role and label (`cy.findByRole`, `cy.findByLabelText` from Testing Library), not CSS.
- Toasts: find them by role (the **Notifications** region, one list item per toast). The one
  `data-*` read allowed is the toast library's own `data-type` (`success` / `error`), because no
  toast wording is fixed by the requirements. Never assert toast text.
- Tests create their own data (e.g. a unique email per run) — never rely on state a previous run left.
- Failure screenshots land in `cypress/screenshots/` (git-ignored).
