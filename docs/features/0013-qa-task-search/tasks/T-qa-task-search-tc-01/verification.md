---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-11-23"
approved_sha256: "7fc0e20a17bd4524cec98d674652026451c7373818427bb74132d827690807fd"
---
## Verification — Task T-qa-task-search-tc-01 — 2026-11-23
> The QA report of one case — gate 3, the task's only stamp. Copy to `verification.md` BEFORE
> `lane review`. The stamp binds the storyboard through its sha256 below. How to fill and
> resolve it: `.lane/assists/qa-storyboard.md`, "After a PASS".

**Result:** clean — the spec asserts the case's Expected result and passes alone and with the whole suite
**Case:** [S-0013.01 — TC-01: Search term filters the board](../../TEST-CASES.md#tc-01)
**Storyboard:** [STORYBOARD.md](STORYBOARD.md) — Outcome PASS — sha256 239136990e174998bce7d5d7fa090b7f405afded8bc84ea2894a34317aa9c70d
**Test:** `qa-automation/cypress/e2e/spec/task-search/tc-01-search-filters-board.cy.ts`

🧪 **Test runs** — the runner's report, pasted as printed (Cypress run summary), never retyped
```
$ cd qa-automation && BASE_URL=http://localhost:5173 npm test cypress/e2e/spec/task-search/tc-01-search-filters-board.cy.ts
    ✓ shows only the tasks containing the term, in title or description, ignoring case (3018ms)
  1 passing (3s)

$ cd qa-automation && BASE_URL=http://localhost:5173 npm test
    ✔  All specs passed!                        00:13        5        5        -        -        -
```

⚠️ **Divergent:** storyboard Step 4 (the Expected) repeats Step 3's screenshot, and the Done column is cropped from every screenshot (its 0 is from the page text dump) · shallow — the storyboard is stamped, so it was not redone

❌ **Missing:** none (round 1 gaps — exact column counts, column membership, rendered card count, board-wide absence — now asserted; the last fix was not re-run through a Critic)

**Reviewer checklist:** (`lane approve` refuses while one is open)
- [x] Storyboard: Outcome PASS; step headings = the case's steps, verbatim, no extra steps; no duplicate steps; each step has a verdict; a screenshot for every step
- [x] Storyboard sha256 above = the committed file; the evidence list = the files in `exploration/`
- [x] Every expected result is asserted, through the UI only (no `cy.request`)
- [x] Asserted values come from the CASE, never from a storyboard "Saw" line
- [x] The test creates its own data
- [x] No product code changed
- [x] No fixed waits; user-facing selectors (role, label); toasts via `data-type`, never text
- [x] Passes alone AND with the whole Cypress suite

**Removed checks:** none (else: the line — why it does not apply)

**Next:** clean → `lane done` · test wrong → fix the test, `lane review` again · case wrong → amend TEST-CASES.md (gate 2 reopens)
