---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-05"
# planned_behaviors — machine-read count of RED→GREEN cycles (B-N). Leave empty to let
# lane infer from B-N labels below; SET it when an AC becomes a regression guard so
# `lane next` knows the remaining count (frontmatter edits need no re-approval).
planned_behaviors: "2"
approved_sha256: "ac0d82b37037e782a7dae978f89a1516c33fa12ebf7638d6fec5ffdb1a38d344"
---
## Exec Plan — Task T-registration-9x89n7
> Authored during planning, before any code. ★GATE where this kind signs the plan — run `lane` and read the step: at `approve-plan` a DEV/SA approves via `lane approve` BEFORE any code (lane writes the stamp). When `lane` says there is no plan gate on this kind, this document is drafted and never signed, and the approved spec is what bounds it. Resolve all ambiguities first either way.

**Will build:** (mapped to each AC)
- AC-1: `POST /api/auth/register` in `app/routers/auth.py`, public (the `/api/auth` router has no auth dependency), `status_code=201`, `response_model=TokenOut`. Body is a new `RegisterIn` schema in `app/schemas.py` (`email`, `password`; extra fields ignored). It hashes the password with `security.hash_password`, creates the user through the existing `crud.create_user`, and returns `_issue_tokens(...)`, the same helper login uses, so the body and cookie match login exactly.
- AC-2: the route normalises the email (trim, then lower-case) before writing, matching `seed.py`. `is_active` keeps the model's default of true.
- AC-3 (invariant): satisfied by construction (only `hash_password`'s output is stored, and the response is `TokenOut`, which has no user fields). It's asserted inside B-1's test, see below. No log call is added.
- AC-4: no new code. Login, refresh and logout already work for any active user with a bcrypt hash and a `refresh_tokens` row. Locked by a regression guard.
- AC-5 (e2e): register, then `/api/auth/me`, then create and list a task with the returned token. Same code as AC-1, asserted in B-1's test.
- Out of this task (T-registration-0cmw9y): the 409 duplicate check, the unique-constraint race, and the email-shape and password-length rules (422). Until then, register accepts any non-empty strings. That's a known gap on this branch, closed by card 2, which depends on this task.

**Approach:** high-level only — NOT implementation prescription
- Reuse, don't parallel: one `_issue_tokens` path for login and register, and one `crud.create_user` for seed and register. The router stays HTTP-only, and `crud.py` keeps the only commit.
- The email-normalising helper stays small and local for now. Card 2 owns the validation rules and may move normalising into the schema.

**Boundaries & mocks:** (from TSD Boundaries) what's FAKED (network/external services, clock, randomness, filesystem) vs REAL. Each fake = an injected port. Boundaries non-empty ⇒ name the smoke AC that hits the real one in a realistic environment.
- Clock: real (register doesn't take `get_now`; login doesn't either, and the token code defaults to the real time). Nothing is faked: real Postgres on 5435 and the real app through `TestClient`. **Smoke = AC-5 (B-1)**, which issues tokens with the real clock and uses them against `/me` and `/api/tasks`.
- `JWT_SECRET` is set per test with `monkeypatch`, as `conftest.auth_user` does. Test users use a task-unique email (`reg-9x89n7-…@example.com`), and a fixture deletes them (the DB cascades their `refresh_tokens`) plus any task the e2e created.

**Behaviors (TDD order):** B-1 first (tracer bullet), then B-2, B-3 … ; include the `e2e` behavior. One B-N per behavior that needs NEW code; invariants are asserted in the test of the B-N that creates them
- B-1 (AC-1, with AC-3 and AC-5 asserted here; tracer bullet): register `reg-9x89n7-a@example.com` / an 8+ character password returns 201 with `{access_token, token_type: "bearer", expires_in}` and a `set-cookie` of `refresh_token` carrying `HttpOnly`, `SameSite=lax`, `Path=/api/auth` and the refresh-lifetime `Max-Age`. Exactly one `users` row exists for the email, its hash isn't the plaintext and verifies against it, and there's one `refresh_tokens` row for that user. The response JSON has no `password`/`password_hash` key, and no captured log record (`caplog` at DEBUG) contains the password or hash. Then `GET /api/auth/me` with the token returns `{id, email}`, and `POST` then `GET /api/tasks` with it succeed. RED: the route doesn't exist (404).
- B-2 (AC-2): register ` Reg-9x89n7-B@Example.COM ` stores `reg-9x89n7-b@example.com`, the user is active, and `/me` returns the lower-cased email. RED: B-1's GREEN stores the email as sent; normalising lands here.
- Regression guard (AC-4, `lane red --regression`, off-ledger): register, then `POST /api/auth/login` with the same credentials in a different case → 200; refresh with the registration cookie → 200; logout with the rotated cookie → 204. This passes on arrival because it's all existing code, so it can't be a RED and is locked as a guard instead.

**PR will contain:**
- `backend/app/schemas.py` (`RegisterIn`) and `backend/app/routers/auth.py` (`register` route).
- Tests: `backend/tests/T-registration-9x89n7/test_register.py` (B-1, B-2) and `test_register_interop.py` (the AC-4 guard).

**Open questions / ambiguities:** (MUST be resolved before execution)
- None. Validation and duplicates are card 2's by the approved breakdown; the logging and 422-message decisions were settled at the TSD.

**Path:** L (lean, default)
**Escalation signals hit (≥2 → R):** security (a public endpoint that creates credentials). That's 1. Ambiguities 0, blast radius 2 files, no amendments, no prior failures. So the path is L.
**If overriding R→L:** n/a
- [ ] Refactor pass done (on green; tests unchanged) — before PR
