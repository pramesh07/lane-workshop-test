---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-02"
# planned_behaviors — machine-read count of RED→GREEN cycles (B-N). Leave empty to let
# lane infer from B-N labels below; SET it when an AC becomes a regression guard so
# `lane next` knows the remaining count (frontmatter edits need no re-approval).
planned_behaviors: "1"
approved_sha256: "80b7eaa76ec4711401d4e98d58a754d6f7c53218d4a2ab5818efe43b1f6cfbe5"
---
## Exec Plan — Task T-auth-symnbg
> Authored during planning, before any code. ★GATE: DEV/SA approve via `lane approve` BEFORE any code (lane writes the stamp). Resolve all ambiguities first.

**Will build:** (mapped to each AC)
- AC-1, AC-2: attach the existing current-user dependency from `app/dependencies.py` (T-auth-cs6x3u) to the `/api/tasks` router itself. That covers all 7 routes, including `/export`, and any future ones. The dependency already handles every invalid-token case and returns the `WWW-Authenticate: Bearer` header.
- AC-3: the existing CSV export tests (`tests/T-csv-new-export-panxga/`) are updated to log in, through a shared `auth_headers` fixture in `tests/conftest.py` (it creates a user, sets the JWT secret and builds a Bearer header). Their assertions stay the same.
- AC-4: `/api/health` is left alone, and a test asserts it stays public.
- AC-5: an e2e flow over HTTP.

**Approach:** high-level only — NOT implementation prescription
- **Production change:** one line, applying the dependency at the router level. No route handler changes, so request and response shapes stay identical.
- **Why one behavior:** all of this comes from that single change. The invalid-token handling was built and tested in T-auth-cs6x3u. So the AC-2, AC-4 and AC-5 assertions would already pass at RED on their own, and they're asserted in the same RED test file as AC-1 instead of getting fake cycles.

**Boundaries & mocks:** (from TSD Boundaries) what's FAKED (network/external services, clock, randomness, filesystem) vs REAL. Each fake = an injected port. Boundaries non-empty ⇒ name the smoke AC that hits the real one in a realistic environment.
- **Clock:** faked only for the expired-token case, by overriding `get_now` with `app.dependency_overrides`. The override is cleared afterwards.
- **Smoke test:** the AC-5 e2e test uses the real clock, real login and real Postgres.

**Behaviors (TDD order):** B-1 first (tracer bullet), then B-2, B-3 … ; include the `e2e` behavior. One B-N per behavior that needs NEW code; invariants are asserted in the test of the B-N that creates them
- B-1 (AC-1, AC-2, AC-4, AC-5), in `tests/T-auth-symnbg/test_protected_tasks.py`:
  - Each of the 7 routes returns 401 `{"detail": "Not authenticated"}` with `WWW-Authenticate: Bearer` when there's no header.
  - `GET /api/tasks` returns 401 for each of these: a `Basic` scheme, a malformed token, an expired token (clock override at +16 min), a token signed with the wrong secret, a refresh token, and a token for an inactive user.
  - `/api/health` returns 200 without a token.
  - e2e: login, then create, list, move and delete a task with the token. `GET /api/tasks` without the token returns 401.
- The CSV-test update (AC-3) goes in the same RED commit. Those tests still pass at RED, because the token is simply ignored before protection exists. They're the "behaves exactly as before" guard, and they keep passing at GREEN.

**PR will contain:**
- `backend/app/routers/tasks.py`: the router-level dependency.
- `backend/tests/conftest.py`: the `auth_headers` fixture.
- `backend/tests/T-csv-new-export-panxga/test_export_csv.py`: sends the auth header.
- `backend/tests/T-auth-symnbg/test_protected_tasks.py`: the new tests.

**Open questions / ambiguities:** (MUST be resolved before execution)
- **Frontend breakage:** after this merges, the frontend gets 401 on every task call until T-auth-rjoo8l and T-auth-9qtrvk land. That's expected, as noted on the card.
- **lane and the edited CSV tests:** if `lane red` refuses because the edited CSV test file passes at RED, I'll split the change: commit the shared fixture and the CSV-test edit first as a plain test-only commit, then RED the new file on its own.

**Path:** L (lean, default)
**Escalation signals hit (≥2 → R):** security (access control) plus blast radius (all task routes). That's 2, which by the rule means R. I'm proposing L anyway: the production diff is one line, applying a dependency that already has its own tests, and every route is covered by explicit 401 tests.
**If overriding R→L:** risk acknowledged here. The SA co-signs the verification report.
- [ ] Refactor pass done (on green; tests unchanged) — before PR
