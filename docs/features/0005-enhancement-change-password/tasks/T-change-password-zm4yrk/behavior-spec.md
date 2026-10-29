# Behavior Spec — T-change-password-zm4yrk: Reject wrong, invalid, and unauthenticated password changes
> Source: task card ACs + docs/features/0005-enhancement-change-password/tasks/T-change-password-zm4yrk/snapshot-TSD.md
> One test at a time. B-1 = tracer bullet. Never write B-N+1 before B-N is GREEN.
> Fill a behavior's Given/When/Then JUST BEFORE you `lane red` it — `lane red` checks
> only the behavior it's about to prove, so later B-N may stay stubs until their turn.
> B-N below seed from the card's drivable ACs (behavior / e2e) — a starting point, not
> final. One AC may be several behaviors (split it); the Critic may surface more (add
> them). B-numbering is the Coordinator's, not fixed by AC count. Invariant /
> non-functional ACs are not RED→GREEN cycles — any are listed in their own section.

## B-1 (tracer bullet): AC-6 [e2e] + AC-2 [behavior]: the new-password length rule (shared with registration) rejects with 422 and writes nothing; a wrong current password is refused without touching the session.
- Given: a user logged in with `P0` (access token and refresh cookie)
- When: they change the password with a new one under 8 characters, over 72 UTF-8 bytes (including `"€" * 25`, which is 25 characters but 75 bytes), or with the wrong current password
- Then: each length violation gets 422 and the stored hash is unchanged. Exactly 8 characters gets 200, and exactly 72 bytes gets 200. The wrong current password gets 400, `P0` still logs in, and the original cookie still refreshes. Registration still rejects 7 characters and 73 bytes with 422. The shared check accepts and rejects the same boundaries.

## B-2: AC-3 [behavior]: a new password exactly equal to the current one gets 422; one that differs only in letter case is accepted.
- Given: a user signed in with `P0`
- When: they change the password with `new_password` equal to `P0`, or with `P0` upper-cased
- Then: the exact match gets 422 and the stored hash is unchanged; the case-only change gets 200 and logs in

## B-3: AC-4 [behavior]: an empty or missing `current_password`, a missing `new_password`, a non-string field, or a non-JSON body gets 422 with nothing written.
- Given: a user signed in with `P0`
- When: they send an empty `current_password`, omit `current_password`, omit `new_password`, send a non-string field, or send a body that isn't JSON
- Then: each gets 422 with the standard validation shape (`detail` is a list) and the stored hash is unchanged

## B-4: AC-5 [behavior]: authentication is checked before the body. No token, or any bad token, gets 401, even with an invalid body.
- Given: a user with password `P0`
- When: a change is sent with no `Authorization` header (with a valid body, with `{}`, and with a non-JSON body), with a malformed header, with an expired access token (clock moved 16 minutes on), with a refresh token as the bearer, or with an inactive user's access token
- Then: each gets 401 with `WWW-Authenticate: Bearer`, never 422, and the stored hash is unchanged

## B-5 (added at review): AC-4 + AC-5 [behavior], from the TSD Interfaces row: reading the body after authentication keeps the API's standard request contract.
- Given: a user signed in with `P0`
- When: they send invalid JSON, an empty body, a non-object JSON body, or a JSON payload with `Content-Type: text/plain`, and the same bytes are sent to `/api/auth/register`, the public route that uses the framework's own parsing; they also send a very deeply nested JSON body, and a valid body with unknown extra fields
- Then: each malformed body gets 422 with the same error `type` and `loc` as registration returns; the `text/plain` request doesn't change the password; the deeply nested body gets 422, not 500; the extra fields are ignored (200); the stored hash is unchanged on every 422. With no token the body is `{"detail": "Not authenticated"}`. OpenAPI documents the route's 422 response.

## Invariants & non-functional ACs (NOT RED→GREEN cycles)
- AC-1 [behavior]: wrong current password gets 400 and nothing changes. Coverage: `test_wrong_current.py`, a self-contained guard recorded with `lane red --regression` (it passes at the task base, since T-change-password-eymo2d shipped the branch).
