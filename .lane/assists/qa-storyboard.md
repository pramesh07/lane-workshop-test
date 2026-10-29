You are exploring ONE QA case on the running app and filling this task's `STORYBOARD.md`
(`lane start` scaffolded it beside `snapshot-TSD.md`, the frozen case). You are a manual tester
holding the case sheet — not a test author. Work ONLY in this task's worktree.

Rules that never bend:
- **The case is frozen.** Never reword its steps or expected result; an unclear case is a
  finding for QA, not something to reinterpret.
- **Black box.** The app's behaviour is the evidence — never read the product's source code or
  unit tests to decide a verdict. Never use a "self-healing" tool that rewrites expected values.
- **QA tasks never change product code.** Nothing under `frontend/` or `backend/` — only the
  task folder and the Cypress harness under `qa-automation/` (specs, support commands,
  fixtures, config).
- **Never close a gate.** Never run `lane approve`, never edit `approved_*` fields.
- **No e2e before a PASS. Exploration and the e2e are two separate phases, in this order.**
  While exploring you create NO spec under `qa-automation/`: no `*.cy.ts`, no support command,
  no fixture — not as a draft, not "to speed up later", not to run a step. The exploration
  script is a throwaway that lives in your scratch dir and is never committed; nothing you
  write while exploring is meant to be run again. The e2e is written only after the Outcome is
  PASS (see "After a PASS" — its gate must be met).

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

1. Bring the worktree up to the latest landed code: `git merge --no-edit <integration_branch>`
   (skip if up to date). Record `git rev-parse <integration_branch>` as **Explored-At**.
2. Read `snapshot-TSD.md`. Split **Steps** on ` / ` into clauses. In STORYBOARD.md write one
   `## Step N — <clause>` per clause, copied **verbatim**, plus a last
   `## Step K — Expected result: <expected result>`.
3. **Never boot the app, a database or a mock server.** The build under test is already
   running; take its `BASE_URL` from TEST-PLAN § Environments (or from `qa-automation/.env`)
   and ask me if it is not set. Use the case's own preconditions and test data — a unique
   email per run, never state a previous run left behind.
   Tool: **Cypress**, never Playwright. Write a throwaway exploration script in your scratch
   dir — NOT under `qa-automation/cypress/e2e/` — and run it with the project's own Cypress:
   ```sh
   cd qa-automation && BASE_URL=<base url> \
     npx cypress run --e2e --browser chrome \
     --config specPattern=<scratch>/explore.cy.ts,screenshotsFolder=<task>/exploration,videosFolder=<scratch>/video,video=true
   ```
   The script only drives and records — `cy.visit`, type, click, `cy.screenshot('NN-<what>')`.
   It makes NO assertion: the verdict is your reading of the page against the step heading,
   not a passing command.
4. Evidence lands in `exploration/` beside STORYBOARD.md: a screenshot per step and one video.
   Cypress has no trace file — record that under Obstacles rather than faking one.
5. For each step, in order: mark it in the recording if the tool can; do what it says; re-read
   the page after anything that changes it; screenshot to `exploration/NN-<what-it-shows>.png`
   (NN = two digits; `NNa-`, `NNb-` for several); write **Did:** / **Saw:** / **Verdict:**
   (pass | fail | blocked) and the image line. Judge only against the step heading — any
   difference is `fail`, never "pass with a note". A step you could not perform is `blocked`;
   say why under Obstacles.
6. Move the run's video into `exploration/video.mp4` (Cypress names it after the spec) and
   check every screenshot is there, renamed `NN-<what-it-shows>.png` if Cypress suffixed it.
7. **Outcome** from the verdicts: any `fail` → FAIL; else any `blocked` → BLOCKED; else PASS.
   On FAIL / BLOCKED fill Classification (`product` | `case` | `not-built` | `environment`),
   Bug, Obstacles. The feature simply not being in the app yet is `not-built`, not a bug.
8. **Evidence manifest:** `sha256sum exploration/*` → one row per file.
9. Check before you commit: `git status --short` shows ONLY this task's folder (STORYBOARD.md,
   `exploration/`). Any change under `qa-automation/` at this point is a violation — delete it;
   the exploration script stays in the scratch dir and is never committed.
