# Behavior Spec — T-auth-rjoo8l: Refresh with rotation + authenticated API client
> Source: task card ACs + docs/features/0003-master-auth/tasks/T-auth-rjoo8l/snapshot-TSD.md
> One test at a time. B-1 = tracer bullet. Never write B-N+1 before B-N is GREEN.
> Fill a behavior's Given/When/Then JUST BEFORE you `lane red` it — `lane red` checks
> only the behavior it's about to prove, so later B-N may stay stubs until their turn.
> B-N below seed from the card's drivable ACs (behavior / e2e) — a starting point, not
> final. One AC may be several behaviors (split it); the Critic may surface more (add
> them). B-numbering is the Coordinator's, not fixed by AC count. Invariant /
> non-functional ACs are not RED→GREEN cycles — any are listed in their own section.

## B-1 (tracer bullet): AC-1 [behavior]: refresh rotates the token
- Given: an active user who has logged in (refresh cookie R1)
- When: `POST /api/auth/refresh` with cookie R1
- Then: 200 `{access_token, token_type: "bearer", expires_in: 900}`; the new access token gets 200 on `GET /api/tasks`; `set-cookie` holds a `refresh_token` that differs from R1; R1's row has `revoked_at` set and the user now has 2 `refresh_tokens` rows

## B-2: AC-2 [behavior] (+ AC-3, AC-5 asserted here): invalid refresh tokens are rejected and the cookie is cleared
- Given: a user who logged in (R1) and refreshed once (R2); an inactive user's refresh token
- When: refresh with R1 (already rotated); with no cookie; with a malformed token; with a wrong signature; with R2 under a clock 8 days ahead; with an access token in the cookie; with the inactive user's token. Plus the e2e: login → refresh → use the new access token on `/api/tasks` → old token rejected
- Then: each rejection is 401 `{"detail": "Invalid refresh token"}` with `set-cookie` clearing `refresh_token` (`Max-Age=0`, `Path=/api/auth`); the e2e flow holds end to end

