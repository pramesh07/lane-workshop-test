# Exploration storyboard — Task <T-ID> — <TC-nn: case title>
> The frozen case (`snapshot-TSD.md`) walked once, step by step — a screenshot for every step
> (UI), the request and response (API). Signed
> at the report gate through its sha256. How to explore: `.lane/assists/qa-storyboard.md`.

**Outcome:** <PASS | FAIL | BLOCKED> — <one line: what happened>
**Case:** <[TC-nn](../../TEST-CASES.md#tc-nn)> · **Report:** [verification.md](verification.md)
**Type:** <UI or API>
**Explored-At:** <full sha of the integration branch tip> (<branch name>)
**Source:** <NNNN-kind-slug> — dev tasks landed: <T-…, T-… | none — already built>
**Environment:** <base URL> · <browser + version> · <viewport> · <agent + tool, or a person>

## Step 1 — <step 1 of the case, verbatim>
**Did:** <one line>
**Saw:** <one line — the exact text or state on screen>
**Verdict:** <pass | fail | blocked>
![step 1](exploration/01-<what-it-shows>.png)

## Step K — Expected: <the case's expected result, verbatim>
**Did:** <one line>
**Saw:** <one line>
**Verdict:** <pass | fail | blocked>
![step K](exploration/0K-<what-it-shows>.png)

## If not PASS
**Classification:** <product | case | not-built | environment — one line why; "—" on PASS>
**Bug:** <only on FAIL: failing step · expected (from the case) · actual (seen); "none" on PASS>
**Obstacles:** <what limited the exploration itself; "none">

> The e2e is NOT written while exploring. PASS (committed) → the e2e and the report.
> FAIL / BLOCKED → stop; the assist says what happens next.

## Evidence
[video](exploration/video.webm) · [trace](exploration/trace.zip) (`npx playwright show-trace exploration/trace.zip`)

- `exploration/<file>` — sha256 `<64 hex>`
