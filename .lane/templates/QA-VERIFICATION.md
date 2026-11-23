## Verification — Task <T-ID> — <date>
> The QA report of one case — gate 3, the task's only stamp. Copy to `verification.md` BEFORE
> `lane review`. The stamp binds the storyboard through its sha256 below. How to fill and
> resolve it: `.lane/assists/qa-storyboard.md`, "After a PASS".

**Result:** clean | divergent | missing — one sentence a reviewer can act on
**Case:** [S-NNNN.nn — TC-nn: case title](../../TEST-CASES.md#tc-nn)
**Storyboard:** [STORYBOARD.md](STORYBOARD.md) — Outcome PASS — sha256 64-hex
**Test:** `qa-automation/cypress/e2e/spec/…/tc-nn-….cy.ts`

🧪 **Test runs** — the runner's report, pasted as printed (Cypress run summary), never retyped
```
$ <command: this test alone>
  ✓ <one line per test, as the runner printed it>
  N passed (Ns)

$ cd qa-automation && BASE_URL=… npm test
  N passed (Ns)
```

⚠️ **Divergent:** none (else: what differs · shallow/deep)

❌ **Missing:** none (else: the step or expected result not asserted)

**Reviewer checklist:** (`lane approve` refuses while one is open)
- [ ] Storyboard: Outcome PASS; step headings = the case's steps, verbatim, no extra steps; no duplicate steps; each step has a verdict; a screenshot for every step
- [ ] Storyboard sha256 above = the committed file; the evidence list = the files in `exploration/`
- [ ] Every expected result is asserted, through the UI only (no `cy.request`)
- [ ] Asserted values come from the CASE, never from a storyboard "Saw" line
- [ ] The test creates its own data
- [ ] No product code changed
- [ ] No fixed waits; user-facing selectors (role, label); toasts via `data-type`, never text
- [ ] Passes alone AND with the whole Cypress suite

**Removed checks:** none (else: the line — why it does not apply)

**Next:** clean → `lane done` · test wrong → fix the test, `lane review` again · case wrong → amend TEST-CASES.md (gate 2 reopens)
