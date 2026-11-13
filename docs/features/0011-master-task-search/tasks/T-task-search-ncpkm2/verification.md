---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-11-13"
approved_sha256: "88b7b84093cc964f611a01c478f1c907e354249d5c34f5cc666d1197b7f7a41d"
---
## Verification — Task T-task-search-ncpkm2 — 2026-11-13
> Critic anchored to the frozen story snapshot (the external spec — `snapshot-TSD.md`), NOT to the code. ★GATE: owner confirms/dismisses every flag.

✅ **Conformant:** items matching spec
- Interface: optional `q`, max 200 characters, `422` above that (AC-4).
- Behavior: trimmed term; blank/absent/whitespace-only returns the full list; case-insensitive substring match on title or description; `%`, `_`, `\` literal; quotes and semicolons bound as a parameter; same ordering and shape (AC-1..5).
- Access: router-level auth dependency unchanged, `401` without a token (AC-6). CSV export untouched.
- Data / State: no schema or model change.
⚠️ **Divergent:** deviation + severity (shallow/deep)
- Critic finding 1 (should-fix, shallow): no test searched the middle of a word, so a regression to prefix-only matching would pass. RESOLVED: added `test_matches_a_term_in_the_middle_of_a_word` (recorded as a back-fill, since it already passed).
- Critic finding 2 (nit): only the missing-token case of `401` is tested, not an invalid token. DISMISSED: that path is the shared auth dependency, which this task does not change and which is covered by earlier tasks' tests.
🚨 **Suspected hallucination:** flag for human (false positives expected — do NOT reject PR on this alone)
- None.
❌ **Missing:** acceptance criteria not addressed
- Critic finding 3 (info): the TSD's smoke test ("one request with `q` against the running API") has no separate test. The HTTP-level integration tests here already run the real app against the real Postgres through `TestClient`, which is what AC-7 [e2e] relies on. Human to confirm this is sufficient, or ask for a live-server smoke.

**TDD cycle log:**
| Behavior | RED ✅ | GREEN ✅ | Test = behavior not impl | Public interface only | Mocks @ boundary only |
|----------|--------|---------|--------------------------|----------------------|----------------------|
| B-1: title/description match | ✅ | ✅ | ✅ | ✅ | ✅ (none faked) |
| B-2: blank q, no match | ✅ | ✅ | ✅ | ✅ | ✅ |
| B-3: literal wildcards, trim | ✅ | ✅ | ✅ | ✅ | ✅ |
| B-4: length limit, quote input | ✅ | ✅ | ✅ | ✅ | ✅ |
| B-5: ordering/shape | back-fill (passed before the test existed) | n/a | ✅ | ✅ | ✅ |
| AC-6: 401 guard | regression guard (off-ledger) | n/a | ✅ | ✅ | ✅ |

**Critic checklist:** (checkboxes — `done` only enforces checkboxes; resolve each)
- [x] Mocks only at boundaries — no asserts on internal collaborators / call-counts
- [x] Each AC verified per its tag (behavior→interface · invariant→property · non-functional→harness)
- [x] Boundary contract asserted richly (args/content), not bare "was called"
- [x] ≥1 `e2e` AC present and GREEN (reachable through the running system)
- [x] Boundaries non-empty ⇒ a smoke AC exists (real boundary, staging)

**Human verdict:** each item confirmed/dismissed (Path R: + SA) — the lane approve stamp records who signed
**Outcome:** clean → merge | divergence → Amendment (.lane/templates/AMENDMENT.md) → re-spec → re-run
