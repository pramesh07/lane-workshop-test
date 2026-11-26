## TSD S-0013.03 — TC-03: Clear control restores the full board
<span id="tc-03"></span>
**Covers:** S-0011.02 AC-5, AC-10 · **Priority:** P1 · **Automation:** automated
**Setup:** a newly registered, signed-in user with three tasks, only one containing the unique word `beta`

**Steps:**
1. Given I am signed in on the board and the search input is empty, with no clear control shown
2. When I type `beta` in the search input and the board shows only the one matching task
3. And I click the clear control

**Expected:** the search input is empty, the clear control is no longer shown, and all three tasks are shown again.
