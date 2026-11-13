---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-11-13"
# planned_behaviors — machine-read count of RED→GREEN cycles (B-N). Leave empty to let
# lane infer from B-N labels below; SET it when an AC becomes a regression guard so
# `lane next` knows the remaining count (frontmatter edits need no re-approval).
planned_behaviors: "4"
approved_sha256: "e5dd52cbbe11d7d59c4fbc1d1010d3f5b6cb97afbe196e20c2a74c496f9d4c93"
---
## Exec Plan — Task T-task-search-ncpkm2
> Authored during planning, before any code. ★GATE where this kind signs the plan — run `lane` and read the step: at `approve-plan` a DEV/SA approves via `lane approve` BEFORE any code (lane writes the stamp). When `lane` says there is no plan gate on this kind, this document is drafted and never signed, and the approved spec is what bounds it. Resolve all ambiguities first either way.

**Will build:** (mapped to each AC)
- AC-1: `GET /api/tasks` accepts an optional `q`; a task is returned when its title or description contains the trimmed term, ignoring case.
- AC-2: absent, empty or whitespace-only `q` gives the unchanged full list; no match gives `200` and `[]`.
- AC-3: `%`, `_` and `\` in `q` match only themselves; surrounding whitespace is ignored.
- AC-4: `q` longer than 200 characters gives `422`; quote and semicolon input gives `200`.
- AC-5: filtered results keep the existing ordering and response shape.
- AC-6: the route stays behind the existing auth dependency (`401` without a token).
- AC-7 (e2e): covered by the same HTTP-level tests, which run through the real app against the real database.
**Approach:** high-level only — NOT implementation prescription
- The route takes the optional validated `q` and hands it to the data-access layer (`crud.py`), which builds the filtered, same-ordered list. The route builds no query itself (Constitution convention 1). No schema, model or response-shape change.
- The CSV export route is left alone and ignores search.
**Boundaries & mocks:** (from the approved spec's Boundaries section) what's FAKED (network/external services, clock, randomness, filesystem) vs REAL. Each fake = an injected port. Boundaries non-empty ⇒ name the smoke AC that hits the real one in a realistic environment.
- Nothing is faked. The Postgres database on port 5435 is REAL in every test, through FastAPI `TestClient` (AC-7 is the smoke that hits it end to end). No clock, randomness or filesystem involved.
**Behaviors (TDD order):** B-1 first (tracer bullet), then B-2, B-3 … ; include the `e2e` behavior
- B-1 title-only and description-only matches, case-insensitive substring (AC-1, AC-7 — HTTP-level through the real app and database)
- B-2 blank, whitespace-only and absent `q` give the full list; no match gives `[]` (AC-2)
- B-3 `%`, `_`, `\` literal; padded `q` trimmed (AC-3)
- B-4 over-length `q` gives `422`; quote and semicolon input gives `200` (AC-4)
- B-5 ordering and shape match the unfiltered list (AC-5)
- AC-6 is an off-ledger regression guard (`lane red --regression`).
**PR will contain:**
- `backend/app/routers/tasks.py` (optional `q` on the list route), `backend/app/crud.py` (filtered listing), and `backend/tests/T-task-search-ncpkm2/` tests. No other files.
**Open questions / ambiguities:** (MUST be resolved before execution)
- None. Whitespace trimming, literal wildcards and the 200 limit were decided in PRD 0011.
**Path:** L (lean, default) | R (rich)
L
**Escalation signals hit (≥2 → R):** ambiguities≥3 · blast-radius≥3 · security · amendments≥2 · prior-fail · self-flag
None. User input reaches the query, so the bound-parameter requirement is covered by B-4's quote and semicolon test; one signal at most.
**If overriding R→L:** risk acknowledged here + SA co-signs Verification.
N/A
- [ ] Refactor pass done (on green; tests unchanged) — before PR
