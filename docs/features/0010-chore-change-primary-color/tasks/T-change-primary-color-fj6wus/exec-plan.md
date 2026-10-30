---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-30"
approved_sha256: "147d3c3aea2a1e5a90f38e3723136fe6bce78949d7101a2388e79d7494cf40c4"
---
## Exec Plan — Task T-change-primary-color-fj6wus
> Derived verbatim from the approved CHORE.md (`## Execution Plan` section) — the
> human's ONE stamp on that document covers this plan, so this kind collects no separate
> plan signature. Editing this file reopens its gate like any stamped artifact (stale
> hash → re-approve).

## Execution Plan
> Approved BY this document's stamp: `lane start` copies this section verbatim into the
> worktree's exec-plan.md and carries your stamp onto it — no separate plan gate.

**Approach:** Update `--primary` in `index.css` to a purple hue (oklch hue ~295) that reads as a purple midpoint for non-gradient usages. In `button.tsx`, replace `bg-primary hover:bg-primary/80` in the default variant with Tailwind gradient utility classes (`bg-gradient-to-r from-violet-600 to-blue-500 hover:from-violet-700 hover:to-blue-600`). No new files needed.
**Steps:**
- `frontend/src/index.css` — change `--primary` from `oklch(0.623 0.214 259.815)` to `oklch(0.55 0.22 295)` (mid purple-blue for text/ring usages).
- `frontend/src/components/ui/button.tsx` — in the `default` variant string, replace `bg-primary hover:bg-primary/80` with `bg-gradient-to-r from-violet-600 to-blue-500 hover:from-violet-700 hover:to-blue-600`.
- Verify with `npm run build` (type-check) from `frontend/`.
