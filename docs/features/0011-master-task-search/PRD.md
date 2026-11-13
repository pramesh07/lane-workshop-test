---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-11-13"
approved_sha256: "ab7381d4da9ab5e59aced9e4fcf7f2207a6fb869e97477d1a8fb37c563a69750"
---
# PRD 0011 — Master task search
> User stories + acceptance criteria + success metrics. Signed off by PM + SA + DS.
> Feature-scoped (LANE §8): one PRD per feature/milestone, under docs/features/<FEAT>-<slug>/.

**Source:** the discovery document 0011 (`BRIEFING.md`, approved 2026-11-13)
**Parent:**

**Decisions taken from the briefing's open questions (assumptions stated there, confirm at approval):**
- Search runs on the server, through an optional `q` parameter on `GET /api/tasks`.
- `%`, `_` and `\` typed by the user are matched as literal characters, never as wildcards.
- Leading and trailing whitespace is trimmed; a query that is empty after trimming means "no filter". Maximum length 200 characters, matching the title limit.
- Dragging stays enabled while a search is active; it must not break the board.

---

## Story S-0011.01 — Search tasks by title or description through the API
As a signed-in user I want to list tasks filtered by a search term so that I can find a task from part of its title or description.

**Acceptance criteria:** (tag each: `behavior` | `invariant` | `non-functional` | `e2e`)
- [ ] AC-1 [behavior] — `GET /api/tasks?q=<term>` returns only tasks whose title or description contains the term, matched case-insensitively as a substring.
- [ ] AC-2 [behavior] — A task that matches only in its description (not its title) is returned, and one that matches only in its title is returned.
- [ ] AC-3 [behavior] — Without `q`, or with `q` that is empty or only whitespace, the response is the full unfiltered list, exactly as before.
- [ ] AC-4 [behavior] — A term with no matches returns `200` with an empty list.
- [ ] AC-5 [behavior] — `%`, `_` and `\` in `q` match only themselves: `q=%` does not return every task, and `q=a_c` does not match "abc".
- [ ] AC-6 [behavior] — Leading and trailing whitespace in `q` is ignored (`q=%20bug%20` behaves as `q=bug`).
- [ ] AC-7 [behavior] — A `q` longer than 200 characters is rejected with `422`.
- [ ] AC-8 [behavior] — Matching tasks keep the same ordering as the unfiltered list, and response items have the same shape as today.
- [ ] AC-9 [invariant] — `GET /api/tasks?q=...` still requires a valid Bearer access token and returns `401` without one.
- [ ] AC-10 [invariant] — `q` is passed to the database as a bound parameter, so SQL metacharacters such as `'` and `;` in `q` do not error and do not change the query.
- [ ] AC-11 [e2e] — A signed-in user calling the running API with `q` receives only the matching tasks they created.

**Success metric:** every case above passes in the backend pytest suite against the real Postgres on port 5435.

---

## Story S-0011.02 — Search box on the board
As a signed-in user I want a search box on the board so that I can narrow the visible tasks to those matching a title or description phrase.

**Acceptance criteria:** (tag each: `behavior` | `invariant` | `non-functional` | `e2e`)
- [ ] AC-1 [behavior] — The board header shows a labelled search input, reachable by keyboard.
- [ ] AC-2 [behavior] — Typing a term shows, in all four columns, only the tasks whose title or description contains it (case-insensitive), and column counts reflect the filtered tasks.
- [ ] AC-3 [behavior] — Requests are debounced: typing quickly sends one request for the settled term, not one per keystroke.
- [ ] AC-4 [behavior] — When nothing matches, the board shows a clear "no tasks match" message instead of empty columns only.
- [ ] AC-5 [behavior] — A clear control (visible only when the input has text) empties the input and restores the full board.
- [ ] AC-6 [behavior] — Creating, editing, moving or deleting a task while a search is active keeps the active filter applied afterwards.
- [ ] AC-7 [invariant] — Components never call `api.ts` or `fetch` directly; search state and requests go through `useTasks`, and the request goes through `api.ts`.
- [ ] AC-8 [non-functional] — The input has an accessible name, the clear control has an accessible label, and the empty-results message is announced to assistive technology.
- [ ] AC-9 [non-functional] — `npm run build` (type check) passes with no errors.
- [ ] AC-10 [e2e] — A signed-in user types a word from a task description into the search box and sees only that task on the board, then clears the box and sees all tasks again.

**Success metric:** a user can locate a known task by a fragment of its title or description in one typed term; verified by human review of the board plus the `npm run build` type check (there is no frontend test runner in dev tasks).
