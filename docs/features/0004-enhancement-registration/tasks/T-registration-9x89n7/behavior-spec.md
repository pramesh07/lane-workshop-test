# Behavior Spec — T-registration-9x89n7: Register a new account (signed in on success)
> Source: task card ACs + docs/features/0004-enhancement-registration/tasks/T-registration-9x89n7/snapshot-TSD.md
> One test at a time. B-1 = tracer bullet. Never write B-N+1 before B-N is GREEN.
> Fill a behavior's Given/When/Then JUST BEFORE you `lane red` it — `lane red` checks
> only the behavior it's about to prove, so later B-N may stay stubs until their turn.
> B-N below seed from the card's drivable ACs (behavior / e2e) — a starting point, not
> final. One AC may be several behaviors (split it); the Critic may surface more (add
> them). B-numbering is the Coordinator's, not fixed by AC count. Invariant /
> non-functional ACs are not RED→GREEN cycles — any are listed in their own section.

## B-1 (tracer bullet): AC-1 [behavior]: `POST /api/auth/register` with a new email and an 8+ character password returns 201 with `{access_token, token_type: "bearer", expires_in}` and sets the `refresh_token` cookie with the same attributes as login (`HttpOnly`, `SameSite=Lax`, `Path=/api/auth`, refresh-lifetime `Max-Age`).
- Given: no user with email `reg-9x89n7-a@example.com` exists, and a JWT secret is configured
- When: a client sends `POST /api/auth/register` with `{email: "reg-9x89n7-a@example.com", password: "s3cret-pass"}`
- Then: 201 with exactly `{access_token, token_type: "bearer", expires_in: 900}`; `set-cookie` sets `refresh_token` with `HttpOnly`, `SameSite=lax`, `Path=/api/auth` and the 7-day `Max-Age`; exactly one `users` row exists for the email, active, whose hash isn't the plaintext and verifies against it; one `refresh_tokens` row exists for that user; no `password`/`password_hash` key in the response and no captured log record contains the password or hash (AC-3); and with the returned access token, `GET /api/auth/me` returns `{id, email}` for the new user, and `POST /api/tasks` then `GET /api/tasks` succeed and list the created task (AC-5 e2e)

## B-2: AC-2 [behavior]: The registered email is stored trimmed and lower-cased (` Alice@Example.COM ` → `alice@example.com`), and the user is active.
- Given: no user with email `reg-9x89n7-b@example.com` exists
- When: a client registers with email ` Reg-9x89n7-B@Example.COM ` (padded, mixed case)
- Then: 201; the stored user's email is `reg-9x89n7-b@example.com` and the user is active; `GET /api/auth/me` with the returned token reports `reg-9x89n7-b@example.com`

## B-3: AC-4 [behavior]: The new account interoperates with existing auth: `POST /api/auth/login` with the registered credentials → 200; refresh with the cookie issued at registration → 200; logout with it → 204.
- Given:
- When:
- Then:

## Invariants & non-functional ACs (NOT RED→GREEN cycles)
> Not standalone behaviors to drive. An invariant usually holds as a property of a
> behavior above (state which) or is locked by a guard test recorded off-ledger with
> `lane red --regression`. Non-functional ACs are validated out-of-band (load test, etc.).
- AC-3 [invariant]: The stored password is a hash that verifies against the plaintext and isn't the plaintext; the response body has no `password` or `password_hash` key. No log line carries the password or hash, and no registration log event is emitted (PRD decision). — coverage:

