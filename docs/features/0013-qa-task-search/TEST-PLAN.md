---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-11-23"
approved_sha256: "9563519c1713a988e2de5e2454f11d55f2cf3f79fe4e11343072a16812bc22d0"
---
# Test Plan 0013 — Task search board
**Source PRD:** docs/features/0011-master-task-search/PRD.md (sha256 ab7381d4da9a)
**Source TSD:** docs/features/0011-master-task-search/TSD.md (sha256 90817b82e157)

**Is the feature already built?** (tick exactly one)
- [ ] No — the dev team will build it (each QA task waits for the dev tasks to land)
- [x] Yes — it is already on trunk (QA explores now)
**Answer:** Yes — both dev tasks of 0011 have landed

**Plan depth:** full — scoped to the three major behaviours; environment and test data still need an explicit strategy

> Gate 1 of 3. Written from the PRD, never from the code. `minimal` = only the lines above;
> `full` = the sections below too. How to fill it: `.lane/assists/qa-test-plan.md`.

## Summary
Tests the three major behaviours of the board search box through the browser UI: filtering, the no-match message, and the clear control. Everything else is listed under Not tested.

## Coverage
| Story | ACs | What we check |
|-------|-----|---------------|
| S-0011.02 | AC-2, AC-10 | typing a word from a task's title or description shows only matching tasks in all four columns (any letter case); column counts match |
| S-0011.02 | AC-4 | a term with no match shows the "no tasks match" message |
| S-0011.02 | AC-5, AC-10 | the clear control (shown only with text) empties the input and restores the full board |

**Extra cases:** none — only the three major behaviours above.

**Not tested:**
- S-0011.02 AC-1 (labelled, keyboard-reachable input), AC-3 (debounce), AC-6 (filter kept after create / edit / move / delete), AC-8 (accessibility), AC-7 and AC-9 (code structure and build) — outside the three major behaviours
- S-0011.01 (all ACs) — API level, left to backend pytest; its filtering is only seen indirectly through the three cases above

## Environment
| What | Value |
|------|-------|
| App | `BASE_URL` of the already-running frontend (e.g. `http://localhost:5173`, set in the shell or `qa-automation/.env`) · Cypress never boots it |
| Browsers | Chrome (headless) |
| Test data | each test registers its own user with a unique email through the UI, then creates its own tasks with unique words in title / description; no shared account, no seeded database |
| Spec folder | `qa-automation/cypress/e2e/spec/task-search/` |

## Risks
| Risk | Mitigation |
|------|------------|
| debounce timing makes a check read stale results | assert on the filtered result with Cypress retry, never a fixed wait |
| other tasks in a shared database match the term | use a unique random word per test, in tasks the test created itself |

**Done when:** every case PASS in its storyboard and its Cypress spec green with the whole suite.
