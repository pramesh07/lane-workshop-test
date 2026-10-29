---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-06"
# planned_behaviors — machine-read count of RED→GREEN cycles (B-N). Leave empty to let
# lane infer from B-N labels below; SET it when an AC becomes a regression guard so
# `lane next` knows the remaining count (frontmatter edits need no re-approval).
planned_behaviors: "4"
approved_sha256: "7ea30540febee1aebadb4c3a48cc4d4d56f0dae83d924b2fb3fcb07d5aa97b9a"
---
## Exec Plan — Task T-registration-0cmw9y
> Authored during planning, before any code. ★GATE where this kind signs the plan — run `lane` and read the step: at `approve-plan` a DEV/SA approves via `lane approve` BEFORE any code (lane writes the stamp). When `lane` says there is no plan gate on this kind, this document is drafted and never signed, and the approved spec is what bounds it. Resolve all ambiguities first either way.

**Will build:** (mapped to each AC)
- AC-1 → `/api/auth/register` checks for an existing user with the normalised email (any `is_active`) and returns 409 `{"detail": "An account with this email already exists"}` without writing.
- AC-6 → the same check, proven end to end over `TestClient`: register → re-register with different case and padding → 409 → login with the first password → 200.
- AC-2 → `RegisterIn.email` is normalised (trimmed, then lower-cased) and validated in the schema: 1–320 characters, no whitespace, exactly one `@`, a non-empty local part, a domain with at least one `.`, and no empty labels. Any failure → 422 before the handler runs, so nothing is written.
- AC-3 → `RegisterIn.password` is validated in the schema: at least 8 characters, at most 72 bytes UTF-8 encoded → 422 otherwise.
- AC-4 → already true today (Pydantic `str` fields: missing, non-string and non-JSON bodies → 422). Locked by a guard test (`lane red --regression`), not a RED→GREEN cycle.
- AC-5 → `crud.create_user` catches the unique-constraint `IntegrityError` on commit, rolls back, and raises a new `crud.EmailAlreadyRegistered`. The router maps that to the same 409. One user remains.
**Approach:**
- `app/schemas.py`: add `normalise_email(value: str) -> str` (pure; raises `ValueError` with a readable message) and a `password` length check, wired into `RegisterIn` with `field_validator`s. `LoginIn` is unchanged (login's behaviour isn't in scope).
- `app/crud.py`: `class EmailAlreadyRegistered(Exception)`; `create_user` wraps `db.commit()` in `try/except IntegrityError` → `db.rollback()` → raise `EmailAlreadyRegistered`. The commit stays in `crud.py` (CONSTITUTION Hard Rules), and the seed's check-first path is unaffected.
- `app/routers/auth.py` `register`: `crud.get_user_by_email` → 409 if found; otherwise `crud.create_user` inside `try/except crud.EmailAlreadyRegistered` → the same 409. The handler takes the already-normalised `details.email` (its own `.strip().lower()` moves into the schema).
**Boundaries & mocks:** real Postgres through `TestClient` (as in `T-registration-9x89n7`'s tests). The only fake is AC-5's race: `monkeypatch` makes `crud.get_user_by_email` return `None` for a row that already exists, so the write itself hits the database's unique constraint. The real constraint is hit, not a mocked one. The clock isn't involved in any of this task's behaviour.
-
**Behaviors (TDD order):** B-1 first (tracer bullet), then B-2, B-3 … ; include the `e2e` behavior
- B-1 (AC-1): existing user (seeded in the test as lower-case) → register `"  Mixed@Case…  "` → 409 with the exact detail; user count and the existing hash are unchanged; the same for an inactive existing user.
- B-2 (AC-6, e2e): register → 201; re-register with upper case and padding → 409; login with the first password → 200.
- B-3 (AC-2): each invalid email (empty, no `@`, two `@`, empty local part, no `.` in the domain, `a@b.`, `a@.b`, inner whitespace, 321 characters) → 422, user count unchanged; plus unit tests of `normalise_email` accepting `a@b.co` and normalising `" Alice@Example.COM "` → `alice@example.com`.
- B-4 (AC-3): password 7 characters → 422, 8 → 201; exactly 72 bytes → 201, 73 bytes → 422; multi-byte (`"€" * 25` = 75 bytes, 25 characters) → 422; nothing written on any 422.
- Guard (AC-4, `lane red --regression`): missing email, missing password, non-string field (`{"email": 1, ...}`), non-JSON body → 422.
- Guard (AC-5, `lane red --regression` if it already passes, else a RED→GREEN cycle): the simulated race → 409 and exactly one user. Expected to fail today with a 500, so it will most likely be a real cycle, and `planned_behaviors` will be bumped then.
**PR will contain:**
- `backend/app/schemas.py`, `backend/app/crud.py`, `backend/app/routers/auth.py`
- `backend/tests/T-registration-0cmw9y/test_register_rejects.py` (integration), `test_email_rules.py` (unit)
**Open questions / ambiguities:** (MUST be resolved before execution)
- None blocking. Two notes: (1) the 422 for a too-long email is decided after trimming (normalise, then measure), which matches TSD "the normalised email is 1–320 characters" and the QA track's decision 3b. (2) `LoginIn` keeps its own looser rules; tightening login is out of scope.
**Path:** L (lean, default)
**Escalation signals hit (≥2 → R):** security (auth input validation). That's 1 signal, so L.
**If overriding R→L:** n/a
- [ ] Refactor pass done (on green; tests unchanged) — before PR
