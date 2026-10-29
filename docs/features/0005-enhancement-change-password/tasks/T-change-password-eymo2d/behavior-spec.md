# Behavior Spec — T-change-password-eymo2d: Change the password and sign out other sessions
> Source: task card ACs + docs/features/0005-enhancement-change-password/tasks/T-change-password-eymo2d/snapshot-TSD.md
> One test at a time. B-1 = tracer bullet. Never write B-N+1 before B-N is GREEN.
> Fill a behavior's Given/When/Then JUST BEFORE you `lane red` it — `lane red` checks
> only the behavior it's about to prove, so later B-N may stay stubs until their turn.
> B-N below seed from the card's drivable ACs (behavior / e2e) — a starting point, not
> final. One AC may be several behaviors (split it); the Critic may surface more (add
> them). B-numbering is the Coordinator's, not fixed by AC count. Invariant /
> non-functional ACs are not RED→GREEN cycles — any are listed in their own section.

## B-1 (tracer bullet): AC-1 + AC-2 [behavior]: a logged-in user changes their password → 200 `TokenOut` + login-style refresh cookie; the new password logs in, the old one doesn't; the new access token works on `/api/auth/me` and `/api/tasks`.
- Given: an active user logged in with password `P0` (access token + refresh cookie)
- When: they `POST /api/auth/change-password` with `{current_password: P0, new_password: P1}` and their bearer token
- Then: 200 with exactly `{access_token, token_type: "bearer", expires_in}`; `set-cookie` is `refresh_token` with `HttpOnly`, `Path=/api/auth`, `SameSite=Lax`, refresh-lifetime `Max-Age`; login with `P1` → 200, with `P0` → 401; `GET /api/auth/me` with the new token → the same user id; `GET /api/tasks` → 200; the stored hash verifies `P1`, isn't `P1`, and differs from the old hash; the body carries no password or hash

## B-2: AC-7 [e2e]: a password change from one browser signs out another browser of the same user, while the changing browser stays signed in.
- Given: one user logged in with `P0` in two separate cookie jars (browser 1 and browser 2)
- When: browser 1 changes the password to `P1`
- Then: browser 2's `POST /api/auth/refresh` → 401; browser 1's refresh (with the cookie from the change) → 200; login with `P1` → 200, with `P0` → 401; `POST /api/tasks` then `GET /api/tasks` with browser 1's new access token succeed and list the created task

## B-3: AC-5 [invariant → driven]: the success writes are all-or-nothing.
- Given: user A logged in with `P0` (refresh cookie C_A) and user B logged in (refresh cookie C_B, token id J_B); the next refresh token issued is forced to reuse id J_B, so its insert violates the primary key
- When: A changes the password to `P1`
- Then: the request fails (500); login with `P0` → 200 and with `P1` → 401; refreshing with C_A → 200 and with C_B → 200 (no session was revoked)

## Invariants & non-functional ACs (NOT RED→GREEN cycles)
> Not standalone behaviors to drive. An invariant usually holds as a property of a
> behavior above (state which) or is locked by a guard test recorded off-ledger with
> `lane red --regression`. Non-functional ACs are validated out-of-band (load test, etc.).
- AC-3 [behavior]: every prior refresh token of the caller revoked, other users untouched — coverage: `test_change_password_sessions.py`, recorded as a back-fill (lane refused `--regression` because the behavior is introduced by this task; B-2 drove the revocation itself).
- AC-4 [invariant]: hash only, never the plaintext, no password keys in the body, no log lines — coverage: asserted inside B-1.
- AC-5 [invariant]: all-or-nothing writes — coverage: driven as B-3.
- AC-6 [behavior]: a seeded user's changed password survives a re-seed — coverage: `test_change_password_seed.py`, recorded as a back-fill (introduced by this task's endpoint; the seed itself already skips existing users).
