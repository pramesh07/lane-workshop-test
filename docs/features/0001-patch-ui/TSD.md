> Lane-generated — extracted from SPEC.md at approval. View only; edit the TSD section in SPEC.md, not here.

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
