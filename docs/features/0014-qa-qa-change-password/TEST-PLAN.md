---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-11-26"
approved_sha256: "f066aa913ab1feeec893e3a77b3e846e55be38424cec8987037623a6eb179f51"
---
# Test Plan 0014 — Change password (signed-in user)
**Source PRD:** docs/features/0005-enhancement-change-password/PRD.md (sha256 85bee696bbf1)
**Source TSD:** docs/features/0005-enhancement-change-password/TSD.md (sha256 e036346a77c2)

**Is the feature already built?** (tick exactly one)
- [ ] No — the dev team will build it (each QA task waits for the dev tasks to land)
- [x] Yes — it is already on trunk (QA explores now)
**Answer:** Yes — all 3 dev tasks landed into check/qa-feedbacks

**Plan depth:** full — two stories; S-0005.02 has five ACs covering UI validation, server-error handling, session behaviour, and double-submit guard

> Gate 1 of 3. Written from the PRD, never from the code. `minimal` = only the lines above;
> `full` = the sections below too. How to fill it: `.lane/assists/qa-test-plan.md`.

## Summary
Tests the browser-side change-password flow end to end: the dialog UI, client-side validation,
server-error display, and the full log-in → change → log-out → verify cycle. The backend API
(S-0005.01) and its invariants are owned by the dev pytest suite and are not retested here.

## Coverage
| Story | ACs | What we check |
|-------|-----|---------------|
| S-0005.02 | AC-1 | "Change password" button visible in board header; dialog opens with current-password, new-password, and confirm-new-password fields |
| S-0005.02 | AC-2 | Valid change → success toast (`data-type=success`), dialog closes, user stays on board; wrong current password → error toast (`data-type=error`), dialog stays open with entered values; client-side rule violations fire before any request |
| S-0005.02 | AC-3 | Submit button disabled while request in flight (double-submit blocked); cancel/close clears all three fields |
| S-0005.02 | AC-5 | Full e2e: log in → open dialog → change password → stay on board → log out → old password rejected → new password accepted |

**Extra cases** (negative / boundary the PRD implies):
- confirm-new-password ≠ new-password → client-side validation error, no request sent
- new-password shorter than 8 characters → client-side error before request
- new-password equal to current-password → client-side error before request
- Server returns non-400 error → error toast shown, dialog stays open with values preserved

**Not tested:**
- S-0005.01 AC-1 through AC-6 — backend API behaviors; owned by dev pytest suite
- S-0005.01 AC-7 — HTTP e2e in the backend test suite; `cy.request`-level, out of UI scope
- S-0005.02 AC-4 — `useAuth` wiring, bearer auth, no browser-storage invariant; not observable through the UI

## Environment
| What | Value |
|------|-------|
| App | `BASE_URL` from `qa-automation/.env` (default `http://localhost:5173`) — Cypress never boots the app |
| Browsers | Chrome (default), Electron |
| Test data | Each test registers a unique email per run; no shared accounts or pre-seeded state |
| E2E folder | `qa-automation/cypress/e2e/spec/change-password/` |

## Risks
| Risk | Mitigation |
|------|------------|
| Toast selector breaks if wording changes | Assert only `data-type` on the Notifications region item, never toast text |
| Dialog close animation races the assertion | Assert dialog gone after Cypress network idle, not on animation frame |
| Cookie leakage between tests | Each test registers a fresh user; `cy.clearCookies()` before login steps |

**Done when:** every test case PASS and its Cypress spec green in CI
