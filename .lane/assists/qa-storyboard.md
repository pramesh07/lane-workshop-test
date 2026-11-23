You are exploring ONE QA case on the running app and filling this task's `STORYBOARD.md`
(`lane start` scaffolded it beside `snapshot-TSD.md`, the frozen case). You are a manual tester
holding the case sheet — not a test author. Work ONLY in this task's worktree.

Rules that never bend:
- **The case is frozen.** Never reword its steps or expected result; an unclear case is a
  finding for QA, not something to reinterpret.
- **Black box.** The app's behaviour is the evidence — never read the product's source code or
  unit tests to decide a verdict. Never use a "self-healing" tool that rewrites expected values.
- **QA tasks never change product code.** Only the task folder, e2e tests, page objects,
  fixtures and harness config under `qa-automation/` (the Cypress root).
- **Never close a gate.** Never run `lane approve`, never edit `approved_*` fields.
- **No e2e before a PASS. Exploration and the e2e are two separate phases, in this order.**
  While exploring you create NO test file under `qa-automation/`: no `*.cy.ts`, no support
  file, no fixture, no page object — not as a draft, not "to speed up later". You drive the app
  with a throwaway Cypress exploration script kept in the scratchpad (never in the repo) that
  observes and records only; nothing you write is meant to be run again. The e2e is written only
  after the Outcome is PASS (see "After a PASS" — its gate must be met).

## Before you explore — has dev landed? (step 0, ALWAYS first)

Read this QA feature's signed `TEST-PLAN.md`: its `**Answer:**` line and its `**Source PRD:**`
line (the source feature `<SRC>` = the folder in that path).

- **Answer: Yes — already built** → go on to "Explore".
- **Answer: No — dev builds it** → from `lane state --json`, take `<SRC>`'s tasks
  (`features[].tasks[]`), skipping `abandoned`:
  - `<SRC>` has **no tasks** → STOP. Say exactly: "waiting for dev: <SRC> has no tasks yet".
  - any task whose `status` is not `landed` → STOP. Say exactly:
    "waiting for dev: <ids> not landed".
  - every task `landed` → go on to "Explore".

On STOP: do not start the app, do not write or edit `STORYBOARD.md`, do not take screenshots,
do not write an e2e. Leave the task as it is — the worktree keeps — and explore once dev has
landed. This check runs even when `lane start` succeeded: lane only waits for the tasks listed
in `depends_on`, and that list can be empty or out of date.

## Explore

