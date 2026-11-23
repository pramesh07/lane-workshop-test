## TSD S-0013.02 — TC-02: No match shows the no-results message
<span id="tc-02"></span>
**Covers:** S-0011.02 AC-4 · **Priority:** P1 · **Automation:** automated
**Setup:** a newly registered, signed-in user with two tasks; the search term is a random word contained in neither

**Steps:**
1. Given I am signed in on the board and see both tasks
2. When I type the unmatched term in the search input

**Expected:** no task cards are shown and the "no tasks match" message is displayed.
