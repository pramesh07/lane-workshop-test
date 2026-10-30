---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-30"
approved_sha256: "41ea28effdfd1a09271bf7cfb75a8ae2c8e6f588c942fb5b21243d624a2d2ffd"
---
## Verification — Task T-change-password-k04v87 — 2026-10-30
> The QA report of one case — the task's only stamp.

**Case:** S-0009.03 — TC-03: Double click sends one request
**Storyboard:** `STORYBOARD.md` — Outcome PASS — sha256 aab2a01bf40d60b861b88974a4027c3ca39aa93869529142885b2aec9fddb582 (`sha256sum STORYBOARD.md`, the committed file)
**Test:** `qa-automation/cypress/e2e/spec/change-password/tc03-double-click.cy.ts`

✅ **Conformant:** each step and expected result of the case, and where the test asserts it
- Step 1 (dialog opened and filled with valid values) → `spec line 18`
- Steps 2-3 (double-click; submit disabled while in flight) → `spec lines 40, 44`
- Step 4 (exactly one change request) → `spec line 50`
- Steps 5-6 (one success toast; dialog closes) → `spec lines 47, 48`
- Step 7 / Expected result (user still on the board) → `spec line 49`

⚠️ **Divergent:** the test asserts something other than the case says + severity (shallow/deep)
- The dialog's submit button is located by a loose name pattern (`/change password|save|submit/i`) because the case does not name it. Shallow. The in-flight response is delayed 1500 ms (pass-through, not stubbed) so the disabled state is observable. Shallow.

❌ **Missing:** a step or expected result of the case the test does not assert
- none

**Runs:**
| Run | Command | Result |
|-----|---------|--------|
| this test alone | `BASE_URL=http://localhost:5173 npx cypress run --e2e --browser chrome --spec cypress/e2e/spec/change-password/tc03-double-click.cy.ts` | `1 passed` |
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
