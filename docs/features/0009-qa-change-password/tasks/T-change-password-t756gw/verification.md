---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-30"
approved_sha256: "68be2a9550401faf9a0ceb0b206458e6ea2d4a1887582cd965e2ff75f330d786"
---
## Verification — Task T-change-password-t756gw — 2026-10-30
> The QA report of one case — the task's only stamp.

**Case:** S-0009.02 — TC-02: Wrong current password shows an error and keeps the user signed in
**Storyboard:** `STORYBOARD.md` — Outcome PASS — sha256 72705d001ca956f3e3a608d9e90e0e5dd2ad6b684eef160a008912e38c765252 (`sha256sum STORYBOARD.md`, the committed file)
**Test:** `qa-automation/cypress/e2e/spec/change-password/tc02-wrong-current-password.cy.ts`

✅ **Conformant:** each step and expected result of the case, and where the test asserts it
- Steps 1-3 (dialog opened, WRONG / NEW / NEW entered and submitted) → `spec line 35`
- Step 4 (error toast, by data-type) → `spec line 38`
- Step 5 (dialog open, values kept) → `spec lines 40-42`
- Step 6 (still on the board, not signed out) → `spec lines 44-45`
- Step 7 / Expected result (OLD still signs in) → `spec line 54`

⚠️ **Divergent:** the test asserts something other than the case says + severity (shallow/deep)
- The dialog's submit button is located by a loose name pattern (`/change password|save|submit/i`) because the case does not name it. Shallow.

❌ **Missing:** a step or expected result of the case the test does not assert
- none

**Runs:**
| Run | Command | Result |
|-----|---------|--------|
| this test alone | `BASE_URL=http://localhost:5173 npx cypress run --e2e --browser chrome --spec cypress/e2e/spec/change-password/tc02-wrong-current-password.cy.ts` | `1 passed` |
| whole e2e suite | `BASE_URL=http://localhost:5173 npm test` | `2 passed` |

**Reviewer checklist:** (QA ticks each — `lane approve` refuses while one is open)
- [x] The storyboard reads Outcome PASS, every step heading is the case's clause verbatim, every step has a verdict and a screenshot
- [x] The storyboard sha256 above matches the committed `STORYBOARD.md`, and its evidence manifest matches the files in `exploration/`
- [x] Every expected result of the case is asserted — through the UI only; toasts by `data-type`, never text
- [x] The test walks the storyboard's steps, and every asserted value comes from the CASE — never from a storyboard "Saw" line
- [x] The test sets up its own data (no hand-made state, no other test's leftovers)
- [x] No product code changed — test files, page objects, fixtures, harness config only
- [x] No fixed sleeps (`cy.wait(ms)`); selectors are user-facing (`findByRole`, `findByLabelText`), never CSS
- [x] The test passes alone AND with the whole e2e suite

**Human verdict:** the lane approve stamp records who signed
**Outcome:** clean → `lane done`, CI, land | divergence → fix the test, re-run `lane review` | the case is wrong → amend TEST-CASES.md (gate 2 reopens)
