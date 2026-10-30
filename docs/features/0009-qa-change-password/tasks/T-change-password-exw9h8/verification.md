---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-30"
approved_sha256: "541060149ce9aff1bd591e3a97b8ea0239f7dae0a36bd974b9903cebbf9fff2a"
---
## Verification — Task T-change-password-exw9h8 — 2026-10-30
> The QA report of one case — the task's only stamp.

**Case:** S-0009.01 — TC-01: Full journey — change, log out, old rejected, new accepted
**Storyboard:** `STORYBOARD.md` — Outcome PASS — sha256 838c049c8a4b8831ceff4611b548518ee6bcf4ad2ce55ed947469056c1d595d2 (`sha256sum STORYBOARD.md`, the committed file)
**Test:** `qa-automation/cypress/e2e/spec/change-password/tc01-full-journey.cy.ts`

✅ **Conformant:** each step and expected result of the case, and where the test asserts it
- Steps 1, 7-8 (sign in with OLD, then NEW; board shown) → `spec lines 39, 60`
- Steps 2-3 (change OLD to NEW, success toast, dialog closes, stays on board) → `spec lines 44-46`
- Steps 4-6 (log out, OLD refused with an error toast, login form still shown) → `spec lines 53-54`
- Step 9 / Expected result (stays signed in after the change, OLD refused, NEW accepted) → the lines above

⚠️ **Divergent:** the test asserts something other than the case says + severity (shallow/deep)
- The dialog's submit button is located by a loose name pattern (`/change password|save|submit/i`) because the case does not name it. Shallow.

❌ **Missing:** a step or expected result of the case the test does not assert
- none

**Runs:**
| Run | Command | Result |
|-----|---------|--------|
| this test alone | `BASE_URL=http://localhost:5173 npx cypress run --e2e --browser chrome --spec cypress/e2e/spec/change-password/tc01-full-journey.cy.ts` | `1 passed` |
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
