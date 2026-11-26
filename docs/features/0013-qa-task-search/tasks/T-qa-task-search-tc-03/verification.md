---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-11-26"
approved_sha256: "8594a903f49802f0c9aab150ee677d43255e9fbee0346ac3c6184350ef7e75f2"
---
## Verification — Task T-qa-task-search-tc-03 — 2026-11-26
> The QA report of one case — gate 3, the task's only stamp. Copy to `verification.md` BEFORE
> `lane review`. The stamp binds the storyboard through its sha256 below. How to fill and
> resolve it: `.lane/assists/qa-storyboard.md`, "After a PASS".

**Result:** clean — the e2e asserts the case's Expected (input empty, clear control gone, all three tasks shown again) and passes alone and with the whole suite.
**Case:** [S-0013.03 — TC-03: Clear control restores the full board](snapshot-TSD.md)
**Storyboard:** [STORYBOARD.md](STORYBOARD.md) — Outcome PASS — sha256 69475300049af471ab7ee149664918db36d59445d8bcb29f1970d84eb905bf3e
**Test:** `qa-automation/cypress/e2e/spec/task-search/tc-03-clear-restores-board.cy.ts`

🧪 **Test runs** — Cypress's report, pasted as printed, never retyped
```
$ cd qa-automation && BROWSER=electron BASE_URL=http://localhost:5173 ./run.sh cypress/e2e/spec/task-search/tc-03-clear-restores-board.cy.ts
  TC-03 clear control restores the full board
    ✓ empties the search, hides the clear control and shows all three tasks again (3145ms)
  Tests: 1 Passing: 1 Failing: 0

$ cd qa-automation && BROWSER=electron BASE_URL=http://localhost:5173 ./run.sh
  (Run Finished)
       Spec                                              Tests  Passing  Failing  Pending  Skipped
  ┌────────────────────────────────────────────────────────────────────────────────────────────────┐
  │ ✔  smoke.cy.ts                              338ms        1        1        -        -        - │
  ├────────────────────────────────────────────────────────────────────────────────────────────────┤
  │ ✔  spec/change-password/tc01-full-jour      00:03        1        1        -        -        - │
  │    ney.cy.ts                                                                                   │
  ├────────────────────────────────────────────────────────────────────────────────────────────────┤
  │ ✔  spec/change-password/tc02-wrong-cur      00:02        1        1        -        -        - │
  │    rent-password.cy.ts                                                                         │
  ├────────────────────────────────────────────────────────────────────────────────────────────────┤
  │ ✔  spec/change-password/tc03-double-cl      00:03        1        1        -        -        - │
  │    ick.cy.ts                                                                                   │
  ├────────────────────────────────────────────────────────────────────────────────────────────────┤
  │ ✔  spec/task-search/tc-01-search-filte      00:03        1        1        -        -        - │
  │    rs-board.cy.ts                                                                              │
  ├────────────────────────────────────────────────────────────────────────────────────────────────┤
  │ ✔  spec/task-search/tc-02-no-match-mes      00:02        1        1        -        -        - │
  │    sage.cy.ts                                                                                  │
  ├────────────────────────────────────────────────────────────────────────────────────────────────┤
  │ ✔  spec/task-search/tc-03-clear-restor      00:03        1        1        -        -        - │
  │    es-board.cy.ts                                                                              │
  └────────────────────────────────────────────────────────────────────────────────────────────────┘
    ✔  All specs passed!                        00:18        7        7        -        -        -
```

⚠️ **Divergent:** the spec types `beta<random>` where the case types `beta`, and asserts the three task titles instead of a header count of 3 · shallow (the board is one shared workspace; the word is made unique per run)

❌ **Missing:** none

**Reviewer checklist:** (`lane approve` refuses while one is open)
- [x] Storyboard: Outcome PASS; step headings = the case's steps, verbatim, no extra steps; no duplicate steps; each step has a verdict; a screenshot for every step
- [x] Storyboard sha256 above = the committed file; the evidence list = the files in `exploration/`
- [x] Every expected result is asserted, through the UI only (no `cy.request`)
- [x] Asserted values come from the CASE, never from a storyboard "Saw" line
- [x] The test creates its own data
- [x] No product code changed
- [x] No fixed `cy.wait(ms)`; Testing Library selectors (role, label); toasts read by role + `data-type`, never text
- [x] Passes alone AND with the whole Cypress suite

**Removed checks:** none

**Next:** clean → `lane done` · test wrong → fix the test, `lane review` again · case wrong → amend TEST-CASES.md (gate 2 reopens)
