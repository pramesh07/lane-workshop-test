---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-11-23"
approved_sha256: "7c1c69c2b449cee9ecb3cd0f431cbf6790bd40cf8125f09f9ed3b743e43f9869"
---
# Exploration storyboard — Task T-qa-task-search-tc-02 — TC-02: No match shows the no-results message
> The frozen case (`snapshot-TSD.md`) walked once, step by step — a screenshot for every step
> (UI). Signed
> at the report gate through its sha256. How to explore: `.lane/assists/qa-storyboard.md`.

**Outcome:** PASS — typing a term in no task showed "No tasks match your search", 0 tasks, and empty columns
**Case:** [TC-02](../../TEST-CASES.md#tc-02) · **Report:** [verification.md](verification.md)
**Type:** UI
**Explored-At:** b60ac33d3348e003e692814fcb4ee47dfaec39d3 (check/qa-feedbacks)
**Source:** 0011-master-task-search — dev tasks landed: T-task-search-ncpkm2, T-task-search-xm28ac
**Environment:** http://localhost:5173 · Chrome 157 (headless) · 1000x660 · Claude + Cypress 16.1.1

## Step 1 — Given I am signed in on the board and see both tasks
**Did:** registered a new user (signed in on registration) and created two tasks, "Alpha <ts>" and "Beta <ts>"
**Saw:** board for the new user's email with both "Alpha 1795414186873" and "Beta 1795414186873" cards in To Do; header "42 tasks"
**Verdict:** pass
![step 1](exploration/01-board-with-both-tasks.png)

## Step 2 — When I type the unmatched term in the search input
**Did:** typed `zqxjwv` in the "Search tasks" input
**Saw:** input holds "zqxjwv", header count "0 tasks", every column "No tasks", and the line "No tasks match your search" above the board
**Verdict:** pass
![step 2](exploration/02-unmatched-term-typed.png)

## Step 3 — Expected: no task cards are shown and the "no tasks match" message is displayed.
**Did:** looked at the board after the term was applied
**Saw:** no task cards in any column; the message "No tasks match your search" is displayed
**Verdict:** pass
![step 3](exploration/03-expected-no-results-message.png)

## If not PASS
**Classification:** —
**Bug:** none
**Obstacles:** none — Cypress records no trace. Setup note: the board lists tasks from other accounts and earlier runs (42 tasks for a brand-new user), so the test cannot rely on "exactly two tasks"; the case still holds because the term matches none of them. A first run (and a re-run for clearer screenshots) left extra "Alpha/Beta <ts>" tasks on the shared board.

## Evidence
[video](exploration/video.mp4) (Cypress records no trace)

- `exploration/01-board-with-both-tasks.png` — sha256 `ba2fc3052da259b276a04c3a6c3fc1778571e92e2f4db5346cbcee3bac8e5bb0`
- `exploration/02-unmatched-term-typed.png` — sha256 `aeb6e9715410329b131ceb82d550f8445c9830f94e82e290759d956b29d4d525`
- `exploration/03-expected-no-results-message.png` — sha256 `aeb6e9715410329b131ceb82d550f8445c9830f94e82e290759d956b29d4d525`
- `exploration/video.mp4` — sha256 `653ad335bde42ebcfefd268b70d1245ea1cd648d70382bc193fa8acfb09b274b`
