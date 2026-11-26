---
approved_by: ""
approved_at: ""
---
# Test Cases <FEAT> — <title>
> Gate 2 of 3. One `## TSD S-<FEAT>.nn — TC-nn: <Test Case Name>` section per case, each its own
> story id; each becomes one QA task, frozen at `lane start`. Use `###` or plain bold lines inside
> a case, never `##`. How to write and break them down: `.lane/assists/qa-test-cases.md`.
> Execution fields (Actual Result, Status, Executed Date, Screenshot / Evidence) are not written
> here — the case's storyboard and QA report record them.

## TSD S-<FEAT>.01 — TC-01: <Test Case Name — what is proven, under ten words, e.g. Wrong password shows an error>
**Description:** <1–2 sentences: what this case tests>
**Prerequisites:** <conditions true before the test runs, e.g. a verified user `ada@example.com` / `Passw0rd!` exists; "None" if not applicable>

**Test Steps:**
1. <Given … — the starting page or state, one line>
2. <When … — one action: name the field, the button, the value, e.g. "When I type `ada@example.com` in Email and click **Sign in**">
3. <And … — another action or check; never the Expected Result again>

**Input Data:** <the exact values typed or sent, e.g. Email: ada@example.com; Password: wrong-pass — "N/A" if not applicable>
**Expected Result:** <exactly what the user sees or receives, e.g. the text "Incorrect email or password" under the form, URL stays `/login` — API: status `401` and body `{"error":"invalid_credentials"}`>
**Labels:** <comma-separated, no spaces: one of positive-flow / negative-flow / edge-case, one of automated / manual, then any others, e.g. negative-flow,automated,security>
**Comments:** <optional — assumptions inferred from the PRD, e.g. "Assumed lockout after 5 tries per AC-3"; omit if none>
**References:** <the source story and AC this case proves, e.g. S-0003.01 AC-2>
