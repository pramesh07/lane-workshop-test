---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-11-26"
approved_sha256: "f74394840f265c4be2219e677fe97c8c0b96db8b514b175dfcde488366e355ec"
---
# Exploration storyboard — Task T-qa-task-search-tc-03 — TC-03: Clear control restores the full board
> The frozen case (`snapshot-TSD.md`) walked once, step by step — a screenshot for every step
> (UI). Signed
> at the report gate through its sha256. How to explore: `.lane/assists/qa-storyboard.md`.

**Outcome:** PASS — with a clean board and three tasks (one containing `beta`), typing `beta` showed one task, and the clear control emptied the input, disappeared, and brought all three tasks back.
**Case:** [TC-03](../../TEST-CASES.md#tc-03) · **Report:** [verification.md](verification.md)
**Type:** UI
**Explored-At:** 4aa289d8f88b8c88811bc4d8dc57735d4625df74 (check/qa-feedbacks)
**Source:** 0011-master-task-search — dev tasks landed: none — already built
**Environment:** http://localhost:5173 · Electron 41.7.0 (Chrome crashes in this environment) · 1000x660 · Claude Code agent + Cypress 16.1.1

## Step 1 — Given I am signed in on the board and the search input is empty, with no clear control shown
**Did:** deleted every task on the shared board first (at the user's request), registered a fresh user (unique email), created three tasks (one containing `beta`), left the search input empty.
**Saw:** board header "3 tasks"; To Do lists "Alpha …", "Beta… beta", "Gamma …"; the search box shows its placeholder "Search tasks" with no clear (X) control.
**Verdict:** pass
![step 1](exploration/01-board-empty-search.png)

## Step 2 — When I type `beta` in the search input and the board shows only the one matching task
**Did:** typed `beta` in the search input.
**Saw:** header "1 task"; To Do shows only the card "Beta… beta"; a clear (X) control appeared in the input.
**Verdict:** pass
![step 2](exploration/02-typed-beta-one-match.png)

## Step 3 — And I click the clear control
**Did:** clicked the clear (X) control in the search input.
**Saw:** the input emptied and the X disappeared; in this frame (taken right after the click) the board still showed the one filtered card.
**Verdict:** pass
![step 3](exploration/03-clicked-clear.png)

## Step 4 — Expected: the search input is empty, the clear control is no longer shown, and all three tasks are shown again.
**Did:** waited half a second after the click and looked at the board.
**Saw:** input empty (placeholder), no clear control, header "3 tasks", To Do lists "Alpha …", "Beta… beta" and "Gamma …" again.
**Verdict:** pass
![step 4](exploration/04-expected-board-restored.png)

## If not PASS
**Classification:** —
**Bug:** none
**Obstacles:** none that affect the verdict. Chrome crashed with "* is not a valid URL" even on the project's own smoke spec, so the run used Electron. Cypress records no trace. The board is a shared workspace, so all existing tasks were deleted through the UI before this run; the earlier FAIL run on a 52-task board is replaced by this one. The step 3 frame was taken right after the click, before the board re-rendered; step 4 shows it restored. An e2e must wait for the board to restore (assert, don't snapshot immediately).

## Evidence
[video](exploration/video.mp4) (Cypress records no trace)

- `exploration/01-board-empty-search.png` — sha256 `427981b701e5e9efda98611dc6a2728ac154ee31860c80f6627c2d6152c2fa2c`
- `exploration/02-typed-beta-one-match.png` — sha256 `12d8be0c5f57beba669f9794bbe6a021defc86d90f7472ac138f88fcee1c0d47`
- `exploration/03-clicked-clear.png` — sha256 `da5bb6669c96493c66ed7ffc7a4d2e6238da77d672cdcab137aadc2ce7a84ca0`
- `exploration/04-expected-board-restored.png` — sha256 `427981b701e5e9efda98611dc6a2728ac154ee31860c80f6627c2d6152c2fa2c`
- `exploration/video.mp4` — sha256 `fc090c666a5071b83b06f96dac780a0348814ebb650494e1098c97d1ff17db8a`
