# Exploration storyboard — Task T-qa-task-search-tc-03 — TC-03: Clear control restores the full board
> The frozen case (`snapshot-TSD.md`) walked once, step by step — a screenshot for every step
> (UI). Signed
> at the report gate through its sha256. How to explore: `.lane/assists/qa-storyboard.md`.

**Outcome:** FAIL — step 2: typing `beta` showed 6 tasks, not the one matching task; the board holds 52 tasks from earlier runs and other users, so the case's "three tasks, one with `beta`" setup cannot hold.
**Case:** [TC-03](../../TEST-CASES.md#tc-03) · **Report:** [verification.md](verification.md)
**Type:** UI
**Explored-At:** da33382919ad2abe7a561f30e186a77c4a5507f5 (check/qa-feedbacks)
**Source:** 0011-master-task-search — dev tasks landed: none — already built
**Environment:** http://localhost:5173 · Electron 41.7.0 (Chrome crashes in this environment) · 1000x660 · Claude Code agent + Cypress 16.1.1

## Step 1 — Given I am signed in on the board and the search input is empty, with no clear control shown
**Did:** registered a fresh user (unique email), created three tasks (one containing `beta`), left the search input empty.
**Saw:** board header reads "52 tasks"; search box shows its placeholder "Search tasks" with no clear (X) control; the To Do column lists 52 tasks, mostly not created in this run.
**Verdict:** pass
![step 1](exploration/01-board-empty-search.png)

## Step 2 — When I type `beta` in the search input and the board shows only the one matching task
**Did:** typed `beta` in the search input.
**Saw:** header reads "6 tasks"; To Do shows 6 cards (five titled "Beta <timestamp>" from earlier runs, plus this run's); a clear (X) control appeared in the input. Expected exactly one matching task.
**Verdict:** fail
![step 2](exploration/02-typed-beta-one-match.png)

## Step 3 — And I click the clear control
**Did:** clicked the clear (X) control in the search input.
**Saw:** the input emptied and the X disappeared; in this frame the board still showed the 6 filtered cards.
**Verdict:** pass
![step 3](exploration/03-clicked-clear.png)

## Step 4 — Expected: the search input is empty, the clear control is no longer shown, and all three tasks are shown again.
**Did:** waited half a second after the click and looked at the board.
**Saw:** input empty (placeholder), no clear control, header "52 tasks", To Do lists all 52 tasks again; the board never held "three" tasks, so the literal "all three tasks" is not true.
**Verdict:** fail
![step 4](exploration/04-expected-board-restored.png)

## If not PASS
**Classification:** case — PRODUCT.md says all users share one implicit workspace with no per-user isolation, so a new user's board is never just their three tasks, and the fixed word `beta` collides with tasks from earlier runs; the case's setup and counts cannot hold.
**Bug:** none in the product. Failing steps 2 and 4 · expected (from the case): only the one `beta` task shown, then "all three tasks" restored · actual: 6 tasks shown for `beta`, then 52 restored. The clear control itself behaved correctly (input emptied, X gone, filter lifted).
**Obstacles:** Chrome crashed with "* is not a valid URL" even on the project's own smoke spec, so the run used Electron. Cypress records no trace. The screenshot right after the click (step 3) still showed the 6 filtered cards; the board had restored by the next frame. QA to amend the case: unique per-run search word, and counts relative to the tasks the run created.

## Evidence
[video](exploration/video.mp4) (Cypress records no trace)

- `exploration/01-board-empty-search.png` — sha256 `28c5767679317932ac72fcfef9c9e0e9c9c44f207e49a3729b1474afe2fb9263`
- `exploration/02-typed-beta-one-match.png` — sha256 `eef2cbe05c57242637285c92d2cc3ab44c2da66d2ad1eb2fa83dc3804a100497`
- `exploration/03-clicked-clear.png` — sha256 `6ecadd89e125ab5c03ce34c161d5ed2410a7051540b1b049420dca1a593c1bbf`
- `exploration/04-expected-board-restored.png` — sha256 `28c5767679317932ac72fcfef9c9e0e9c9c44f207e49a3729b1474afe2fb9263`
- `exploration/video.mp4` — sha256 `2b101f84831a7c31c45a6f83dc09d7810836d9677ae75a35297db4b38270c128`
