# Exploration storyboard — Task <T-ID> — <TC-nn: case title>
> The frozen case (`snapshot-TSD.md`, beside this file) walked on the running app, one section
> per step, a screenshot each. A task step of the `qa` kind: `lane done` refuses while this file
> is missing or still carries a `<…>` placeholder. It has no stamp of its own — QA signs it at
> the report gate, where `verification.md` carries this file's sha256.
> How to explore: `.lane/assists/qa-storyboard.md` (`lane next <T-ID>` serves it).

**Case:** <S-NNNN.nn — TC-nn> (frozen in `snapshot-TSD.md`)
**Explored-At:** <full sha of the integration branch tip> (<branch name>)
**Source:** <NNNN-kind-slug> — dev tasks landed: <T-…, T-… | none — already built>
**Environment:** <base URL> · <browser + version> · <viewport>
**Explorer:** <agent + tool and version, or a person>

## Step 1 — <Given … (verbatim from the case)>
**Did:** <the commands, briefly>
**Saw:** <what the app showed, in plain words>
**Verdict:** <pass | fail | blocked>
![step 1](exploration/01-<what-it-shows>.png)

## Step 2 — <When … (verbatim from the case)>
**Did:** <…>
**Saw:** <…>
**Verdict:** <pass | fail | blocked>
![step 2](exploration/02-<what-it-shows>.png)

## Step K — Expected result: <… (verbatim from the case)>
**Did:** <…>
**Saw:** <…>
**Verdict:** <pass | fail | blocked>
![step K](exploration/0K-<what-it-shows>.png)

## Outcome
**Outcome:** <PASS | FAIL | BLOCKED>
**Classification:** <only on FAIL / BLOCKED: product | case | not-built | environment — one line why; "—" on PASS>
> The e2e does not exist yet and is NOT written while exploring. Commit this file first.
> PASS (committed, every verdict pass) → only then write the e2e and the QA report (`.lane/assists/qa-storyboard.md`, "After a PASS").
> FAIL / BLOCKED → stop here; the same assist says what happens next. Never write the e2e.

### Bug
<only on FAIL — the fix ticket's evidence: summary (the problem, not a solution) · the failing step numbers · expected (from the case) / actual (what was seen); "none" on PASS>

### Obstacles
- <what limited the exploration itself (missing data, a flaky boot) — never a product bug; "none">

### Artifacts
- [video](exploration/video.mp4) — the Cypress run of the exploration script, step by step
- no trace: Cypress records none (note it under Obstacles, never fake one)

## Evidence manifest
| File | sha256 |
|------|--------|
| exploration/<file> | <64 hex> |
