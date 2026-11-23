---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-11-23"
approved_sha256: "d6571cfaf5dfe6018b1c30c481bf96ec3e70b4566832f2cd15ace4a8c040e838"
---
# Exploration storyboard — Task T-qa-task-search-tc-01 — TC-01: Search term filters the board
> The frozen case (`snapshot-TSD.md`) walked once, step by step — a screenshot for every step
> Signed
> at the report gate through its sha256. How to explore: `.lane/assists/qa-storyboard.md`.

**Outcome:** PASS — the uppercase term showed only the two tasks containing the word (one in title, one in description); the unrelated task disappeared and the To Do count read 2
**Case:** [TC-01](../../TEST-CASES.md#tc-01) · **Report:** [verification.md](verification.md)
**Type:** UI
**Explored-At:** 40620cc14bbb55159c135a81a77b48307055360c (check/qa-feedbacks)
**Source:** 0011-master-task-search — dev tasks landed: none — already built
**Environment:** http://localhost:5173 · Chrome 157.0.8103.79 · 1000x660 · Claude + Cypress 16.1.1

## Step 1 — Given I am signed in on the board and see all three tasks
**Did:** registered a new user, created three tasks (word in title, word in description, neither)
**Saw:** "TODO Board — 3 tasks", To Do count 3 with all three cards; the other columns at 0
**Verdict:** pass
![step 1](exploration/01-board-with-three-tasks.png)

## Step 2 — When I type `ALPHA` in the search input
**Did:** typed the run's unique word in capitals (`ALPHAMWSTKDBH`) in "Search tasks"
**Saw:** the input holds the term and shows a clear (x) control
**Verdict:** pass
![step 2](exploration/02-typed-uppercase-term.png)

## Step 3 — And I wait for the board to settle on the result
**Did:** waited until the unrelated task left the board
**Saw:** the header reads "2 tasks" and only two cards remain
**Verdict:** pass
![step 3](exploration/03-board-settled.png)

## Step 4 — Expected: only the two tasks containing `alpha` (title or description) are shown, in whichever columns they belong to; the task without it is not shown; each column's count equals the number of tasks it shows.
**Did:** looked at the settled board
**Saw:** To Do shows "Title alphamwstkdbh one" and "Plain title two / has alphamwstkdbh in description", count 2; "Unrelated third" absent; In Progress, In Review and Done show 0 and "No tasks"
**Verdict:** pass
![step 4](exploration/04-expected-filtered-board.png)

## If not PASS
**Classification:** —
**Bug:** none
**Obstacles:** the case's `alpha` is a per-run unique word, so `ALPHA` was typed as that word in capitals; Cypress records no trace

> The Cypress spec is NOT written while exploring. PASS (committed) → the spec and the report.
> FAIL / BLOCKED → stop; the assist says what happens next.

## Evidence
[video](exploration/video.mp4) (Cypress records no trace)

- `exploration/01-board-with-three-tasks.png` — sha256 `eb00e542dd5878dd94b4c63074b3b841dedbbe6983b2f0aff87ec7f314eec4d9`
- `exploration/02-typed-uppercase-term.png` — sha256 `4a381ad75e65500a0c80a1c05cc941744dcbda219c73ee6c4147ce7e075542a1`
- `exploration/03-board-settled.png` — sha256 `ccf8a04133fca23dcd54d7dc032ed311cf424f9cb21b982b63fa0610c952af92`
- `exploration/04-expected-filtered-board.png` — sha256 `ccf8a04133fca23dcd54d7dc032ed311cf424f9cb21b982b63fa0610c952af92`
- `exploration/video.mp4` — sha256 `061eed714d2180569766d4a7affac0dd6eb40e10c0efa208cab4d92c232164ef`
