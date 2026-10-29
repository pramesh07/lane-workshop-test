---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-12"
# planned_behaviors — machine-read count of RED→GREEN cycles (B-N). Leave empty to let
# lane infer from B-N labels below; SET it when an AC becomes a regression guard so
# `lane next` knows the remaining count (frontmatter edits need no re-approval).
planned_behaviors: "5"
approved_sha256: "2c662bc23e812dee324aef1b25cfcfc19ab4c52bbfaa11d3c65c605d674e09fe"
---
## Exec Plan — Task T-change-password-zm4yrk
> Authored during planning, before any code. ★GATE where this kind signs the plan — run `lane` and read the step: at `approve-plan` a DEV/SA approves via `lane approve` BEFORE any code (lane writes the stamp). When `lane` says there is no plan gate on this kind, this document is drafted and never signed, and the approved spec is what bounds it. Resolve all ambiguities first either way.

**Will build:** (mapped to each AC)
- AC-6 (e2e) + AC-2 → `new_password` must be at least 8 characters and at most 72 UTF-8 bytes, or the request gets 422 and nothing is written. The check is one function in `app/schemas.py`, used by both `RegisterIn.password` and `ChangePasswordIn.new_password`, so registration's behavior and message don't change.
- AC-3 → a request where `new_password == current_password` (exact string match) gets 422 and nothing is written. A password that differs only in letter case is accepted.
- AC-4 → `current_password` must not be empty (it gets 400 today). A missing field, a non-string field and a non-JSON body still get 422, in the API's standard validation-error shape.
- AC-5 → the access token is checked **before** the body is read. Today FastAPI parses a body parameter before it resolves dependencies, so a non-JSON body with no token gets 422 (the reviewer found this on T-change-password-eymo2d). The other 401 cases (malformed header, expired token, refresh token used as bearer, inactive user) already hold through `get_current_user`, and this behavior's test locks them too.
- AC-1 → already true: T-change-password-eymo2d shipped the 400 branch. A guard test locks it (`lane red --regression`, which is valid here because the behavior is on the task base).
**Approach:**
- `app/schemas.py`: pull `RegisterIn`'s length check out into a shared `check_password_length(value)`. `ChangePasswordIn` gets `current_password: str = Field(min_length=1)`, a `new_password` validator that calls the shared check, and a model-level "must differ" check.
- `app/routers/auth.py`: the handler stops declaring the body as a parameter. A small async dependency first depends on `get_current_user`, so that resolves first and returns 401. Only then does it read the JSON and validate it with `ChangePasswordIn`. A JSON decode error or a validation error is raised as FastAPI's own `RequestValidationError`, so the 422 body keeps the standard shape (`loc` starts with `"body"`). The handler uses the same cached `get_current_user` result, so the token is decoded once. The rest of the handler (the 400 check and `crud.change_password`) is unchanged. OpenAPI still documents the request body through the route's `openapi_extra`, which takes the `ChangePasswordIn` schema.
**Boundaries & mocks:** real Postgres through `TestClient`. Clock: the expired-token case overrides the existing `get_now` port through `app.dependency_overrides`, as the 0003 tests do. Nothing else is faked.
**Behaviors (TDD order):** B-1 first (tracer bullet), then B-2, B-3 … ; include the `e2e` behavior
- B-1 (AC-6 e2e + AC-2): e2e: log in, wrong current password gets 400, a 7-character new password gets 422, the original password still logs in, and the original cookie still refreshes. Integration: 7 characters gets 422 and 8 gets 200; exactly 72 bytes gets 200 and 73 bytes gets 422; `"€" * 25` (25 characters, 75 bytes) gets 422; the hash is unchanged after each 422. Unit: the shared check accepts and rejects the same boundaries, and registration still gets 422 at 7 characters and at 73 bytes.
- B-2 (AC-3): new equal to current gets 422 and the hash is unchanged; a password that differs only in letter case gets 200.
- B-3 (AC-4): empty `current_password`, missing `current_password`, missing `new_password`, a non-string field and a non-JSON body each get 422 in the standard shape (`detail` is a list), and the hash is unchanged. It drives the empty-current rule; the other cases ride along.
- B-4 (AC-5): with no `Authorization` header, a non-JSON body gets 401 with `WWW-Authenticate: Bearer`, not 422. So does `{}`. A malformed header, an expired token (clock override), a refresh token used as bearer and an inactive user's token each get 401, and the hash is unchanged.
- Guard (AC-1, `lane red --regression`): a wrong current password gets 400 with the exact detail, the hash is unchanged, the original password logs in, and the pre-request cookie still refreshes (200).
**PR will contain:**
- `backend/app/schemas.py`, `backend/app/routers/auth.py`
- `backend/tests/T-change-password-zm4yrk/`: `test_reject_e2e.py` + `test_new_password_rules.py` (B-1), `test_must_differ.py` (B-2), `test_malformed_body.py` (B-3), `test_auth_first.py` (B-4), `test_wrong_current.py` (AC-1 guard)
**Open questions / ambiguities:** (MUST be resolved before execution)
- None blocking. Two notes:
  - "Differs" is an exact, case-sensitive string comparison, checked before the current password is verified. Sending the same value twice gets 422 even if it isn't the real current password, and nothing is written either way.
  - Reading the body by hand means FastAPI no longer infers the body schema for OpenAPI. `openapi_extra` restores the documentation. Behavior is unaffected.
**Path:** L (lean, default)
**Escalation signals hit (≥2 → R):** security (auth ordering and input validation on a credential change). That's 1 signal, so L.
**If overriding R→L:** n/a
- [ ] Refactor pass done (on green; tests unchanged) — before PR
