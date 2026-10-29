# Behavior Spec — T-registration-0cmw9y: Reject duplicate and invalid sign-ups
> Source: task card ACs + docs/features/0004-enhancement-registration/tasks/T-registration-0cmw9y/snapshot-TSD.md
> One test at a time. B-1 = tracer bullet. Never write B-N+1 before B-N is GREEN.
> Fill a behavior's Given/When/Then JUST BEFORE you `lane red` it — `lane red` checks
> only the behavior it's about to prove, so later B-N may stay stubs until their turn.
> B-N below seed from the card's drivable ACs (behavior / e2e) — a starting point, not
> final. One AC may be several behaviors (split it); the Critic may surface more (add
> them). B-numbering is the Coordinator's, not fixed by AC count. Invariant /
> non-functional ACs are not RED→GREEN cycles — any are listed in their own section.

## B-1 (tracer bullet): AC-1 [behavior]: Registering an email that already exists, ignoring case and surrounding whitespace (`Admin@Example.com ` vs stored `admin@example.com`), returns 409 `{detail: "An account with this email already exists"}`; the user count is unchanged and the existing user's password hash is unchanged. Applies to an inactive existing user too.
- Given: a user stored as `reg-0cmw9y-dup@example.com` (active in one case, inactive in the other)
- When: `POST /api/auth/register` with `{"email": "  Reg-0cmw9y-Dup@Example.COM  ", "password": "another-pass"}`
- Then: 409 `{"detail": "An account with this email already exists"}`; still exactly one user with that email (case-insensitive), and its `password_hash` is unchanged

## B-2: AC-2 [behavior]: Each invalid email returns 422 with nothing written: empty, no `@`, two `@`, empty local part, a domain with no `.`, a domain with an empty label (`a@b.`, `a@.b`), inner whitespace, longer than 320 characters.
- Given: the current user count
- When: registering each of: `""`, no `@`, two `@`, empty local part, a domain with no `.`, `a@b.`, `a@.b`, inner whitespace, 321 characters (valid password)
- Then: each returns 422 and the user count is unchanged; unit level: `normalise_email` accepts `a@b.co`, normalises `" Alice@Example.COM "` to `alice@example.com`, and raises `ValueError` for each invalid value

## B-3: AC-3 [behavior]: Password limits return 422 with nothing written: 7 characters rejected, 8 accepted; exactly 72 UTF-8 bytes accepted, 73 bytes rejected, including a multi-byte password under 72 characters but over 72 bytes.
- Given: a fresh, valid email for each password, and the current user count
- When: registering with passwords of 7 characters, 8 characters, 72 ASCII bytes, 73 ASCII bytes, and `"€" * 25` (75 bytes, 25 characters)
- Then: 7 characters, 73 bytes and the multi-byte case → 422 with the user count unchanged; 8 characters and 72 bytes → 201

## B-4: AC-5 [invariant, driven]: A duplicate that gets past the existence check and hits the database's unique constraint (a concurrent registration) returns 409, never a 500, and leaves exactly one user with that email.
- Given: a user already stored as `reg-0cmw9y-race@example.com`, and `crud.get_user_by_email` patched to return `None` (as if a concurrent request committed between the check and the write)
- When: registering `reg-0cmw9y-race@example.com`
- Then: 409 `{"detail": "An account with this email already exists"}`, and exactly one user with that email

## Invariants & non-functional ACs (NOT RED→GREEN cycles)
> Not standalone behaviors to drive. An invariant usually holds as a property of a
> behavior above (state which) or is locked by a guard test recorded off-ledger with
> `lane red --regression`. Non-functional ACs are validated out-of-band (load test, etc.).
- AC-5 [invariant]: concurrent duplicate → 409, one user. — coverage: driven as B-4 above (it returned 500 before the fix).
- AC-4 [behavior, guard]: a missing email or password, a non-string field, or a non-JSON body → 422. — coverage: `test_register_guards.py::test_malformed_body_is_422` recorded with `lane red --regression` (Pydantic already enforced it at the task base).
- AC-6 [e2e, guard]: register → 201; re-register with different case and padding → 409; login with the first password → 200. — coverage: `test_register_e2e.py::test_e2e_duplicate_keeps_the_first_account` recorded with `lane red --backfill`: written after B-1, whose existence check already makes it pass (it failed at the task base, so it is not a guard).

