---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-12"
approved_sha256: "982ecabe933a6f5b99e7d95407bc99cd8a924d08fdf0130db62c4e90913dfcfb"
---
## Verification — Task T-change-password-eymo2d — 2026-10-12
> Critic anchored to the frozen story snapshot (the external spec — `snapshot-TSD.md`), NOT to the code. ★GATE: owner confirms/dismisses every flag.
> Reviewer: a fresh-context subagent given only `snapshot-TSD.md`, `card.md`, and `git diff qa-cypress-flow...T-change-password-eymo2d -- backend`. Its gaps were then closed with one back-fill test file (`test_change_password_state.py`).

✅ **Conformant:** items matching spec
- `POST /api/auth/change-password` sits behind the existing access-token dependency (`routers/auth.py`). The route and the dependency share one DB session, so the caller row is the one committed.
- 200 returns `TokenOut` and the refresh cookie through `_token_response`, the same helper login, register, and refresh now use (HttpOnly, SameSite=Lax, Path=/api/auth, refresh-lifetime Max-Age, Secure from `settings.refresh_cookie_secure`). Splitting `_issue_tokens` changes no behavior, and the full suite stays green.
- All-or-nothing write: `crud.change_password` sets the hash, revokes only the caller's rows with `revoked_at IS NULL` (using the injected clock), inserts the new token, and commits once. It rolls back and re-raises on error. The new row is inserted after the bulk revoke, so it's never revoked by it.
- `current_password` is verified before any write, so the 400 path writes nothing. The detail is the TSD's exact string.
- The new password is hashed via `security.hash_password` and never stored, returned, or logged. Unknown extra body fields are ignored.
- Tests are hermetic: a per-file email prefix, cleanup before and after, cascade-deleted tokens, and tasks cleaned up by title.

⚠️ **Divergent:** deviation + severity (shallow/deep)
- (shallow, handed to T-change-password-zm4yrk) **Body parsed before authentication.** With no token, a non-JSON body gets 422, while `{}` and a valid body get 401. TSD: "Authenticate first … → 401, before the body is looked at." T-change-password-zm4yrk AC-5 owns this test ("an invalid body sent without a token gets 401, not 422"). It must change how the body is read, not just add validators. **Owner: confirm hand-off.**
- (shallow, pre-existing code, out of this slice) **Refresh racing a change.** If a refresh has already loaded a live pre-change token when the change commits, `crud.rotate_refresh_token` (0003 code) still revokes it unconditionally and inserts a fresh live token. One pre-change session can then survive. The window is a single in-flight request. A fix belongs in refresh rotation: a conditional revoke that rejects when the row was already revoked, which also closes the same race between two concurrent refreshes. **Owner: accept as a follow-up `lane new fix`, or require it before landing.**
- (shallow, dismiss proposed) **B-3 fault injection patches `app.tokens.create_refresh_token`**, which is internal, to reuse an existing `jti`, so the real Postgres primary key rejects the insert. No call or argument assertions are made. Every outcome is observed over HTTP. The card's AC-5 wording ("e.g. issuing the new refresh token fails") invites it.
- (shallow, by design) **The 400 branch ships untested in this task**, because its tests are T-change-password-zm4yrk's slice (noted in the approved plan).
- (process) **AC-3 and AC-6 recorded as back-fill, not guards.** The plan said `lane red --regression`, but lane refused it: the behavior is introduced by this task. They are committed honestly as back-fill, counted apart from test-first work. The review-gap tests (`test_change_password_state.py`) are back-fill too.

🚨 **Suspected hallucination:** flag for human (false positives expected — do NOT reject PR on this alone)
- None. Every constant, status code, cookie attribute, and write rule traces back to the TSD.

❌ **Missing:** acceptance criteria not addressed
- None for this slice. The review's gaps are now covered in `test_change_password_state.py`: no password or hash in the logs (AC-4), `Secure` when configured, only the caller's `password_hash` changes and other users are untouched, and already-revoked rows keep their `revoked_at`. The 400, 401, and 422 cases are T-change-password-zm4yrk.

**TDD cycle log:**
| Behavior | RED ✅ | GREEN ✅ | Test = behavior not impl | Public interface only | Mocks @ boundary only |
|----------|--------|---------|--------------------------|----------------------|----------------------|
| B-1: AC-1 + AC-2 change → 200, cookie, new password works (`test_change_password.py`) | ✅ (404 before the route) | ✅ | ✅ | ✅ (reads the stored hash for the AC-4 invariant) | ✅ none |
| B-2: AC-7 e2e, two browsers (`test_change_password_e2e.py`) | ✅ (browser 2 refresh 200 ≠ 401) | ✅ | ✅ | ✅ | ✅ none |
| B-3: AC-5 all-or-nothing (`test_change_password_atomic.py`) | ✅ (old password 401 after a failed write) | ✅ | ✅ | ✅ (setup reads a jti) | ⚠️ internal seam for fault injection only (see Divergent) |
| Back-fill: AC-3 sessions, AC-6 re-seed, review gaps | n/a (non-ledger) | ✅ | ✅ | ✅ | ✅ (settings flag only) |

**Critic checklist:** (checkboxes — `done` only enforces checkboxes; resolve each)
- [x] Mocks only at boundaries — no asserts on internal collaborators / call-counts. B-3's fault injection is the one internal seam. It has no call assertions and is noted under Divergent.
- [x] Each AC verified per its tag (behavior→interface · invariant→property · non-functional→harness). The AC-4 logging part is now asserted with `caplog`.
- [x] Boundary contract asserted richly (args/content), not bare "was called"
- [x] ≥1 `e2e` AC present and GREEN (reachable through the running system): AC-7, `test_change_password_e2e.py`
- [x] Boundaries non-empty ⇒ a smoke AC exists (real boundary, staging): the only boundary is the in-process clock. No test fakes it, so every test runs against the real clock and Postgres.

**Human verdict:** each item confirmed/dismissed (Path R: + SA) — the lane approve stamp records who signed
**Outcome:** clean → merge | divergence → Amendment (.lane/templates/AMENDMENT.md) → re-spec → re-run
