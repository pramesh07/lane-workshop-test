---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-09-17"
approved_sha256: "231ed9450383f742127da1b252d3bee812519a3613e160da1d18bfb730ff7e31"
---
# Patch 0001 — Task card visual polish

> A `patch` iteration — the TWO-STAMP ceremony for small, known-scope work (a bug fix, a
> tweak, one behavior, one PR). This ONE document is the ticket + TSD + task card + exec
> plan: your single `lane approve` stamp covers all of it (stamp 1 of 2; stamp 2 is the
> verification report at the end). The TDD ledger, Critic snapshot, and verify replay are
> unchanged — a patch removes redundant signatures, never proof.

**Severity:** minor
**Source:** Direct user request in session (2026-09-17) — "enhance some UI features", scoped
at the asking to task-card visual polish only.   ← audit chain

**Current behavior:** A task card (`frontend/src/components/task-card.tsx`) renders only a
title and an optional truncated description. Three gaps show up in daily board use:
1. Nothing on the card says when it last changed — `Task.updated_at` is fetched from the API
   and carried in the frontend `Task` type, but never displayed. To see whether a card is
   stale, you have to open the edit dialog, and even that does not show a timestamp.
2. Status colour lives only in the column header dot (`COLUMN_ACCENTS` in `column.tsx`). Once
   a card is picked up, the `DragOverlay` copy floats free of its column and carries no
   status colour at all, so mid-drag there is no visual cue for where it came from.
3. Drag/hover feedback is coarse: hover changes shadow only, the dragged original drops to
   `opacity-40`, and the overlay is a flat `rotate-2` — no lift, no scale, and the transition
   applies to `shadow` alone, so the movement reads as a jump rather than a lift.

**Expected behavior:**
1. Each card shows a compact relative "updated" timestamp (e.g. `2h ago`, `3d ago`) derived
   from `updated_at`, with the exact timestamp available on hover via `title`.
2. Each card carries a status accent — the same colour as its column header dot — so status
   is readable on the card itself and on the drag overlay.
3. Hover and drag states read as a physical lift: a small translate/shadow change on hover
   and a scale + stronger shadow on the drag overlay, with transitions covering the
   properties that actually move.

**Must NOT change:** Drag-and-drop behavior and ordering (`@dnd-kit` sensors, `useSortable`
wiring, `data: { type: "Task", status }`, the `position`/`status` values sent to
`PATCH /api/tasks/{id}/move`); the edit and delete buttons, their `aria-label`s, and their
`onPointerDown` stop-propagation guard that keeps a button press from starting a drag; the
`Task` type and every backend contract — this patch is frontend-presentational and touches no
API, schema, or `crud.py` code; the four `TASK_STATUSES` values and `STATUS_LABELS`.

## TSD S-0001.01 — Task card presentation

> Behavior + contracts ONLY — never the library/method/pattern. The Critic anchors to THIS
> section (snapshot frozen at `lane start`), exactly as it would to a TSD.md section.

