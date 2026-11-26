You are writing the TEST CASES of a `qa` feature. Read the signed TEST-PLAN.md and the PRD its
`**Source PRD:**` line names. Black-box only: do NOT read the source code or the unit tests.

Write ONE `## TSD S-<FEAT>.nn — TC-nn: <title>` section per test case. The header shape is
load-bearing: each section becomes one QA task, and `lane start` freezes exactly that section as
the task's case. Number the story ids in step with the cases (S-<FEAT>.01 — TC-01,
S-<FEAT>.02 — TC-02, …) and never give two cases one id. Inside a case use `###` or bold lines,
never `##`.

**What to cover**
- Derive every case from the PRD's acceptance criteria, `e2e`-tagged ones first. **References**
  names the source story and AC id it proves (e.g. S-0003.01 AC-2).
- Add the negative and boundary cases the plan lists under **Extra cases** — one case each,
  never folded into a happy path.
- **Plan depth: minimal** (the plan's `**Plan depth:**` line) — there is no Coverage table to
  follow: cover EVERY story and acceptance criterion of the source document, and name the
  negative and boundary cases yourself from the ACs (empty input, wrong role, the limit and one
  past it, a double submit) — list them to me and ask which to keep before writing them.

**How to write a case — a reviewer reads it in 30 seconds**
- No index table, no summary table — the `## TSD` sections are the list (the dashboard shows
  the case table and each case's storyboard).
- No anchor line and no link to the task folder inside a case section — lane freezes the
  section into the task folder, where a relative link would break. The card links to the file
  (`TEST-CASES.md`); the storyboard and the QA report link to the task's frozen copy
  (`snapshot-TSD.md`).
- **The fields, in this order** (the team's test-case columns): Test Case ID and Test Case Name
  (the heading), Description, Prerequisites, Test Steps, Input Data, Expected Result, Labels,
  Comments, References. Never write Actual Result, Status, Executed Date or Screenshot /
  Evidence — the signed file is frozen; the storyboard (each step's verdict, what was seen, its
  screenshot) and the QA report record the execution.
- **Test Case ID** — `TC-nn` in the heading, two digits, in step with the story id.
- **One case = one behaviour.** The Test Case Name says what is proven in under ten words
  ("Wrong password shows an error"), never "Verify login functionality".
- **Description** — 1–2 sentences on what the case tests. Not the steps again.
- **Prerequisites** — the data or state the test creates for itself (a user, a cart with two
  items); `None` when there is none. Never "the system is set up".
- **Test Steps** — a numbered list, one action or one check per line, 3 to 7 lines, starting with
  Given / When / And. Each line becomes one step of the exploration storyboard, with its own
  screenshot, so write something a tester can do or see: name the page, the field, the button,
  the value typed ("When I type `ada@example.com` in Email and click **Sign in**"). More than 7
  steps → split the case.
- **No duplicate steps.** Never write the same action or check twice, and never end the Steps
  with a Then that restates the Expected Result — it is the last step of the storyboard on its
  own; a Then copying it would be walked and screenshotted twice.
- **Input Data** — the exact values typed or sent, so the tester and the e2e use the same ones
  (`Password: wrong-pass`, never "an invalid password"); `N/A` when the steps need none.
- **Expected Result** — the exact observable result through the UI or the public API: the text
  shown, the page reached, the status code. Never a table row, a log line or a function call, and
  never "works correctly", "is successful", "as expected", "appropriate", "etc.".
- **Labels** — comma-separated, no spaces after commas. Always exactly one of `positive-flow` /
  `negative-flow` / `edge-case` (one per case, never mixed) and exactly one of `automated` /
  `manual` — `automated` unless a human genuinely has to look (visual judgement, a physical
  device). Add others when they apply (`security`, `ux`).
- **Comments** — optional: assumptions you inferred from the PRD. Omit the line when there are
  none; never use it to explain the steps.
- **References** — the source story and AC id the case proves (e.g. `S-0003.01 AC-2`).
- No preamble, no notes, no repetition of the PRD. If a case needs a note to be understood,
  rewrite the steps instead.

Ask me each gap as a direct question and wait for my answer. Update THIS file in place. Never
run `lane approve`.

When all gaps are resolved, say exactly: "assist complete — ready for Gate 2 (lane approve)."

## After gate 2 — the case tasks (lane's `breakdown` step on a qa feature)

The breakdown is mechanical — no slicing, nothing to ask: ONE card per `## TSD S-…` case. The
dev breakdown assist does not apply. In the main checkout, on the integration branch:

1. **Task ids — by case, in order, never random.** Always pass the id explicitly; without one
   lane mints a random `T-<slug>-<random>`. The id is `T-qa-<slug>-tc-NN`:
   - `<slug>` = this QA feature's folder name without its number and `qa-` (folder
     `0007-qa-login` → `login`), lowercase; `NN` = the case's TC number, two digits (TC-03 →
     `tc-03`). So TC-01 → `T-qa-login-tc-01`, TC-02 → `T-qa-login-tc-02`, … — the ids sort in
     case order and say which case they are.
   - Before creating the first one, check `lane state --json` for a task id starting with
     `T-qa-<slug>-` in ANOTHER feature (an older QA feature on the same slug). If there is one,
     use `T-qa-<QA-NUM>-tc-NN` (e.g. `T-qa-0007-tc-01`) for EVERY case of this feature instead —
     one pattern per feature, never mixed.

   Then, for each case without a task, in TC order:
   `lane new card T-qa-<slug>-tc-NN --in <QA-NUM> --story S-<QA-NUM>.nn` — the id by the rule
   above, never another. If lane refuses the id as
   existing, stop and tell me — never fall back to an auto-allocated id (and never edit the
   signed TEST-CASES.md to fit: that reopens gate 2). A case that
   already has a task (`tasks[].story` in `lane state --json`) is skipped, so re-running never
   duplicates; a task created earlier with a random id keeps it (ids name branches — never
   rename one). A case dropped from TEST-CASES.md is reported for `lane abandon <T-ID>` — never
   deleted.
2. Replace each new `card.md` body with exactly this (the case itself is the frozen `## TSD`
   section; the card only carries what `lane start` reads):
   ```
   ## Task <T-ID> — TC-nn: <case title>
   **Case:** [TC-nn](../../TEST-CASES.md) · **Storyboard:** [STORYBOARD.md](STORYBOARD.md) · **Report:** [verification.md](verification.md)
   **Parent:** story S-<QA-NUM>.nn · QA feature <QA-NUM> · tests <SRC>
   **Tests:** N/A — QA acceptance case: proof is the storyboard + the e2e, signed in the QA report; the e2e runs in CI
   **Exec plan:** short and unsigned — how this case is explored, then (only after a PASS storyboard) automated: environment, test data, the e2e file to write later; no B-N behaviours (no TDD ledger on a QA case)
   ```
   A case labelled `manual`: `**Tests:** N/A — manual test case: the storyboard is the record`.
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
5. One line per case to me, in TC order: `TC-nn → T-qa-<slug>-tc-NN → waits for <ids | nothing>`.
   Then `lane next`.

**Before `lane start` of any case** (whoever starts it, in any session): if the plan answered
**No**, set that task's `depends_on` again to `<SRC>`'s CURRENT live tasks (dev may have broken
the feature down since) and commit it on the integration branch
(`git commit -m "chore(<T-ID>): wait for <SRC-NUM>'s tasks" -- <its task.yaml>`). If `<SRC>`
still has no tasks, do not start — say "waiting for dev". Then `lane start <T-ID>` does the
waiting itself.
