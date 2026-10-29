---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-02"
# planned_behaviors — machine-read count of RED→GREEN cycles (B-N). Leave empty to let
# lane infer from B-N labels below; SET it when an AC becomes a regression guard so
# `lane next` knows the remaining count (frontmatter edits need no re-approval).
planned_behaviors: "4"
approved_sha256: "593adf01a0284d69e9f355e93c0dc491eed694b4853e2d3a85be347dc09003a4"
---
## Exec Plan — Task T-auth-h4t16t
> Authored during planning, before any code. ★GATE: DEV/SA approve via `lane approve` BEFORE any code (lane writes the stamp). Resolve all ambiguities first.

**Will build:** (mapped to each AC)
- AC-1: password hashing helpers (hash + verify). One-way, salted, adaptive, using the bcrypt library chosen in the PRD.
- AC-2 / AC-3 / AC-4: a `User` ORM model (`users` table, matching the TSD columns). Two data-access functions in `crud.py`: look up a user by email (case-insensitive) and create a user. A seed function that takes an email and password, creates the user only if absent, and logs a warning and skips if either value is empty.
- AC-5: new `Settings` fields: `jwt_secret`, `jwt_algorithm` (HS256), `access_token_expire_minutes` (15), `refresh_token_expire_days` (7), `seed_user_email`, `seed_user_password`, `refresh_cookie_secure` (false). Placeholders go in `backend/.env.example`, and the variables are passed through in `docker-compose.yml`. A `UserOut {id, email}` schema goes in `schemas.py`.
- AC-6: startup runs table creation and then the seed, through an app lifespan hook so tests can trigger it.

**Approach:** high-level only — NOT implementation prescription
- **Seed logic:** it lives in its own small module, which gets its database session and values passed in. Persistence goes only through `crud.py`, which does the commit (CONSTITUTION conventions 1 and 2, plus the Hard Rule).
- **Startup:** startup reads the seed values from `settings` when it runs, not when the module is imported. That way tests can override them with monkeypatch, as the TSD requires.
- **Email normalization:** emails are lowercased and trimmed before both lookup and insert.

**Boundaries & mocks:** (from TSD Boundaries) what's FAKED (network/external services, clock, randomness, filesystem) vs REAL. Each fake = an injected port. Boundaries non-empty ⇒ name the smoke AC that hits the real one in a realistic environment.
- TSD Boundaries: none. The tests use real Postgres (the same database as the existing suite, port 5435) and the real hashing. Nothing is faked.
- Each test's fixture empties the `users` table first, the same way the existing CSV tests empty `tasks`.

**Behaviors (TDD order):** B-1 first (tracer bullet), then B-2, B-3 … ; include the `e2e` behavior. One B-N per behavior that needs NEW code; invariants are asserted in the test of the B-N that creates them
- B-1 (AC-2, plus the AC-1 invariant): seeding an empty table creates one active user with the lowercased email, and the stored hash isn't the plaintext but verifies against it and rejects a wrong password.
- B-2 (AC-3): seeding a second time leaves one user and the hash unchanged.
- B-3 (AC-4): with the email or the password empty, seeding creates nothing and doesn't raise.
- B-4 (AC-6, e2e): entering the app's lifespan (TestClient context) with seed settings overridden and an empty table leaves the seeded user in the database. The login-level e2e from the TSD is proven in T-auth-cs6x3u, because login doesn't exist yet.

**PR will contain:**
- New backend files:
  - `backend/app/security.py`: password hashing.
  - `backend/app/seed.py`: the seed step.
- Edited backend files:
  - `backend/app/models.py`: adds `User`.
  - `backend/app/crud.py`: user lookup and create.
  - `backend/app/schemas.py`: `UserOut`.
  - `backend/app/config.py`: the new settings.
  - `backend/app/main.py`: the lifespan with table creation and the seed.
- Config and dependencies:
  - `backend/pyproject.toml` and `uv.lock`: add `bcrypt`.
  - `backend/.env.example` and `docker-compose.yml`: the new variables.
- Tests: `backend/tests/T-auth-h4t16t/test_seed.py`.

**Open questions / ambiguities:** (MUST be resolved before execution)
- **Empty `JWT_SECRET`:** it defaults to empty in this task, because nothing signs tokens yet. Proposal: T-auth-cs6x3u makes token issue refuse an empty secret, and the test setup there sets one. Raise an objection now if startup should fail hard instead.
- **Moving table creation into the lifespan:** the module-level `create_all` moves into the lifespan hook. The existing CSV tests use `TestClient(app)` without a `with`, so the lifespan doesn't run for them. They rely on the tables already existing in the dev database, which they do today. Behavior is unchanged.

**Path:** L (lean, default)
**Escalation signals hit (≥2 → R):** security (password storage). That's 1, so the path is L.
**If overriding R→L:** n/a
- [ ] Refactor pass done (on green; tests unchanged) — before PR
