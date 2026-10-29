# Behavior Spec — T-auth-symnbg: Protect all task routes
> Source: task card ACs + docs/features/0003-master-auth/tasks/T-auth-symnbg/snapshot-TSD.md
> One test at a time. B-1 = tracer bullet. Never write B-N+1 before B-N is GREEN.
> Fill a behavior's Given/When/Then JUST BEFORE you `lane red` it — `lane red` checks
> only the behavior it's about to prove, so later B-N may stay stubs until their turn.
> B-N below seed from the card's drivable ACs (behavior / e2e) — a starting point, not
> final. One AC may be several behaviors (split it); the Critic may surface more (add
> them). B-numbering is the Coordinator's, not fixed by AC count. Invariant /
> non-functional ACs are not RED→GREEN cycles — any are listed in their own section.

## B-1 (tracer bullet): AC-1 [behavior] (+ AC-2, AC-4, AC-5 asserted here): task router requires a valid access token
- Given: an active user with a valid access token; an inactive user with a valid-looking token; one task created with the valid token
- When: each of the 7 `/api/tasks` routes is called with no Authorization header; `GET /api/tasks` is called with each invalid credential (Basic scheme, malformed, expired via clock override, wrong secret, refresh token, inactive user); `GET /api/health` without a header; and the full login → create → list → move → delete flow with the token
- Then: every unauthenticated or invalid call returns 401 `{"detail": "Not authenticated"}` with `WWW-Authenticate: Bearer`; health returns 200; the authenticated flow returns 201/200/200/204 as before, and list without a token returns 401

