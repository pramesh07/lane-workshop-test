---
approved_by: ""
approved_at: ""
---
# Test Plan <FEAT> — <title>
**Source PRD:** <docs/features/NNNN-kind-slug/PRD.md> (sha256 <first 12 hex of the PRD body hash>)
**Source TSD:** <docs/features/NNNN-kind-slug/TSD.md> (sha256 <first 12 hex of the TSD body hash>)

**Is the feature already built?** (tick exactly one)
- [ ] No — the dev team will build it (each QA task waits for the dev tasks to land)
- [ ] Yes — it is already on trunk (QA explores now)
**Answer:** <No or Yes>

**Plan depth:** <full or minimal — reason>

> Gate 1 of 3. Written from the PRD, never from the code. `minimal` = only the lines above;
> `full` = the sections below too. How to fill it: `.lane/assists/qa-test-plan.md`.

## Summary
<one or two sentences: what is tested, and what is not>

## Coverage
| Story | ACs | What we check |
|-------|-----|---------------|
| <S-NNNN.nn> | <AC-1, AC-2> | <short phrase, e.g. "sign-in with a valid / wrong password"> |

**Extra cases** (negative / boundary the PRD implies):
- <e.g. "empty email → error shown">

**Not tested:**
- <item — reason; API-only stories go here: QA is UI-only, the dev backend tests own them>

## Environment
| What | Value |
|------|-------|
| App | <BASE_URL of the already-running build — qa-automation/ never boots the app> |
| Browsers | <e.g. Chrome (default), Electron> |
| Test data | <what each test creates for itself, e.g. a unique email per run> |
| E2E folder | <e.g. qa-automation/cypress/e2e/spec/checkout/> |

## Risks
| Risk | Mitigation |
|------|------------|
| <what could make a test lie> | <the fix> |

**Done when:** <one line, e.g. "every P1 case PASS and its e2e green in CI">
