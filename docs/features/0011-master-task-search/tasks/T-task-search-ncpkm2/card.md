---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-11-13"
approved_sha256: "4f0cf814861b8bf94bb2c742a375a6fb1f47daf7113fbf40bc4a5f4f21400b5a"
---
## Task T-task-search-ncpkm2 — Search tasks by title or description through the API
**Parent:** story S-0011.01 · feature 0011 (docs/features/0011-master-task-search/ — its BRIEFING.md + PRD.md + TSD.md)
**Slice:** `GET /api/tasks` accepts an optional `q` and returns only matching tasks, with backend tests against the real database.
**Acceptance criteria:** (tag each `behavior`/`invariant`/`non-functional`/`e2e`; behavior ACs = observable outcome through an interface — NO "calls X / saves to table Y / uses lib Z")
- [ ] AC-1 [behavior]: `GET /api/tasks?q=<term>` returns only tasks whose title or description contains the term, case-insensitively, as a substring (a title-only match and a description-only match are both returned).
- [ ] AC-2 [behavior]: Absent, empty or whitespace-only `q` returns the full unfiltered list; a term with no matches returns `200` with `[]`.
- [ ] AC-3 [behavior]: `%`, `_` and `\` in `q` match only themselves (`q=%` does not return every task, `q=a_c` does not match "abc"); padded input such as `q=%20bug%20` behaves as `q=bug`.
- [ ] AC-4 [behavior]: A `q` longer than 200 characters is rejected with `422`; quote and semicolon characters in `q` return `200` without error.
- [ ] AC-5 [behavior]: Matching tasks keep the unfiltered ordering and the existing response shape.
- [ ] AC-6 [invariant]: `GET /api/tasks?q=...` without a valid Bearer token returns `401`.
**End-to-end AC:** AC-7 [e2e] — a signed-in user calling the running API with `q` receives only the matching tasks they created.
**Tests:** AC-1, AC-2, AC-3, AC-4, AC-5, AC-6, AC-7  ← ordered; first = tracer bullet
**Test scope:** tests/T-task-search-ncpkm2/   ← documentation: where this task's OWN tests live. Scope is NOT configured — red/green scope to the changed test files and `verify` derives it from the RED commits (ADR-0002); `review` runs the FULL suite. This line is a human pointer only.
<!-- approval: written by `lane approve` as frontmatter (approved_by/at/sha256) after a human confirms — never hand-edit -->
**Done =** reviewable PR, all tests pass, links to chain. One PR per task (default).
