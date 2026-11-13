---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-11-13"
approved_sha256: "ca8be9183ce9561ed955de82e37d5efecd4f102d0d879f1107cf54c914e86f62"
---
## Exec Plan — Task T-update-board-ui-s0q2rd
> Derived verbatim from the approved CHORE.md (`## Execution Plan` section) — the
> human's ONE stamp on that document covers this plan, so this kind collects no separate
> plan signature. Editing this file reopens its gate like any stamped artifact (stale
> hash → re-approve).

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
