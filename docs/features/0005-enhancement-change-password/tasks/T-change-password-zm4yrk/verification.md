---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-12"
approved_sha256: "8bc7f8592194943c0852b91c7b1d1abb6eb0d74c07e82a18f11c9e420d0d51da"
---
## Verification — Task T-change-password-zm4yrk — 2026-10-12
> Critic anchored to the frozen story snapshot (the external spec — `snapshot-TSD.md`), NOT to the code. ★GATE: owner confirms/dismisses every flag.
> Reviewer: a fresh-context subagent given only `snapshot-TSD.md`, `card.md` and `git diff qa-cypress-flow...T-change-password-zm4yrk -- backend`, plus scratch probes against the real app and Postgres. Its divergences were then fixed test-first as B-5 (after the review).

✅ **Conformant:** items matching spec
- **AC-1:** a wrong current password gets 400 `{"detail": "Current password is incorrect"}`. Nothing changes: the hash, the `refresh_tokens` rows, an old-password login (still 200) and the pre-request cookie refresh (still 200). Guard: `test_wrong_current.py`.
- **AC-2:** the length rule is one function, `check_password_length`, used by `RegisterIn` and `ChangePasswordIn`. 7 characters gets 422 and 8 gets 200; 72 bytes gets 200 and 73 bytes gets 422; `"€" * 25` gets 422. Registration's 422 message is byte-identical, and the registration tests stay green.
- **AC-3:** a new password exactly equal to the current one gets 422. A case-only difference gets 200 and then logs in.
- **AC-4:** an empty or missing `current_password`, a missing `new_password`, a non-string field and a non-JSON body each get 422, and nothing is written.
- **AC-5:** the access token is checked before the body is read. No token (with any body), a malformed header, a bad JWT, an expired token (clock port), a refresh token used as bearer, and an inactive user each get 401 with `WWW-Authenticate: Bearer` and the standard body. `get_current_user` runs once per request, and the dependency shares the handler's DB session.
- **AC-6 (e2e):** wrong current gets 400, then a 7-character new password gets 422, then the original password logs in and the original cookie refreshes.
- **Order of checks:** 401, then 422, then 400. A wrong current password plus a too-short new one gets 422. Unknown extra fields are ignored. OpenAPI documents the request body and the 422 response, and security is still `HTTPBearer`.

⚠️ **Divergent:** deviation + severity (shallow/deep)
- **Fixed in B-5** (`test_body_contract.py`, RED then GREEN). The reviewer found four shallow divergences in the first cut of the hand-written body reading:
  1. Deeply nested JSON returned 500. It now gets 422 `json_invalid`.
  2. `Content-Type` was ignored, so a JSON payload sent as `text/plain` changed the password. It now gets 422, the same as the framework's own parsing, and nothing changes.
  3. `json_invalid` `loc`/`ctx`, the empty-body error type and the non-object error type differed from the standard shape. Each now matches `/api/auth/register` (the framework's own parsing) in error `type` and `loc`; the test asserts this parity for invalid JSON, an empty body, a JSON list, a JSON string and `text/plain`.
  4. OpenAPI no longer listed the 422 response. It does again.
- (shallow, accepted) **Deliberate difference from the framework.** Undecodable bytes and over-deep nesting get 422 here, where the framework's parsing gives 400 "There was an error parsing the body". The TSD says any malformed body gets 422, so this follows the spec. The rest of the parsing follows the framework's rules.
- (shallow, dismiss proposed) **Wrongly-signed and unknown-user tokens.** These are TSD 401 cases not listed on the card's AC-5. They go through the shared `get_current_user`, which the 0003 tests cover. `Bearer not-a-jwt` is tested here.
- (process) **B-1's first RED was recorded for the wrong reason.** It failed on a relative import from `conftest`, not on the missing code. That local, unpushed RED commit was soft-reset, the helpers moved into `chpw_zm4yrk_helpers.py`, and the RED was re-recorded. The re-run failed for the right reasons: `check_password_length` was missing, and a 7-character password got 200 where 422 was expected.
- (process) **The AC-1 guard is self-contained,** with no task conftest or helpers. Run at the task base, the shared helpers didn't exist, so lane refused `--regression` until the file was made self-contained.
- (process) **`planned_behaviors` went from 4 to 5** for B-5, which was added after review.

🚨 **Suspected hallucination:** flag for human (false positives expected — do NOT reject PR on this alone)
- None. Every rule traces back to the TSD: non-empty current password, the length rule shared with registration, an exact "must differ" match, auth before the body, and the standard 422 shape.

❌ **Missing:** acceptance criteria not addressed
- None. The review's test-strength gaps are closed in `test_body_contract.py`: the 401 body, the 422 `type`/`loc` shape, unknown extra fields ignored, and the OpenAPI 422.

**TDD cycle log:**
| Behavior | RED ✅ | GREEN ✅ | Test = behavior not impl | Public interface only | Mocks @ boundary only |
|----------|--------|---------|--------------------------|----------------------|----------------------|
| B-1: AC-6 e2e + AC-2 length rule (`test_reject_e2e.py`, `test_new_password_rules.py`) | ✅ (7 characters got 200; shared check missing) | ✅ | ✅ (the shared-check unit tier is the TSD's) | ✅ | ✅ none |
| B-2: AC-3 must differ (`test_must_differ.py`) | ✅ (same password got 200) | ✅ | ✅ | ✅ | ✅ none |
| B-3: AC-4 malformed body (`test_malformed_body.py`) | ✅ (empty current got 400) | ✅ | ✅ | ✅ | ✅ none |
| B-4: AC-5 auth before body (`test_auth_first.py`) | ✅ (non-JSON with no token got 422) | ✅ | ✅ | ✅ (mints tokens with the real token code) | ✅ clock port only |
| B-5: standard body contract (`test_body_contract.py`) | ✅ (7 failing) | ✅ | ✅ (parity with the framework's route) | ✅ | ✅ none |
| Guard: AC-1 (`test_wrong_current.py`) | n/a (passes at base) | ✅ | ✅ | ✅ | ✅ none |

**Critic checklist:** (checkboxes — `done` only enforces checkboxes; resolve each)
- [x] Mocks only at boundaries — no asserts on internal collaborators / call-counts. Only `get_now` is overridden, and only for the expired-token case.
- [x] Each AC verified per its tag (behavior→interface · invariant→property · non-functional→harness)
- [x] Boundary contract asserted richly (args/content), not bare "was called". The 400 detail, the 401 body and header, and the 422 `type`/`loc` are all asserted.
- [x] ≥1 `e2e` AC present and GREEN (reachable through the running system): AC-6, `test_reject_e2e.py`.
- [x] Boundaries non-empty ⇒ a smoke AC exists (real boundary, staging). The only boundary is the in-process clock. It is exercised through its injected port in AC-5's expired-token case, and every other test runs on the real clock and Postgres.

**Human verdict:** each item confirmed/dismissed (Path R: + SA) — the lane approve stamp records who signed
**Outcome:** clean → merge | divergence → Amendment (.lane/templates/AMENDMENT.md) → re-spec → re-run
