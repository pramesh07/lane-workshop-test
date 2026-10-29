---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-09-17"
approved_sha256: "fc785d6f47ed45ee3d33b6fb306590ae42bf07535f74789ad9ccb26c7990930a"
---
## Exec Plan — Task T-ui-xc3p80
> Derived verbatim from this patch's approved SPEC.md (`## Execution Plan` section) —
> the human's ONE spec stamp covers this plan (two-stamp ceremony, patch kind). Editing
> this file reopens its gate like any stamped artifact (stale hash → re-approve).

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