| Aspect | Spec |
|--------|------|
| Interfaces | `TaskCard` component props are unchanged (`task`, `onEdit`, `onDelete`, `overlay`). A new pure helper exported from `frontend/src/lib/` maps an ISO-8601 timestamp string to a short relative-time string. A status→accent-colour map moves out of `column.tsx` into the shared `frontend/src/types.ts` (alongside `STATUS_LABELS`) so both the column header and the card read one source; `column.tsx` consumes it instead of its private copy. No backend interface is touched. |
| Data / State | None added. Renders `Task.updated_at` and `Task.status`, both already present on the fetched `Task`. No new component state, no new hook, no new fetch — the `useTasks` hook stays the sole data path (CONSTITUTION convention 3). |
| Behavior | (a) A card displays a relative "updated" label derived from `updated_at`, sub-minute ages reading as "just now", and exposes the full timestamp as a native tooltip. (b) A card displays a status-coloured accent matching its column's header dot, present on both the in-column card and the `DragOverlay` copy. (c) Hover raises the card and drag lifts the overlay, via transitions on the properties that change; the dragged original stays visually de-emphasised. All three hold for every one of the four statuses and for a card with no description. |
| Boundaries | None faked. No external dependency is added — relative time is computed from the platform `Date`, not a date library (none is installed, and the CONSTITUTION's stack list does not include one). |
| Tests | N/A — see the task card's Tests line and the open question below. |

## Task T-ui-xc3p80 — Polish task card presentation
**Slice:** a complete observable behavior end-to-end + tests (full vertical)
**Acceptance criteria:** (tag each: `behavior` | `invariant` | `non-functional` | `e2e`)
- [ ] AC-1 [behavior]: A rendered task card shows a relative "updated" label from
  `updated_at` (under a minute → "just now"; otherwise a compact unit like `5m ago`,
  `2h ago`, `3d ago`), and hovering it reveals the full timestamp.
- [ ] AC-2 [behavior]: A rendered task card shows a status accent in the same colour as its
  column header dot, for all four statuses, and that accent is visible on the drag-overlay
  copy of the card as well.
- [ ] AC-3 [behavior]: Hovering a card lifts it and dragging scales the overlay, with the
  dragged original still de-emphasised in place; drag-and-drop ordering across and within
  columns behaves exactly as it did before.
- [ ] AC-4 [invariant]: The column header dot colour is unchanged for all four statuses after
  the accent map moves to `types.ts`, and edit/delete buttons still work without initiating
  a drag.
**Tests:** N/A — reason: presentational — the repo has NO frontend test runner (no `test` script
in `frontend/package.json`; `test_cmd` is empty in `.lane/lane.config`, and CONSTITUTION.md
records the absence as an open question), and AC-2/AC-3/AC-4 are Tailwind class assertions,
which test the framework rather than the product. Requested explicitly by the human. See the
open question below — AC-1's helper is genuinely testable and this opt-out gives up that proof.

## Execution Plan

> Approved BY the spec stamp: `lane start` copies this section verbatim into the worktree's
> exec-plan.md and carries your stamp onto it — no separate plan gate. Keep it last in this file.

**Approach:** Frontend-only, three focused edits inside the existing component split. Keep the
shadcn/ui `Card` primitive as the card shell (CONSTITUTION convention 4 — no new wrapper next
to feature components, nothing new under `ui/`). Put the relative-time helper in
`frontend/src/lib/` as a pure exported function beside `cn()`, and import it with the `@/`
alias (convention 5). Promote the status→accent map from `column.tsx` into `types.ts` next to
`STATUS_LABELS`, since it becomes shared domain data rather than one component's private
constant, and have `column.tsx` read it from there — that keeps the header dot and the card
accent from drifting apart. Styling stays Tailwind utility classes on the existing elements;
no CSS file, no animation library. Run `npm run build` (`tsc -b && vite build`) and
`npm run lint` (oxlint) from `frontend/` as the mechanical check that the changes compile and
lint clean, and confirm the three behaviors by eye in the running app.

**Boundaries & mocks:** None — no test doubles, no new dependency, no backend or DB change.

**Behaviors (TDD order):**
- B-1: Relative "updated" timestamp. Add the pure ISO-string → relative-label helper to
  `frontend/src/lib/`, then render it in a card footer with the full timestamp as the `title`
  attribute. Covers AC-1. (No RED commit — this task is `Tests: N/A`; see the Tests line.)
- B-2: Status accent. Move the accent map to `types.ts`, repoint `column.tsx` at it, and apply
  the accent to the card so it also rides along on the `DragOverlay` copy. Covers AC-2 and the
  header-dot half of AC-4.
- B-3: Hover and drag lift. Adjust the card's hover/drag/overlay classes and widen the
  transition to the properties that move, leaving the `useSortable` wiring and the buttons'
  `onPointerDown` guard untouched. Covers AC-3 and the buttons half of AC-4.

**Open questions:**
- RESOLVED (human, this session): no tests for this patch. Recorded so the stamp is explicit
  about what it gives up — B-1's helper is a pure function with real branching behavior and is
  the one part of this patch a test would genuinely prove; under `Tests: N/A` there is no RED→
  GREEN ledger and no verify replay, so the approved plan and the stamped verification report
  are this task's entire audit trail. Standing invitation, not a blocker: adding a frontend
  test runner would close the CONSTITUTION's open question and let a later patch cover it.
