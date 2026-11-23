---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-11-23"
approved_sha256: "0fcb73285b2b065c3a767e6fff4cd08a3506e9d8a8f6b6a43f85b87591cdec9b"
---
# Test Cases 0013 — Task search board
> Gate 2 of 3. One `## TSD S-0013.nn — TC-nn: <title>` section per case, each its own story id;
> each becomes one QA task, frozen at `lane start`. Use `###` or plain bold lines inside a case,
> never `##`. How to write and break them down: `.lane/assists/qa-test-cases.md`.
> Links: each case starts with `<a id="tc-NN"></a>` (the storyboard links back to it).

## TSD S-0013.01 — TC-01: Search term filters the board
<span id="tc-01"></span>
**Covers:** S-0011.02 AC-2, AC-10 · **Priority:** P1 · **Automation:** automated
**Setup:** a newly registered, signed-in user with three tasks: one with unique word `alpha` in its title, one with `alpha` only in its description, one containing neither (words are random per run)

**Steps:**
1. Given I am signed in on the board and see all three tasks
2. When I type `ALPHA` in the search input
3. And I wait for the board to settle on the result

**Expected:** only the two tasks containing `alpha` (title or description) are shown, in whichever columns they belong to; the task without it is not shown; each column's count equals the number of tasks it shows.

## TSD S-0013.02 — TC-02: No match shows the no-results message
<span id="tc-02"></span>
**Covers:** S-0011.02 AC-4 · **Priority:** P1 · **Automation:** automated
**Setup:** a newly registered, signed-in user with two tasks; the search term is a random word contained in neither

**Steps:**
1. Given I am signed in on the board and see both tasks
2. When I type the unmatched term in the search input

**Expected:** no task cards are shown and the "no tasks match" message is displayed.

## TSD S-0013.03 — TC-03: Clear control restores the full board
<span id="tc-03"></span>
**Covers:** S-0011.02 AC-5, AC-10 · **Priority:** P1 · **Automation:** automated
**Setup:** a newly registered, signed-in user with three tasks, only one containing the unique word `beta`

**Steps:**
1. Given I am signed in on the board and the search input is empty, with no clear control shown
2. When I type `beta` in the search input and the board shows only the one matching task
3. And I click the clear control

**Expected:** the search input is empty, the clear control is no longer shown, and all three tasks are shown again.