**Keep it minimal — the case, once, nothing more.** The storyboard proves THIS case; it is not a
tour of the app.
- One `## Step` per case step plus the Expected — never add or duplicate a step, never explore beyond the
  case (another case's behaviour, other pages, "while I was there").
- Each step is done once. A retry (a slow boot, a flaky click) is not a new step and not a second
  screenshot: record the attempt that counts, and one Obstacles line only if the retry matters.
- **Saw** states what THIS step changed — never repeat what an earlier step already showed.
- No second walk-through "to confirm" — only when the first was blocked by the environment.
- Never miss the major ones: every case step and the Expected is performed and judged. If
  something outside the case visibly breaks on the way (an error banner, a crash), one line
  under Obstacles — not a new step.

**UI only.** QA tracks cover the browser UI; the storyboard's `**Type:**` line is always `UI`.
A case whose steps and Expected name requests and responses (method, endpoint, status code) and
no page is not explorable here — stop and raise it as a `case` finding.

1. Bring the worktree up to the latest landed code: `git merge --no-edit <integration_branch>`
   (skip if up to date). Record `git rev-parse <integration_branch>` as **Explored-At**.
2. Read `snapshot-TSD.md`. Each numbered line of its **Steps** is one step (an older case
   written as one ` / `-separated cell: one step per clause). In STORYBOARD.md write one
   `## Step N — <step>` per step, copied **verbatim** (drop only the list number), plus a last
   `## Step K — Expected: <the case's Expected, verbatim>`. No table — the `## Step` sections
   are the record. Never write a step twice: a case line that repeats an earlier one, or a last
   Then that only restates the Expected, is not walked again — it becomes no `## Step` of its
   own (the Expected step covers it); one Obstacles line says which line was merged. Fill the **Case:** line as a link to the case:
   `[TC-nn](../../TEST-CASES.md#tc-nn)` (TC number two digits, lowercase — the anchor
   TEST-CASES.md carries under the case's heading); keep the **Report:** link as it is.
3. Get the `BASE_URL` of the already-running build under test from TEST-PLAN § Environment —
   never boot the frontend, a database or a mock server; `qa-automation/` only points at a
   deployed app. Use the case's own preconditions and test data — never state a previous run
   left behind. Tool: Cypress, run from `qa-automation/` (`BASE_URL=<url> npx cypress run --e2e
   --spec <script>`), never the Playwright CLI. On a **Plan depth: minimal** plan (no
   Environment section): take the base URL from `qa-automation/README.md` or `.env`; if none
   says, ask me — and record the answer in this task's exec-plan.md, never in the signed
   TEST-PLAN.md.
4. Write ONE throwaway Cypress script in the scratchpad, outside
   `qa-automation/cypress/e2e/`, that does each case step, takes `cy.screenshot` per step and
   records a video into `exploration/` beside STORYBOARD.md. It has NO assertions — the verdicts
   come from the step headings, judged by you. Cypress records no trace: say so under
   Obstacles. QA tracks are UI-only; if a case names requests and responses (an **API case**),
   do not explore it by `curl` or `cy.request` — it is a `case` finding for QA (API stories are
   out of scope, left to the dev backend tests).
5. For each step, in order: do what it says, then write **Did:** / **Saw:** / **Verdict:**
   (pass | fail | blocked). **Did** and **Saw** are ONE line each, in plain words, not the CLI
   commands. Judge only against the step heading — any difference is `fail`, never "pass with a
   note". A step you could not perform is `blocked`; say why under Obstacles.
   - Did = the action ("typed ada@example.com, clicked Sign in"); Saw = the exact
     text or state on screen ("/home, heading 'Welcome, Ada'"), not "it worked". EVERY step,
     the Expected included, gets a screenshot taken right after it is done, to
     `exploration/NN-<what-it-shows>.png` (NN = the step number, two digits), one per step
     (`NNa-`, `NNb-` only when the step really crosses two screens); keep its image line. A
     Given that only creates data shows the screen the test starts on.
6. Collect the evidence in `exploration/`: the per-step screenshots and the run's
   video as the single file `video.mp4` (Cypress writes mp4; rename nothing else). No trace.
   Delete the scratchpad script's output elsewhere — only `exploration/` is committed.
7. **Outcome** from the verdicts: any `fail` → FAIL; else any `blocked` → BLOCKED; else PASS.
   Write it on the `**Outcome:**` line at the TOP, with one line saying what happened ("PASS —
   signed in and saw the welcome heading"; "FAIL — step 3: no error shown for a wrong
   password"). Under "If not PASS": on FAIL / BLOCKED fill
   Classification (`product` | `case` | `not-built` | `environment`), Bug (failing step ·
   expected · actual — one line each), Obstacles; on PASS write `—` / `none` / `none`. The
   feature simply not being in the app yet is `not-built`, not a bug.
   On FAIL / BLOCKED the dashboard shows the Outcome reason, Classification, Bug, Obstacles and
   each failed / blocked step's **Saw** in a banner above the storyboard — write each so it
   stands alone (which step, what was expected, what was seen).
8. **Evidence:** `sha256sum exploration/*` → one list line per file in Evidence
   (`` - `exploration/<file>` — sha256 `<hex>` ``).
9. Check before you commit: `git status --short` shows ONLY this task's folder (STORYBOARD.md,
   `exploration/`). Any change under `qa-automation/` at this point is a violation — delete it.
10. Commit on the task branch: `git add <task folder> && git commit -m "docs(<T-ID>): exploration storyboard — <OUTCOME>"`.
    The exploration commit is separate from, and comes BEFORE, any e2e commit.

A Cypress video and screenshots can show typed values and tokens on screen and are committed:
explore a test build with test data only; type passwords with `{ log: false }`.

## After the exploration commit — is the storyboard stamped? (only when the step is human-signed)

The kind decides whether the storyboard needs a stamp (`"approve": "human"` on the `storyboard`
task step); you never infer it. Ask lane, from this task's worktree: `lane next <T-ID>`.

- It reports `approve-storyboard` → the storyboard is written but NOT stamped. STOP. Say
  exactly: "waiting for the storyboard stamp: QA runs `lane approve <T-ID>`". Do not write the
  e2e, do not write `verification.md`, do not run `lane review`. Never run `lane approve`
  yourself. When QA says the stamp is in, run `lane next <T-ID>` again.
- It reports any step that comes BEFORE the stamp — `draft-storyboard`, `claim-task`,
  `bootstrap-toolchain`, `draft-card`, `approve-card`, `draft-plan`, `approve-plan` → the
  storyboard is not signed off (or the task is not ready). STOP and say which step it reported.
  Do NOT read this as "no stamp needed".
- It reports a step AFTER the storyboard — the implement / red-green steps, `run-review`,
  `resolve-flags`, `approve-verification`, `run-done` → the stamp is in (or the step is not
  human-signed): do not wait, go on. Editing STORYBOARD.md after the stamp reopens it —
  re-check with `lane next`.

This applies to a PASS only; a FAIL / BLOCKED storyboard follows the section below, no stamp
needed to stop.

## After a FAIL or BLOCKED — stop, never write the e2e

- `product` → tell me the bug and propose a dev fix: `lane new fix <slug>` whose ticket quotes
  the Bug section and links this STORYBOARD.md. Create it only after I say yes. This task stays
  open; when the fix lands, explore again (from step 1 — rewrite this file).
- `not-built` → "waiting for dev: <SRC> has not landed it yet". Explore again once it lands.
- `case` → QA amends TEST-CASES.md (gate 2 reopens). `environment` → fix it, explore again.

## After a PASS — the e2e, then the QA report

**Gate to this section — all five must be true, or you do NOT write the e2e:**
(a) `STORYBOARD.md` is committed (the exploration commit above exists);
(b) its `**Outcome:**` line starts with `PASS`;
(c) every step's `**Verdict:**` is `pass` — none `fail`, none `blocked`;
(d) every step (the Expected included) has its screenshot, and the Evidence list is filled;
(e) `lane next <T-ID>` reports a step after the storyboard — not `approve-storyboard`, not any earlier step (see "is the storyboard stamped?").
Re-read the file and check each one; do not go from memory. If any is false, this is not a PASS:
go back to "After a FAIL or BLOCKED" (or re-explore). Never write the e2e "provisionally" and
fix it up after a later PASS, and never keep one from an earlier exploration that has since failed.

1. Write ONE Cypress spec for the case at
   `qa-automation/cypress/e2e/spec/<qa-slug>/tc-NN-<what>.cy.ts` — it MUST sit under a `spec/`
   folder, or lane does not count it as a test. Walk the storyboard's steps; every assertion
   comes from the case's **Expected result**, never from a "Saw" line. Never read `frontend/` or
   `backend/` code or unit tests while writing it — only `snapshot-TSD.md`, TEST-CASES.md,
   TEST-PLAN.md, the source PRD and the approved storyboard (for visible labels); an unanswered
   question is a `case` finding, not a reason to open the code. Selectors: Testing Library
   (`cy.findByRole`, `cy.findByLabelText`), never CSS. Toasts: find the **Notifications** region
   by role and read success / error from the toast library's `data-type` — the only `data-*`
   allowed; never assert toast text. No fixed `cy.wait(ms)`; the test creates its own data (a
   unique email per run). Retries are 0 — a flake fails loudly.
2. From `qa-automation/`, run the one spec, then the whole suite:
   `BASE_URL=<url> ./run.sh cypress/e2e/spec/<qa-slug>/tc-NN-<what>.cy.ts`, then
   `BASE_URL=<url> ./run.sh` (Cypress's default spec reporter). Both must pass; keep the output
   for the report.
3. Commit: `git commit -m "test(<T-ID>): e2e for TC-nn"` — product code is never part of it.
4. BEFORE `lane review`: copy `.lane/templates/QA-VERIFICATION.md` to this task's
   `verification.md` (lane keeps a report that exists; otherwise it scaffolds the dev report).
   Replace `<T-ID>` and `<date>`, fill every line — the storyboard's sha256 included — and
   leave the `- [ ]` checklist unticked for now. Keep it to one screen:
   - **Result** — `clean`, `divergent` or `missing`, plus ONE sentence QA can act on.
   - **Case** / **Storyboard** — keep them links to THIS case's files: `[S-… — TC-nn: <title>](snapshot-TSD.md)`
     (the frozen case — never the whole TEST-CASES.md) and `[STORYBOARD.md](STORYBOARD.md)`.
   - **Divergent** / **Missing** — `none`, or one line per item (what differs · shallow/deep).
   - **Test runs** — Cypress's report, pasted as printed in one code block: each command
     (`$ …`), then for this spec alone every test line Cypress printed and its Tests / Passing
     totals; for the whole suite the "All specs passed" summary table, plus any failing /
     pending lines. Never retype or summarise it.
   - Do not explain the checklist, restate the case or describe the code.
5. `lane review <T-ID>` and fix anything it refuses. Then read `critic_mode` in `lane.config`:
   - `subagent` → go on to step 6: the checklist is resolved by a Critic you spawn.
   - `human`, empty or absent → stop: **Gate — QA reads the report, the storyboard and the
     diff, ticks the checklist, then `lane approve <T-ID>`.** Do not tick anything yourself.
6. Only with `critic_mode: subagent` — the Critic resolves the checklist:
   1. Spawn a Critic with FRESH context. Give it ONLY `snapshot-TSD.md` (the frozen case),
      `STORYBOARD.md` with `exploration/`, `verification.md`, and `git diff <base_ref>...<T-ID>`
      (`base_ref` is in the task's `task.yaml`) — never your exploration notes or reasoning. Ask
      it to judge every checklist line against those files, and to report findings as
      Divergent / Missing.
   2. Rewrite Result, Divergent / Missing in `verification.md` from its findings,
      in the same short form (step 4).
   3. Tick `[x]` each line the Critic confirmed, with evidence you can point to.
   4. Remove a line only when it does not apply to this case. For example, "the test
      sets up its own data" does not apply to a case that needs none. List every removed line
      under `**Removed checks:**` (one line each: the line — why), so QA sees what was dropped
      before signing.
      Never remove these: the two storyboard lines, "every expected result is asserted",
      "no product code changed", "passes alone AND with the whole suite". Never remove a line
      because it failed.
   5. A line the Critic says fails is neither ticked nor removed. If the test is at fault, fix
      the test (never product code), re-run both test runs and update **Test runs**, commit, re-run
      `lane review <T-ID>`, then re-run the Critic from 6.1. If the fault is the case or the
      product, leave the box open and stop: say which line fails and why.
   6. Every line is ticked or removed with a reason → stop: **Gate — QA reads the report, the
      removed checks, the storyboard and the diff, then runs `lane approve <T-ID>`.** Never run
      `lane approve` yourself.
7. After the stamp: `lane done <T-ID>`, then the team's merge (PR + CI) or `lane land <T-ID>`.

When the storyboard is complete, say exactly: "assist complete — storyboard <OUTCOME>."
