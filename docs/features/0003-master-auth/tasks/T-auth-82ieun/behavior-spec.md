# Behavior Spec — T-auth-82ieun: Log out
> Source: task card ACs + docs/features/0003-master-auth/tasks/T-auth-82ieun/snapshot-TSD.md
> One test at a time. B-1 = tracer bullet. Never write B-N+1 before B-N is GREEN.
> Fill a behavior's Given/When/Then JUST BEFORE you `lane red` it — `lane red` checks
> only the behavior it's about to prove, so later B-N may stay stubs until their turn.
> B-N below seed from the card's drivable ACs (behavior / e2e) — a starting point, not
> final. One AC may be several behaviors (split it); the Critic may surface more (add
> them). B-numbering is the Coordinator's, not fixed by AC count. Invariant /
> non-functional ACs are not RED→GREEN cycles — any are listed in their own section.

## B-1 (tracer bullet): AC-1 [behavior] (+ AC-4 asserted here): logout revokes the session
- Given: a user who has logged in (refresh cookie R1)
- When: `POST /api/auth/logout` with R1; then `POST /api/auth/refresh` with R1
- Then: logout returns 204 with `set-cookie` clearing `refresh_token` (`Max-Age=0`, `Path=/api/auth`); R1's row has `revoked_at` set; the refresh returns 401

## B-2: AC-2 [behavior]: logout is idempotent and never fails
- Given: a user who has logged in (R1)
- When: logout with no cookie; logout with `not-a-jwt`; logout with R1 twice
- Then: every call returns 204 and clears the cookie

