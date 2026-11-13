# Behavior Spec — T-task-search-ncpkm2: Search tasks by title or description through the API
> Source: task card ACs + docs/features/0011-master-task-search/tasks/T-task-search-ncpkm2/snapshot-TSD.md
> One test at a time. B-1 = tracer bullet. Never write B-N+1 before B-N is GREEN.
> Fill a behavior's Given/When/Then JUST BEFORE you `lane red` it — `lane red` checks
> only the behavior it's about to prove, so later B-N may stay stubs until their turn.
> B-N below seed from the card's drivable ACs (behavior / e2e) — a starting point, not
> final. One AC may be several behaviors (split it); the Critic may surface more (add
> them). B-numbering is the Coordinator's, not fixed by AC count. Invariant /
> non-functional ACs are not RED→GREEN cycles — any are listed in their own section.

## B-1 (tracer bullet): AC-1 [behavior]: `GET /api/tasks?q=<term>` returns only tasks whose title or description contains the term, case-insensitively, as a substring (a title-only match and a description-only match are both returned).
- Given: tasks "Fix Login bug" (no description), "Write docs" with description "mentions the LOGIN page", and "Unrelated" with description "nothing"
- When: a signed-in user requests `GET /api/tasks?q=login`
- Then: `200` with exactly the first two tasks (title-only and description-only match, case-insensitive)

## B-2: AC-2 [behavior]: Absent, empty or whitespace-only `q` returns the full unfiltered list; a term with no matches returns `200` with `[]`.
- Given: tasks "Alpha" and "Beta" exist
- When: a signed-in user lists tasks with no `q`, `q=`, `q=   `, or `q=zzz`
- Then: the first three return both tasks; `q=zzz` returns `200` with `[]`

## B-3: AC-3 [behavior]: `%`, `_` and `\` in `q` match only themselves (`q=%` does not return every task, `q=a_c` does not match "abc"); padded input such as `q=%20bug%20` behaves as `q=bug`.
- Given: tasks "100% done", "snake_case name", "abc", "back\\slash", "bug report"
- When: a signed-in user searches `q=%`, `q=a_c`, `q=_`, `q=\`, and `q=%20bug%20`
- Then: `%` returns only "100% done"; `a_c` returns nothing; `_` returns only "snake_case name"; `\` returns only "back\\slash"; the padded `bug` returns only "bug report"

## B-4: AC-4 [behavior]: A `q` longer than 200 characters is rejected with `422`; quote and semicolon characters in `q` return `200` without error.
- Given: a task "O'Brien; DROP TABLE tasks" exists
- When: a signed-in user searches with a 201-character `q`, a 200-character `q`, and `q=O'Brien; DROP`
- Then: 201 characters gives `422`; 200 characters gives `200`; the quote/semicolon search returns that task with `200`

## B-5: AC-5 [behavior]: Matching tasks keep the unfiltered ordering and the existing response shape.
- Given: tasks across statuses and positions, three titled "match ..." and one "other"
- When: a signed-in user searches `q=match`
- Then: the result equals the unfiltered list restricted to the matching tasks (same order, same fields)

## Invariants & non-functional ACs (NOT RED→GREEN cycles)
> Not standalone behaviors to drive. An invariant usually holds as a property of a
> behavior above (state which) or is locked by a guard test recorded off-ledger with
> `lane red --regression`. Non-functional ACs are validated out-of-band (load test, etc.).
- AC-6 [invariant]: `GET /api/tasks?q=...` without a valid Bearer token returns `401`. — coverage: regression guard `test_search_requires_authentication` (off-ledger)

