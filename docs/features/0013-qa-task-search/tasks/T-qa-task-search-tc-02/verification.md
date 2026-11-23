---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-11-23"
approved_sha256: "db25615eed62b501fdae45982f95e86ec7f679a940dbe8b7ab1aea3741045f24"
---
## Verification — Task T-qa-task-search-tc-02 — 2026-11-23
> The QA report of one case — gate 3, the task's only stamp. Copy to `verification.md` BEFORE
> `lane review`. The stamp binds the storyboard through its sha256 below. How to fill and
> resolve it: `.lane/assists/qa-storyboard.md`, "After a PASS".

**Result:** clean — the spec asserts the no-match message and zero cards in all four columns, and passes alone and with the suite
**Case:** [S-0013.02 — TC-02: No match shows the no-results message](snapshot-TSD.md)
**Storyboard:** [STORYBOARD.md](STORYBOARD.md) — Outcome PASS — sha256 7c1c69c2b449cee9ecb3cd0f431cbf6790bd40cf8125f09f9ed3b743e43f9869
**Test:** `qa-automation/cypress/e2e/spec/task-search/tc-02-no-match-message.cy.ts`

🧪 **Test runs** — Cypress's report, pasted as printed, never retyped
```
$ cd qa-automation && ./run.sh cypress/e2e/spec/task-search/tc-02-no-match-message.cy.ts
  TC-02 no match shows the no-results message
    ✓ shows no task cards and the "no tasks match" message for a term in no task (2450ms)
  1 passing (2s)

$ cd qa-automation && ./run.sh
    ✔  All specs passed!                        00:15        6        6        -        -        -
```

⚠️ **Divergent:** (shallow) storyboard Step 3 (the Expected) is screenshotted from the same screen as Step 2, so `03-…png` is byte-identical to `02-…png`; (shallow) Step 1's screenshot is scrolled to this run's two tasks on a shared board holding earlier runs' tasks. Deep: none.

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
