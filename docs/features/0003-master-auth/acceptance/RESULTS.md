---
approved_by: ""
approved_at: ""
---
# Results 0003
> QA's third stamp: every approved scenario has its e2e test on this branch. The tests live
> with the code, not here — in the harness's own folder, grouped under this feature's name
> (e.g. tests/acceptance/<feature folder>/). One line per scenario; lane checks each file is
> committed and names its SC id (tag the test with it). CI runs the tests on the QA PR.

**Harness:** <cypress | playwright | the repo's own e2e runner>

## Scenario → e2e test
- SC-1 → <path of the committed e2e test file>
