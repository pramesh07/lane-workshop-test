You are writing the TEST CASES of a `qa` feature. Read the signed TEST-PLAN.md and the PRD its
`**Source PRD:**` line names. Black-box only: do NOT read the source code or the unit tests.

Write ONE `## TSD S-<FEAT>.nn — TC-nn: <title>` section per test case. The header shape is
load-bearing: each section becomes one QA task, and `lane start` freezes exactly that section as
the task's case. Number the story ids in step with the cases (S-<FEAT>.01 — TC-01,
S-<FEAT>.02 — TC-02, …) and never give two cases one id. Inside a case use `###`, never `##`.

- Derive every case from the PRD's acceptance criteria, `e2e`-tagged ones first. Fill
  **Covers** with the source story and AC id it proves (e.g. S-0003.01 AC-2).
- Add the negative and boundary cases the plan names — one case each, never folded into a
  happy path.
- **Steps** are Given / When / Then clauses separated by ` / ` — each clause becomes one step
  of the exploration storyboard, so write each as something a tester can do or see.
- **Expected result** is observable **in the browser UI** — never a table row, a log line, a
  function call, or an HTTP response read directly. This track tests through the UI only: an
  API-only story goes under **Out** in the plan and gets no case here, because the dev backend
  pytest suite already covers it. Never write a `cy.request`-shaped case.
- Where a toast is the evidence, say *a success toast* / *an error toast* — never its wording.
  The PRD fixes no toast text, and the spec reads the type, not the words.
- **Automation:** `automated` unless a human genuinely has to look (visual judgement, a
  physical device). An `automated` case becomes one Cypress spec at
  `qa-automation/cypress/e2e/spec/<qa-slug>/tc-NN-<what>.cy.ts`, run against an already-running
  build via `BASE_URL` — so every case must be reachable with role/label queries and must set
  up its own data.

Ask me each gap as a direct question and wait for my answer. Update THIS file in place. Never
run `lane approve`.

When all gaps are resolved, say exactly: "assist complete — ready for Gate 2 (lane approve)."

## After gate 2 — the case tasks (lane's `breakdown` step on a qa feature)

The breakdown is mechanical — no slicing, nothing to ask: ONE card per `## TSD S-…` case. The
dev breakdown assist does not apply. In the main checkout, on the integration branch:

1. For each case without a task, in order: `lane new card --in <QA-NUM> --story S-<QA-NUM>.nn`,
   and note the T-ID it prints. A case that already has a task (`tasks[].story` in
   `lane state --json`) is skipped, so re-running never duplicates. A case dropped from
   TEST-CASES.md is reported for `lane abandon <T-ID>` — never deleted.
2. Replace each new `card.md` body with exactly this (the case itself is the frozen `## TSD`
   section; the card only carries what `lane start` reads):
   ```
   ## Task <T-ID> — TC-nn: <case title>
   **Parent:** story S-<QA-NUM>.nn · QA feature <QA-NUM> · tests <SRC>
   **Tests:** N/A — QA acceptance case: proof is the storyboard + the e2e, signed in the QA report; the e2e runs in CI
   **Exec plan:** short and unsigned — how this case is explored with Cypress against BASE_URL, then (only after a PASS storyboard) automated: test data the run makes for itself, and the spec to write later at `qa-automation/cypress/e2e/spec/<qa-slug>/tc-NN-<what>.cy.ts`; no B-N behaviours (no TDD ledger on a QA case)
   ```
   A `manual` case: `**Tests:** N/A — manual test case: the storyboard is the record`.
3. Each new `task.yaml` — read the signed plan's answer (its `**Answer:**` line):
   - **Yes — already built**: `depends_on: []` — the case starts now, no waiting.
   - **No — dev builds it**: `depends_on:` every live task id of `<SRC>` (from `lane state --json`,
     skipping `abandoned`). Lane refuses `lane start` until every one is done — that is the wait
     for dev. **Never leave `depends_on` empty on a "No" plan while `<SRC>` has a task** — an
     empty list makes lane start the case at once, before dev has built anything. Check the file
     after writing it: it must name every one of those ids. If `<SRC>` has **no tasks yet**,
     still create the cards (with `depends_on: []`), but tell me "waiting for dev: <SRC> has no
     tasks yet" and do not start any case.
4. One commit: `git add docs/features/<QA>/tasks && git commit -m "chore(<QA-NUM>): case tasks from the approved test cases"`.
5. One line per case to me: `TC-nn → T-ID → waits for <ids | nothing>`. Then `lane next`.

**Before `lane start` of any case** (whoever starts it, in any session): if the plan answered
**No**, set that task's `depends_on` again to `<SRC>`'s CURRENT live tasks (dev may have broken
the feature down since) and commit it on the integration branch
(`git commit -m "chore(<T-ID>): wait for <SRC-NUM>'s tasks" -- <its task.yaml>`). If `<SRC>`
still has no tasks, do not start — say "waiting for dev". Then `lane start <T-ID>` does the
waiting itself.
