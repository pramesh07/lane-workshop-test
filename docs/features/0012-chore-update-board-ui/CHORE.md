---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-11-13"
approved_sha256: "78e6a9057d18643f0145c11f8050832090de1bad84c49de112a8ba6dfec159bb"
---
# Plan 0012 — Polish the task board UI
> The ONE document of this kind of work: the issue in the words it arrived in, what was
> explored in the code before planning, the plan, and what this work SKIPS. One `lane approve`
> stamp covers all of it — plan and skips together — and this kind's one task is created with
> it. This kind runs no TDD ledger and takes no review stamp: the task is plain commits, and
> `lane done` runs the suite when test_cmd is set. Outgrown one document? Say so when you hand
> the gate over; the human decides at the stamp, and the heavier work starts as its own feature.

**Issue:** "i want to enchange the UI of the task board to make it better" (verbatim, typos included). The request names no specific defect, so this plan scopes "better" to visual polish and layout of the existing board, with no new features. If you want something else (dark mode, new fields, new interactions), say so at the gate.
**Explored:**
- `docs/context/PRODUCT.md`, `docs/context/BLUEPRINT.md`, `docs/context/CONSTITUTION.md`. Frontend changes are verified by human review plus `npm run build`, and there is no frontend test runner. Feature components live in `components/`, primitives in `components/ui/`, and `@/` imports are required. Status values are fixed at four. PRODUCT lists no due dates, labels or assignees.
- `frontend/src/components/board.tsx`. The header packs search, email, Export CSV, "New tasks", Change password and Log out into one flex row with no wrapping. The "New tasks" label is plural. The loading state is plain text.
- `frontend/src/components/column.tsx`. Columns use `bg-muted/40`, a dot and a count badge. The empty state is a dashed "No tasks" box. The drop highlight is a flat `bg-accent`.
- `frontend/src/components/task-card.tsx`. The card has a status stripe, a title, a clamped description and a relative timestamp. Edit and delete appear only on hover, so they are not reachable on touch devices.
- `frontend/src/components/task-search.tsx`, `frontend/src/index.css` (theme tokens, light only), `frontend/src/types.ts` (`STATUS_ACCENTS`, `STATUS_LABELS`), `frontend/src/lib/utils.ts` (`relativeTime`), `frontend/src/App.tsx`, `frontend/src/components/ui/badge.tsx`.
**Behavior:**
- The header stays usable on narrow screens. Secondary actions (Change password, Log out, the user email) are grouped so the row no longer overflows, and the primary actions (search, New task) stay visible.
- The header button reads "New task" (singular).
- Each column header shows a status-coloured count and a tinted column background, so the four columns are easier to tell apart at a glance.
- An empty column shows a friendlier empty state with an "Add task" prompt. The drop target gets a clearer highlight while dragging over it.
- Task cards have more consistent spacing and a clearer hover and drag state. The edit and delete buttons stay reachable on touch screens, where they are always visible below the `sm` breakpoint and hover-only above it.
- Loading shows skeleton columns instead of the plain "Loading tasks…" text.
**Must NOT change:** Drag-and-drop behaviour and ordering logic in `board.tsx` (`handleDrag*`, position maths). Any data flow through `useTasks` or `api.ts`. Backend, API shapes and the four statuses. Aria labels and roles that existing QA specs may rely on ("Add task to <status>", "Edit task", "Delete task", "Search tasks", the `role="status"` no-match message). The existing visible text of Export CSV, Log out and Change password.

## Execution Plan
> Approved BY this document's stamp: `lane start` copies this section verbatim into the
> worktree's exec-plan.md and carries your stamp onto it — no separate plan gate.

**Approach:** Class-name and markup changes in the existing frontend components only. No new dependencies, no data or hook changes, and no new files outside `components/`.
**Steps:**
- `frontend/src/components/board.tsx`: restructure the header (primary actions visible, secondary actions grouped, wrapping on small screens). Rename "New tasks" to "New task". Replace the loading text with skeleton columns. The drag handlers are not touched.
- `frontend/src/components/column.tsx`: tinted column surface, status-coloured count badge, a better empty state with an add prompt, and a clearer `isOver` highlight.
- `frontend/src/components/task-card.tsx`: spacing and hover/drag polish. Make the edit and delete buttons visible by default below `sm` and hover-only above it, keeping their aria-labels and the `onPointerDown` stop-propagation.
- `frontend/src/types.ts`: add a per-status tint map next to `STATUS_ACCENTS`, if the column tint needs it. No change to `TASK_STATUSES` or `STATUS_LABELS`.
- `frontend/src/index.css`: only if a new token is needed for the tints. No dark mode.
- Run `npm run build` from `frontend/` as the type check, then hand over for a human visual review.

## Skipped
> Every ceremony this work does not do, and why. You sign these with the plan.
- product spec: the Issue line is enough. This is visual polish with no new product behaviour, and PRODUCT.md already describes the board as it will remain.
- technical spec: the Behavior lines are enough. The change touches three or four presentational components, with no new data flow, API or architecture.
- tests: no ledger on this kind, and the project has no frontend test runner (CONSTITUTION). `npm run build` catches type errors, and the human catches visual regressions by running the board. Backend pytest is unaffected because no backend code changes.
- review stamp: none on this kind. The diff is class names and markup in a few files and is small enough for the human to read in full. Drag logic, hooks and API code are untouched and listed under Must NOT change.
