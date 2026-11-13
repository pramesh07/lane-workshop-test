---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-11-13"
approved_sha256: "8dc42ea4d4de2bdc757c24dd3f6e36d763645c031fe468879c6291cf97463a40"
---
## Task T-task-search-xm28ac — Search box on the board
**Parent:** story S-0011.02 · feature 0011 (docs/features/0011-master-task-search/ — its BRIEFING.md + PRD.md + TSD.md)
**Slice:** a debounced search input in the board header, wired through `api.ts` and `useTasks`, narrowing all four columns with a clear control and an empty-results state. Depends on the API task.
**Acceptance criteria:** (tag each `behavior`/`invariant`/`non-functional`/`e2e`; behavior ACs = observable outcome through an interface — NO "calls X / saves to table Y / uses lib Z")
- [ ] AC-1 [behavior]: The board header shows a keyboard-reachable input named "Search tasks"; typing a term shows only matching tasks in all four columns, with column counts reflecting the filtered tasks.
- [ ] AC-2 [behavior]: Typing quickly sends one request for the settled term, not one per keystroke.
- [ ] AC-3 [behavior]: When nothing matches, the message "No tasks match your search" is shown and announced to assistive technology.
- [ ] AC-4 [behavior]: A "Clear search" control, visible only while the input has text, empties the input and restores the full board.
- [ ] AC-5 [behavior]: Creating, editing, moving or deleting a task while a term is active keeps the filter applied.
- [ ] AC-6 [invariant]: Components never call `api.ts` or `fetch` directly; search state and requests go through `useTasks`.
- [ ] AC-7 [non-functional]: `npm run build` (type check) passes.
**End-to-end AC:** AC-8 [e2e] — a signed-in user types a word from a task description, sees only that task, clears the box, and sees all tasks again.
**Tests:** N/A — reason: integration  (no frontend test runner exists in dev tasks; verified by `npm run build` plus human review of the board. The API behavior it consumes is tested in T-task-search-ncpkm2.)
**Test scope:** none (Tests: N/A).
<!-- approval: written by `lane approve` as frontmatter (approved_by/at/sha256) after a human confirms — never hand-edit -->
**Done =** reviewable PR, `npm run build` passes, human review of the board against the PRD, links to chain. One PR per task (default).
