---
approved_by: ""
approved_at: ""
# planned_behaviors — machine-read count of RED→GREEN cycles (B-N). Leave empty to let
# lane infer from B-N labels below; SET it when an AC becomes a regression guard so
# `lane next` knows the remaining count (frontmatter edits need no re-approval).
planned_behaviors: ""
---
## Exec Plan — Task T-qa-task-search-tc-03
> Authored during planning, before any code. ★GATE where this kind signs the plan — run `lane` and read the step: at `approve-plan` a DEV/SA approves via `lane approve` BEFORE any code (lane writes the stamp). When `lane` says there is no plan gate on this kind, this document is drafted and never signed, and the approved spec is what bounds it. Resolve all ambiguities first either way.

**Will build:** (mapped to each AC)
- QA acceptance case TC-03 (covers S-0011.02 AC-5, AC-10): an exploration STORYBOARD (Cypress-driven, one screenshot per step) and a Cypress spec `qa-automation/cypress/e2e/spec/task-search/tc-03-clear-restores-board.cy.ts`.
**Approach:** high-level only — NOT implementation prescription
**Boundaries & mocks:** nothing faked; the spec runs UI-only against the provided BASE_URL. Success/error state via the case's own UI assertions (no cy.request API cases).
-
**Behaviors (TDD order):** tests_mode: na — no RED/GREEN. Order: explore storyboard, then spec mirroring the frozen case, then QA report.
- B-1 (e2e): register a fresh user, sign in, create 3 tasks (one with unique word `beta`); type `beta` → one task shown, clear control visible; click clear → input empty, clear control gone, 3 tasks shown.
**PR will contain:**
- STORYBOARD.md + exploration evidence, tc-03 Cypress spec, verification.md (QA report).
**Open questions / ambiguities:** none.
**Path:** L (lean, default)
**Escalation signals hit (≥2 → R):** ambiguities≥3 · blast-radius≥3 · security · amendments≥2 · prior-fail · self-flag
**If overriding R→L:** risk acknowledged here + SA co-signs Verification.
- [ ] Refactor pass done (on green; tests unchanged) — before PR
