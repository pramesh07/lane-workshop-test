---
approved_by: ""
approved_at: ""
---
# Test Cases <FEAT> — <title>
> Gate 2 of 3. One `## TSD S-<FEAT>.nn — TC-nn: <title>` section per case, each its own story id;
> each becomes one QA task, frozen at `lane start`. Use `###` or plain bold lines inside a case,
> never `##`. How to write and break them down: `.lane/assists/qa-test-cases.md`.
> UI only — no request / endpoint / status-code cases; automated later in `qa-automation/` (Cypress).
> Links: each case starts with `<a id="tc-NN"></a>` (the storyboard links back to it).

## TSD S-<FEAT>.01 — TC-01: <title>
<a id="tc-01"></a>
**Covers:** <S-NNNN.nn AC-n> · **Priority:** <P1 / P2 / P3> · **Automation:** <automated / manual>
**Setup:** <data or state the test creates for itself, one line>

**Steps:**
1. <Given … — one action or state, one line>
2. <When …>
3. <And … — never the Expected again: it is checked once, below>

**Expected:** <exactly what the user sees in the UI, e.g. the text "Welcome, Ada" on /home; a toast by kind — success / error — never its wording>
