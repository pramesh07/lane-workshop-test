---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-05"
approved_sha256: "d0ce573a5bed1b294abf015e368dd8e784ddd3d075b244c8fda8a1eb6c089225"
---
## Verification — Task T-registration-9x89n7 — 2026-10-05
> Critic anchored to the frozen story snapshot (the external spec — `snapshot-TSD.md`), NOT to the code. ★GATE: owner confirms/dismisses every flag.

Reviewer: subagent Critic with fresh context (given only `snapshot-TSD.md`, `card.md`, and
`git diff register/flow...T-registration-9x89n7 -- backend/`), chosen by the stakeholder for this
task. It ran `uv run pytest tests/T-registration-9x89n7`: 3 passed. `lane review`'s full suite: 32 passed.

✅ **Conformant:** items matching spec
- AC-1: 201, body `{access_token, token_type: "bearer", expires_in}`, `refresh_token` cookie with `HttpOnly` / `SameSite=Lax` / `Path=/api/auth` / refresh `Max-Age`. The route reuses login's `_issue_tokens`, so attributes match login by construction. Proven by `test_register.py::test_register_creates_user_and_signs_in`.
- AC-2: email stored trimmed and lower-cased, user active. Proven by `test_register.py::test_register_normalises_email`.
- AC-3: the stored hash isn't the plaintext and verifies against it; no `password` or hash in the response; no log record at DEBUG contains the password or hash. Proven by `test_register_creates_user_and_signs_in`.
- AC-4: login 200, refresh 200, logout 204 for a registered account. Proven by `test_register_interop.py::test_registered_account_works_with_login_refresh_logout`. It's a back-fill (written after the code it covers; lane refused it as a regression guard because `/register` doesn't exist at the task base).
- AC-5 (e2e): register, then `/me` returns `{id, email}`, then `POST` and `GET /api/tasks` succeed. Proven by `test_register_creates_user_and_signs_in`.
- Conventions: `RegisterIn` lives in `schemas.py`; persistence goes through `crud.create_user`; hashing through `security.hash_password`; config only via `Settings`; the router is HTTP-only.

⚠️ **Divergent:** deviation + severity (shallow/deep)
- **F-1 (shallow, medium confidence)** `backend/app/routers/auth.py` `register`: the user row and the refresh-token row are committed in two separate transactions (`crud.create_user`, then `_issue_tokens`). If token issue fails after the user commit, an account exists with no session; the user would see an error, and a retry would be a duplicate (409 once T-registration-0cmw9y lands). Login has no equivalent first write. Options: accept (the retry path is "log in", which works), or make user + first refresh token one commit in `crud.py`. Decision for the owner.
- **F-2 (shallow, low confidence)** `register` doesn't take the `get_now` dependency and issues tokens on the wall clock. This is identical to `login`, which the snapshot points to ("injected as in TSD 0003"). No expiry logic is new in this task.
- **F-3 (shallow test gap, high confidence)** AC-3's "no registration log event is emitted" is only proven indirectly. The test asserts that no log record contains the password or hash, not that no registration-related record exists at all. Today the route has no logging call.

🚨 **Suspected hallucination:** flag for human (false positives expected — do NOT reject PR on this alone)
- None. Every API the diff uses exists (`_issue_tokens`, `crud.create_user`, `hash_password`, `settings.*`).

❌ **Missing:** acceptance criteria not addressed
- None in this card's scope.
- Deferred by the approved card to T-registration-0cmw9y (not missing here): the 409 duplicate check (including the unique-constraint race, which is currently a 500), all 422 validation (`RegisterIn` has no constraints yet), the normaliser/validator unit tests, and the missing-field and non-JSON 422 tests.

**TDD cycle log:**
| Behavior | RED ✅ | GREEN ✅ | Test = behavior not impl | Public interface only | Mocks @ boundary only |
|----------|--------|---------|--------------------------|----------------------|----------------------|
| B-1: register → 201 + tokens + cookie; hash-only storage; e2e `/me` + tasks | ✅ `ebec039` (404, route absent) | ✅ `7b7e516` | ✅ | ✅ HTTP via TestClient; DB read only for spec'd state | ✅ no mocks (only `jwt_secret` config set) |
| B-2: email trimmed + lower-cased | ✅ `1bd7d3a` (stored as sent) | ✅ `297ea74` | ✅ | ✅ | ✅ no mocks |
| AC-4 interop (back-fill, non-ledger) | n/a, `5d72f3f` | n/a | ✅ | ✅ | ✅ no mocks |

Hermeticity notes from the Critic (low risk): tests commit real rows to the shared DB and clean up by the `reg-9x89n7-` email prefix (case-insensitive) and task-title prefix; not safe under parallel (xdist) runs; `test_register_normalises_email` uses `.one()` across the prefix, which is fine serially. `lane verify`'s fresh-worktree replay needs Postgres on 5435 (`replay_env` is empty in `lane.config`).

**Critic checklist:** (checkboxes — `done` only enforces checkboxes; resolve each)
- [x] Mocks only at boundaries — no asserts on internal collaborators / call-counts (no mocks at all)
- [x] Each AC verified per its tag (behavior→interface · invariant→property · non-functional→harness). AC-3 is an invariant checked on one example; see F-3.
- [x] Boundary contract asserted richly (args/content), not bare "was called". Cookie attributes, `Max-Age` and `expires_in` values are asserted; `Secure` (off by default) isn't.
- [x] ≥1 `e2e` AC present and GREEN (reachable through the running system): AC-5.
- [x] Boundaries non-empty ⇒ a smoke AC exists (real boundary, staging). The boundary is the clock; AC-5 issues tokens on the real clock and uses them against `/me` and `/api/tasks`, as the approved plan names. The Critic noted that no test injects a controlled clock (F-2); none is needed for this task's behaviour.

**Human verdict:** each item confirmed/dismissed (Path R: + SA) — the lane approve stamp records who signed
- F-1:
- F-2:
- F-3:

**Outcome:** clean → merge | divergence → Amendment (.lane/templates/AMENDMENT.md) → re-spec → re-run