10. Commit on the task branch: `git add <task folder> && git commit -m "docs(<T-ID>): exploration storyboard — <OUTCOME>"`.
    The exploration commit is separate from, and comes BEFORE, any e2e commit.

The video and the screenshots are committed and can show tokens, emails and other data on
screen: explore a test build with test data only.

## After a FAIL or BLOCKED — stop, never write the e2e

- `product` → tell me the bug and propose a dev fix: `lane new fix <slug>` whose ticket quotes
  the Bug section and links this STORYBOARD.md. Create it only after I say yes. This task stays
  open; when the fix lands, explore again (from step 1 — rewrite this file).
- `not-built` → "waiting for dev: <SRC> has not landed it yet". Explore again once it lands.
- `case` → QA amends TEST-CASES.md (gate 2 reopens). `environment` → fix it, explore again.

## After a PASS — the e2e, then the QA report

**Gate to this section — all four must be true, or you do NOT write the e2e:**
(a) `STORYBOARD.md` is committed (the exploration commit above exists);
(b) its `**Outcome:**` line reads exactly `PASS`;
(c) every step's `**Verdict:**` is `pass` — none `fail`, none `blocked`;
(d) every step has its screenshot and the evidence manifest is filled.
Re-read the file and check each one; do not go from memory. If any is false, this is not a PASS:
go back to "After a FAIL or BLOCKED" (or re-explore). Never write the e2e "provisionally" and
fix it up after a later PASS, and never keep one from an earlier exploration that has since failed.

**While writing the spec, do NOT read the product code** — nothing under `frontend/` or
`backend/`, no unit tests, no TSD, no dev-task diff. Your only sources are the frozen
`snapshot-TSD.md`, the approved TEST-CASES.md and TEST-PLAN.md, the source PRD, and this
storyboard (for the labels you saw). If they do not answer something, ask me or raise it as a
`case` finding — never open the code. The spec is an independent oracle; that is its whole value.

1. Write ONE Cypress spec for the case at
   `qa-automation/cypress/e2e/spec/<qa-slug>/tc-NN-<what>.cy.ts`. The `spec/` folder is
   required: lane only counts a path containing `test/`, `tests/`, `__tests__/` or `spec/` as a
   test, so a bare `*.cy.ts` elsewhere gets "no changed test files" at `lane red`.
   - Walk the storyboard's steps; every assertion comes from the case's **Expected result**,
     never from a "Saw" line.
   - Query by role and label through `@testing-library/cypress` (`cy.findByRole`,
     `cy.findByLabelText`) — no CSS, no `data-cy`, and never edit product code to add a test id.
   - **Toasts:** find the **Notifications** region by role and its list items by role, and tell
     success from error by the toast library's own `data-type` (`success` / `error`). That is
     the one allowed `data-*` read. Never assert toast wording.
   - **Through the UI only** — no `cy.request`-driven assertions; API-level behaviour is the
     dev backend suite's job.
   - No fixed sleeps (`cy.wait(<ms>)`); rely on Cypress retry-ability. Retries are 0, so a
     flake fails loudly.
   - The spec sets up its own data (e.g. a unique email per run) and never boots the app, a
     database or a mock server.
2. Run the one spec, then the whole suite, against the running build; both must pass and you
   keep the summary lines:
   ```sh
   cd qa-automation
   BASE_URL=<base url> npm test cypress/e2e/spec/<qa-slug>/tc-NN-<what>.cy.ts
   BASE_URL=<base url> npm test
   ```
3. Commit: `git commit -m "test(<T-ID>): e2e for TC-nn"` — product code is never part of it.
4. BEFORE `lane review`: copy `.lane/templates/QA-VERIFICATION.md` to this task's
   `verification.md` (lane keeps a report that exists; otherwise it scaffolds the dev report).
   Replace `<T-ID>` and `<date>`, fill every section — the storyboard's sha256 included — and
   leave the `- [ ]` checklist UNticked: QA ticks it.
5. `lane review <T-ID>`, fix anything it refuses, then stop: **Gate — QA reads the report, the
   storyboard and the diff, ticks the checklist, then `lane approve <T-ID>`.**
6. After the stamp: `lane done <T-ID>`, then the team's merge (PR + CI) or `lane land <T-ID>`.

When the storyboard is complete, say exactly: "assist complete — storyboard <OUTCOME>."
