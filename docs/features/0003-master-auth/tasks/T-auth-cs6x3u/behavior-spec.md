# Behavior Spec — T-auth-cs6x3u: Log in and current-user endpoint
> Source: task card ACs + docs/features/0003-master-auth/tasks/T-auth-cs6x3u/snapshot-TSD.md
> One test at a time. B-1 = tracer bullet. Never write B-N+1 before B-N is GREEN.
> Fill a behavior's Given/When/Then JUST BEFORE you `lane red` it — `lane red` checks
> only the behavior it's about to prove, so later B-N may stay stubs until their turn.
> B-N below seed from the card's drivable ACs (behavior / e2e) — a starting point, not
> final. One AC may be several behaviors (split it); the Critic may surface more (add
> them). B-numbering is the Coordinator's, not fixed by AC count. Invariant /
> non-functional ACs are not RED→GREEN cycles — any are listed in their own section.

## B-1 (tracer bullet): AC-1 [behavior] (+ AC-3, AC-4 asserted here): login succeeds with body + refresh cookie
- Given: an active user `admin@example.com` / `s3cret-pass`, `JWT_SECRET` set
- When: `POST /api/auth/login` with those credentials; also with `ADMIN@Example.COM`; also with a body missing `password`
- Then: 200 `{access_token, token_type: "bearer", expires_in: 900}`; `set-cookie` has `refresh_token=`, `HttpOnly`, `SameSite=lax`, `Path=/api/auth`, `Max-Age=604800`; one `refresh_tokens` row for the user; mixed-case email also returns 200; missing field returns 422

## B-2: AC-2 [behavior] (+ AC-6 invariant): failed logins are indistinguishable
- Given: an active user and an inactive user
- When: login with a wrong password, an unknown email, the inactive user's correct credentials, and a 100-byte password
- Then: each returns 401 with the identical body `{"detail": "Invalid email or password"}`; no response text contains the password or its hash

## B-3: AC-5 [behavior]: access token claims and rejection (fixed clock)
- Given: a fixed `now`
- When: issuing an access token for a user id, then decoding it as `access` at `now`; decoding a token signed with another secret; decoding at `now + 16 min`; decoding a refresh token as `access`; issuing with an empty secret
- Then: claims hold `sub` = user id, `type` = `access`, `exp` = `now + 15 min`; the other decodes are rejected; issuing with an empty secret raises

## B-4: AC-7 [e2e]: login then current user over HTTP (smoke: real clock + Postgres)
- Given: the app starts with seed settings overridden and the `users` table empty
- When: `POST /api/auth/login` with the seed credentials, then `GET /api/auth/me` with `Authorization: Bearer <access_token>`; and `GET /api/auth/me` without a header
- Then: `me` returns 200 `{id, email}` for the seeded user; without a header it returns 401 `{"detail": "Not authenticated"}` with `WWW-Authenticate: Bearer`

## Invariants & non-functional ACs (NOT RED→GREEN cycles)
> Not standalone behaviors to drive. An invariant this task introduces is asserted in
> the test of the behavior above that creates it (state which), at that behavior's RED —
> alone it would pass at RED. `lane red --regression` is only for one that held before
> this task. Non-functional ACs are validated out-of-band (load test, etc.).
- AC-6 [invariant]: No auth response contains the password or its hash. — coverage: asserted in the B-2 test

