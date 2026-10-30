---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-30"
approved_sha256: "2514067d17cc2f8472e9af43291f82500abb05d5986f68d4408a2a4b3dac39f4"
---
# Plan 0010 — Change primary color to purple-blue gradient

> In short: this one document is the whole plan for a small chore — the request, what was
> read, the plan, and what is skipped. One approval stamp covers it all. There is no TDD
> ledger and no review stamp; the work is plain commits, and `lane done` runs the suite.

**Issue:** "lane use 0010 i want to change the primary color to purple blue gradient"
**Explored:** `frontend/src/index.css` (CSS variable definitions — `--primary: oklch(0.623 0.214 259.815)` is the current blue primary; `@theme inline` block maps `--color-primary` to it); `frontend/src/components/ui/button.tsx` (default variant uses `bg-primary text-primary-foreground hover:bg-primary/80`; link variant uses `text-primary`).
**Behavior:**
- Primary buttons display a left-to-right purple-to-blue gradient instead of a solid blue.
- Hover on primary buttons deepens the gradient (darker stops).
- All other usages of `--primary` (focus rings, link text, input outlines) shift to a midpoint purple-blue hue.
**Must NOT change:** Secondary, outline, ghost, and destructive button variants; all non-button uses of `--secondary`, `--ring`, `--border`, and other color variables; the Tailwind/shadcn theme structure.

## Execution Plan
> Approved BY this document's stamp: `lane start` copies this section verbatim into the
> worktree's exec-plan.md and carries your stamp onto it — no separate plan gate.

**Approach:** Update `--primary` in `index.css` to a purple hue (oklch hue ~295) that reads as a purple midpoint for non-gradient usages. In `button.tsx`, replace `bg-primary hover:bg-primary/80` in the default variant with Tailwind gradient utility classes (`bg-gradient-to-r from-violet-600 to-blue-500 hover:from-violet-700 hover:to-blue-600`). No new files needed.
**Steps:**
- `frontend/src/index.css` — change `--primary` from `oklch(0.623 0.214 259.815)` to `oklch(0.55 0.22 295)` (mid purple-blue for text/ring usages).
- `frontend/src/components/ui/button.tsx` — in the `default` variant string, replace `bg-primary hover:bg-primary/80` with `bg-gradient-to-r from-violet-600 to-blue-500 hover:from-violet-700 hover:to-blue-600`.
- Verify with `npm run build` (type-check) from `frontend/`.

## Skipped
> Every ceremony this work does not do, and why. You sign these with the plan.
- product spec: the request is a one-sentence cosmetic change with no user-facing feature impact beyond appearance; no PRD needed.
- technical spec: the two-file diff is fully described in the Execution Plan; no architecture decision required.
- tests: no ledger on this kind — `npm run build` type-checks the frontend; visual correctness is verified by human review of the diff and the running app.
- review stamp: none on this kind — the change is isolated to CSS variables and a single Tailwind class string; no logic, no data path, no API contract affected.
