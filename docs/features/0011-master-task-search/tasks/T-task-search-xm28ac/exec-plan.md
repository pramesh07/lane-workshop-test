---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-11-13"
# planned_behaviors — machine-read count of RED→GREEN cycles (B-N). Leave empty to let
# lane infer from B-N labels below; SET it when an AC becomes a regression guard so
# `lane next` knows the remaining count (frontmatter edits need no re-approval).
planned_behaviors: ""
approved_sha256: "0e0df2468ebd214b865bcb72548455b0d1157cb5cffa4fa0e2b36a6955a56a9a"
---
## Exec Plan — Task T-task-search-xm28ac
> Authored during planning, before any code. ★GATE where this kind signs the plan — run `lane` and read the step: at `approve-plan` a DEV/SA approves via `lane approve` BEFORE any code (lane writes the stamp). When `lane` says there is no plan gate on this kind, this document is drafted and never signed, and the approved spec is what bounds it. Resolve all ambiguities first either way.

**Will build:** (mapped to each AC)
- AC-1: a labelled "Search tasks" input in the board header; the board and column counts show only the matching tasks.
- AC-2: typing is debounced (about 300 ms); one request for the settled, trimmed term.
- AC-3: a "No tasks match your search" message, announced to assistive technology, when a non-blank term matches nothing.
- AC-4: a "Clear search" button, shown only while the input has text, that empties it and restores the full board.
- AC-5: create, edit, move and delete keep the active term applied.
- AC-6: no component calls `api` or `fetch` for search; search state and requests live in `useTasks`.
- AC-7: `npm run build` passes.
- AC-8 [e2e]: verified by human review against the running app.
**Approach:** high-level only — NOT implementation prescription
- `api.ts` `listTasks` takes an optional term and sends it as the `q` parameter. `useTasks` owns the search text, the debounce and the refetch, and re-applies the term whenever it reloads after a mutation or a cancelled drag.
- A new feature component under `frontend/src/components/` renders the input and clear button; `board.tsx` places it in the header and shows the empty-results message (Constitution conventions 3, 4 and 5).
- The board must stay mounted while a search request is in flight, or the input would lose focus on every keystroke: only the first load shows the full-page loading state, and a failed search shows a toast and keeps the previous results instead of replacing the board with the error screen.
- The CSV export, backend and types are untouched.
**Boundaries & mocks:** (from the approved spec's Boundaries section) what's FAKED (network/external services, clock, randomness, filesystem) vs REAL. Each fake = an injected port. Boundaries non-empty ⇒ name the smoke AC that hits the real one in a realistic environment.
- No tests in this task (no frontend test runner in dev tasks). The backend API (merged in T-task-search-ncpkm2) and the browser timer are real. AC-8 is the smoke: a human drives the real board against the real backend.
**Behaviors (TDD order):** B-1 first (tracer bullet), then B-2, B-3 … ; include the `e2e` behavior
- N/A — `Tests: N/A`. Build order: `listTasks` term, then `useTasks` search state with debounce and reapply, then the search component, then board wiring and the empty state.
**PR will contain:**
- `frontend/src/lib/api.ts`, `frontend/src/hooks/use-tasks.ts`, `frontend/src/components/task-search.tsx` (new), `frontend/src/components/board.tsx`. No backend, type or e2e changes.
**Open questions / ambiguities:** (MUST be resolved before execution)
- None. Dragging stays enabled while a term is active (decided in PRD 0011). A drag inside a filtered column computes its position from the visible neighbours only, which is accepted per the briefing.
**Path:** L (lean, default) | R (rich)
L
**Escalation signals hit (≥2 → R):** ambiguities≥3 · blast-radius≥3 · security · amendments≥2 · prior-fail · self-flag
None.
**If overriding R→L:** risk acknowledged here + SA co-signs Verification.
N/A
- [ ] Refactor pass done (on green; tests unchanged) — before PR
