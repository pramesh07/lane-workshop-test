---
approved_by: ""
approved_at: ""
---
# Test Cases <FEAT> — <title>
> One `## TSD S-<FEAT>.nn — TC-nn: <title>` section per test case, each with its OWN story id
> (S-<FEAT>.01, S-<FEAT>.02, … — never repeated). Each section becomes ONE QA task, and
> `lane start` freezes that section as the task's `snapshot-TSD.md` — the case the exploration
> and the e2e are judged against. Use `###` (never `##`) inside a case: a `##` heading ends the
> section. Black-box, **UI only**: every expected result is observable in the browser — never
> through the code's internals, and never through a direct API call (API-level behaviour is the
> dev backend suite's). Gate 2 of 3.
> After gate 2 — the breakdown is mechanical: one card per case, exactly as
> `.lane/assists/qa-test-cases.md` § "After gate 2" says. The dev breakdown assist
> (`assist_breakdown`, slicing into vertical slices) does not apply to a qa feature.

## TSD S-<FEAT>.01 — TC-01: <title>
| Field | Value |
|-------|-------|
| Covers | <source story + AC, e.g. S-0003.01 AC-2> |
| Priority | <P1 / P2 / P3> |
| Automation | <automated / manual> |
| Preconditions / Test data | <state the run sets up for itself> |
| Steps (Given / When / Then) | <Given … / When … / And … / Then … — one clause per step of the exploration storyboard> |
| Expected result | <observable in the browser UI only; a toast is "a success/error toast", never its wording> |
