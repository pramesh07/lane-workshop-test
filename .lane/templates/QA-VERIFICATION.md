## Verification — Task <T-ID> — <date>
> The QA report of one case — the task's only stamp. Copy this file to the task's
> `verification.md` BEFORE `lane review` (lane keeps a report that already exists, and would
> otherwise scaffold the dev report; `lane review` fills the `<T-ID>`/`<date>` above for you —
> every other token here is yours). The reviewer reads the e2e TEST and the storyboard against
> the frozen case (`snapshot-TSD.md`) — not against the product code. ★GATE: QA ticks every
> checklist line, then `lane approve <T-ID>`. The stamp hashes this report, and this report names
> the storyboard's sha256, so the stamp binds the storyboard and its evidence too.

**Case:** S-NNNN.nn — TC-nn: case title
**Storyboard:** `STORYBOARD.md` — Outcome PASS — sha256 64-hex (`sha256sum STORYBOARD.md`, the committed file)
**Test:** `qa-automation/cypress/e2e/spec/<qa-slug>/tc-nn-….cy.ts`

✅ **Conformant:** each step and expected result of the case, and where the test asserts it
- Step 1 — … → `spec line N`

⚠️ **Divergent:** the test asserts something other than the case says + severity (shallow/deep)
- none

❌ **Missing:** a step or expected result of the case the test does not assert
- none

**Runs:**
| Run | Command | Result |
|-----|---------|--------|
| this test alone | `…` | `N passed` |
| whole e2e suite | `…` | `N passed` |

**Reviewer checklist:** (QA ticks each — `lane approve` refuses while one is open)
- [ ] The storyboard reads Outcome PASS, every step heading is the case's clause verbatim, every step has a verdict and a screenshot
- [ ] The storyboard sha256 above matches the committed `STORYBOARD.md`, and its evidence manifest matches the files in `exploration/`
- [ ] Every expected result of the case is asserted through the browser UI — no `cy.request`-level assertion
- [ ] The test walks the storyboard's steps, and every asserted value comes from the CASE — never from a storyboard "Saw" line
- [ ] The test sets up its own data (a unique value per run; no hand-made state, no other test's leftovers) and boots no app, database or mock
- [ ] No product code changed — only `qa-automation/` (spec, support commands, fixtures, config) and the task folder
- [ ] No fixed sleeps; selectors are role/label via `@testing-library/cypress` — no CSS, no `data-cy`; the only `data-*` read is the toast `data-type`, and no toast wording is asserted
- [ ] The spec lives under `qa-automation/cypress/e2e/spec/` and passes alone AND with the whole suite

**Human verdict:** the lane approve stamp records who signed
**Outcome:** clean → `lane done`, CI, land | divergence → fix the test, re-run `lane review` | the case is wrong → amend TEST-CASES.md (gate 2 reopens)
