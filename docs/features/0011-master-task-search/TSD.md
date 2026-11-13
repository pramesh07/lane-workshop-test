---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-11-13"
approved_sha256: "90817b82e157c1e4290a9793249bc2075f42c72974e27c984f1bbe44c37e1966"
---
# TSD 0011 — Master task search
> Behavior + contracts ONLY. Never name the library/method/pattern (over-spec = defeats spec-first).
> One section per PRD story. Critic anchors to this as the external executable spec.
> Story IDs are S-<FEAT>.nn — the <FEAT> prefix is what resolves this folder (docs/features/<FEAT>-*/),
> so the `## TSD S-<FEAT>.nn` header below must match the story ID exactly.

## TSD S-0011.01 — Search tasks by title or description through the API  (PRD §S-0011.01)
| Aspect | Spec |
|--------|------|
| Interfaces | `GET /api/tasks` gains one optional query parameter `q` (string, max 200 characters). Response stays a JSON list of task objects with the existing shape. A `q` over 200 characters yields `422`. No other route changes; the CSV export is unchanged and ignores search. |
| Data / State | No schema change, no new fields, no new state. Read-only. |
| Behavior | With a non-blank `q`, only tasks whose title or description contains the trimmed term are returned. The match ignores letter case and is a substring match on either field. A task whose description is empty can still match on title. Blank, whitespace-only or absent `q` returns every task. No match returns `200` with `[]`. The characters `%`, `_` and `\` count as ordinary characters: `q=%` returns only tasks containing a literal `%`, and `q=a_c` does not match "abc". Matching tasks come back in the same order as the unfiltered list. Quote and semicolon characters in `q` never cause an error. |
| Access | Any signed-in user, same as every task route. A missing or invalid access token returns `401`, with or without `q`. |
| Boundaries | The relational database (not ours to own). No clock, randomness, or filesystem use. |
| Tests | unit: none (no logic separable from the database). integration (backend, real database, through the HTTP interface): title-only match, description-only match, case-insensitivity, substring in the middle of a word, no `q`, empty `q`, whitespace-only `q`, padded `q`, no-match empty list, literal `%`, `_` and `\`, quote and semicolon input, 201-character `q` gives `422`, ordering equals the unfiltered ordering, `401` without a token. smoke: one request with `q` against the real database through the running API returns only the matching tasks. |

## TSD S-0011.02 — Search box on the board  (PRD §S-0011.02)
| Aspect | Spec |
|--------|------|
| Interfaces | Consumes `GET /api/tasks?q=<term>` from S-0011.01. Exposes a search input in the board header with the accessible name "Search tasks", a clear control with the accessible name "Clear search", and an empty-results message "No tasks match your search". The clear control exists only while the input holds text. |
| Data / State | The current search text and the filtered task list are held in the single task state layer used by the board. The search text is not persisted anywhere (not in the address bar, not in browser storage) and resets on page reload. |
| Behavior | Typing a term narrows all four columns to the matching tasks, and each column's count shows the filtered number. The request fires once after typing has paused for about a third of a second, using the trimmed text; a blank term loads the full board. If no task matches, the empty-results message is shown. The clear control empties the input and restores the full board. Creating, editing, moving or deleting a task while a term is active refreshes the board with the term still applied. A failed search request shows the same error feedback as a failed board load and leaves the previous results in place. Dragging a card still works while a term is active. |
| Access | Visible only to signed-in users, as the board already is. An expired access token is handled by the existing silent refresh, with no search-specific behavior. |
| Boundaries | The backend API (not ours to own at runtime) and the browser timer used for the pause before searching. |
| Tests | No frontend test runner exists in dev tasks. Verified by the production build's type check passing, plus human review of the board against the PRD criteria. The API behavior it depends on is covered by S-0011.01's tests. smoke: with the real backend running, typing a description word shows only the matching task and clearing restores all tasks (manual, human review). |
