---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-29"
approved_sha256: "93d4088e0fd6a6f20ff5b277e7e80c628548e12d5c1f01b5291fabf71e0de75d"
---
# Plan 0008 — Change primary button color
> The ONE document of this kind of work: the issue in the words it arrived in, what was
> explored in the code before planning, the plan, and what this work SKIPS. One `lane approve`
> stamp covers all of it — plan and skips together — and this kind's one task is created with
> it. This kind runs no TDD ledger and takes no review stamp: the task is plain commits, and
> `lane done` runs the suite when test_cmd is set. Outgrown one document? Say so when you hand
> the gate over; the human decides at the stamp, and the heavier work starts as its own feature.

**Issue:** Change the primary button color
**Explored:** `frontend/src/index.css` (`--primary`/`--primary-foreground` in `:root`); `frontend/src/components/ui/button.tsx` (default variant reads `bg-primary`); default-variant call sites in `board.tsx`, `task-dialog.tsx`, `change-password-dialog.tsx`, `login-form.tsx`
**Behavior:** Default-variant buttons show blue (`oklch(0.623 0.214 259.815)`) instead of near-black
**Must NOT change:** outline, ghost, link, secondary, destructive variants; no component logic or backend changes

## Execution Plan
> Approved BY this document's stamp: `lane start` copies this section verbatim into the
> worktree's exec-plan.md and carries your stamp onto it — no separate plan gate.

**Approach:** Update the two `--primary` CSS variables in `frontend/src/index.css`. No component code changes — the button component already reads `bg-primary` from the CSS token.
**Steps:**
- `frontend/src/index.css` line 14 — change `--primary` from `oklch(0.205 0 0)` to `oklch(0.623 0.214 259.815)` (blue)
- `frontend/src/index.css` line 15 — change `--primary-foreground` from `oklch(0.985 0 0)` to `oklch(1 0 0)` (white, for contrast on blue)

## Skipped
> Every ceremony this work does not do, and why. You sign these with the plan.
- product spec: the Issue line is a complete one-sentence request; no scope ambiguity
- technical spec: the Behavior line is sufficient — one CSS variable change, no API surface or component logic involved
- tests: no ledger on this kind — `npm run build` type-check catches syntax errors; human reads the diff for the visual change
- review stamp: none on this kind — a two-line CSS value change with no logic is safe to land without a Critic
