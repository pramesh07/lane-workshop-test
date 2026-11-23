## TSD S-0013.01 — TC-01: Search term filters the board
<span id="tc-01"></span>
**Covers:** S-0011.02 AC-2, AC-10 · **Priority:** P1 · **Automation:** automated
**Setup:** a newly registered, signed-in user with three tasks: one with unique word `alpha` in its title, one with `alpha` only in its description, one containing neither (words are random per run)

**Steps:**
1. Given I am signed in on the board and see all three tasks
2. When I type `ALPHA` in the search input
3. And I wait for the board to settle on the result

**Expected:** only the two tasks containing `alpha` (title or description) are shown, in whichever columns they belong to; the task without it is not shown; each column's count equals the number of tasks it shows.
