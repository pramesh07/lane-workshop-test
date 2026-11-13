---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-11-13"
approved_sha256: "f0ccba907e1eec8967e6209f6a6895dbfa16842f55aa8eb01c7032ce95ea87a1"
---
# Briefing 0011 — Master task search
> Scratch pad — flesh the idea out before committing to a PRD.
> ★ Gate: stakeholder (PM / SA / client) approves before any PRD work begins.
> Approve by running `lane approve` — lane writes the stamp after your y/N confirm.
> Do NOT edit the frontmatter fields by hand; a hand-typed stamp does not count.

## Why
The board shows every task in four columns, and the only way to find one is to scan
them by eye. As the task count grows, users who remember part of a title or a phrase
from a description have no fast way to locate that task. This is for every signed-in
user of the shared board. Search is the next obvious gap in basic task management
after create, edit, move, and delete.

## Hypothesis
Add a search box to the board header that filters tasks by a case-insensitive match
against the task title or description. The backend exposes the filter on the existing
task list endpoint (`GET /api/tasks`) through an optional query parameter, and the
frontend wires a search input to it through the existing `useTasks` hook, so the
board shows only matching tasks across all four columns.

## Mocks / references
- None yet. Reuse the existing shadcn/ui input primitive and the board header layout
  that already holds the "Log out" button.
- Prior art: the existing `GET /api/tasks` list and CSV export routes in
  `backend/app/routers/tasks.py`.

## Scope hints
**Probably in:**
- Backend: an optional search query parameter on `GET /api/tasks`, matched
  case-insensitively as a substring against title and description. The query lives in
  `crud.py`, the request and response shapes stay in `schemas.py`, and the route stays
  behind the existing auth dependency.
- Backend pytest coverage for the search behavior, run against the Postgres on port 5435.
- Frontend: a search input component in `frontend/src/components/`, with the search
  state and fetching handled in `useTasks` and the request made only through `api.ts`.
- Debounced input, a clear control, and an empty-results state on the board.
- Verification of the frontend by human review plus `npm run build`.

**Probably out:**
- Searching any field other than title and description. The task model has no labels,
  assignees, or comments to search.
- Full-text ranking, fuzzy matching, highlighting of matched text, and saved searches.
- Searching within the CSV export.
- Drag-and-drop behavior while a filter is active, beyond keeping it from breaking.
- Frontend unit tests and Playwright or Cypress end-to-end tests inside the dev task.
- Database schema changes or indexes. There is no migration tool, so this uses plain
  `ILIKE` queries.

## Open questions
<!-- Must be resolved before PRD. Delete each line when answered. -->
- Should the filter run on the server for every change (the hypothesis) or filter the
  already-loaded tasks on the client? The server approach is assumed because the API is
  in scope.
- How should `%` and `_` typed by the user be treated in `ILIKE` patterns: escaped as
  literal characters (assumed) or passed through as wildcards?
- Should dragging a card be disabled while a search is active, since positions inside a
  filtered column may not reflect the full ordering?
- Should the minimum query length be 1 character, and should leading and trailing
  whitespace be trimmed?
- `.lane/lane.config` has an empty `test_cmd`. It needs the pytest command (`uv run pytest`
  from `backend/`) before `lane start` can claim red-green tasks.

## Approval
Run `lane approve` — lane stamps the frontmatter (name, date, content hash) after you confirm.
Editing this file after approval invalidates the stamp and reopens the gate.
