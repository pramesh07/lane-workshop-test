# ADR 0002 — Playwright for the acceptance (QA) track
**Status:** Accepted
**Context:** The constitution ruled out frontend tests, Playwright/E2E and dev-server testing,
so every feature was verified only by the dev-written backend pytest suite plus human review of
the frontend. The QA track of an approved PRD (lane's `acceptance` kind, first used for 0005 —
registration) needs a second, independent oracle written from the PRD rather than from the code,
and it has to exercise the real browser flow that pytest can't reach. On 2026-10-06 the
0005 test plan's owner chose Playwright for it.
**Decision:** Acceptance-kind tasks are tested with Playwright, in a self-contained `e2e/`
package (`@playwright/test` pinned to an exact version), Chromium only, `retries: 0`. The
harness boots its own stack: the compose Postgres (reused if already listening on 5435), its
own `todo_e2e` database, the backend on port 8100 and the built frontend served by
`vite preview` on 4173. All config goes through env. lane routes `e2e/` tests to a runner scoped
`acceptance`. Dev tasks are unchanged: backend pytest plus human review and `npm run build`,
with no Playwright inside a dev task.
**Consequences:** Running QA needs Node, Docker and a Chromium download. Dev tasks never pay for
it, because the `e2e` runner never runs in a dev task. Acceptance tests are black-box: role and
label selectors and the public API only, never app internals. A flaky test fails the run rather
than being retried. Cross-browser coverage and frontend unit tests are still out.
