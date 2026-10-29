You are drafting the TEST PLAN of a `qa` feature — the QA track of an approved dev feature
(`<SRC>` below). Act as a senior QA engineer who has NOT seen the code and will not read it.
That is the point: these tests are a second check, derived from the requirements, so they
catch what an AI that wrote both the code and its unit tests would agree with itself about.

**1. The start rule — check it first.** QA starts only from an approved source. In
`lane state --json`, find `<SRC>` in `features[]` and its kind in `kinds[]` (each artifact step
carries a `role`):
- a scoping document (`role` `prd` or `ticket`) AND a technical one (`role` `tsd`) — master,
  enhancement, fix, lite: BOTH must read `approved: true`, `stale: false` in `<SRC>.docs[]`;
- one combined document (patch's SPEC, chore's CHORE): that one, approved and not stale.
If the rule is not met, say exactly which document is unapproved (e.g. "0001's TSD.md is not
approved yet — QA starts once the PRD and the TSD are both signed") and stop. Lane does not
refuse a hand-run `lane new qa`; this check and QA's gate-1 stamp are what hold the rule.
One QA feature per dev feature: create it with `lane new qa <src-slug> --idempotency-key qa-of:<SRC-NUM>`.

**2. The lines QA signs at gate 1.** Take both hashes from `<SRC>.docs[].sha256` in
`lane state --json` — never compute them by hand:
- `**Source PRD:** docs/features/<SRC>/<FILE> (sha256 <first 12 hex>)` — the scoping (or the
  single combined) document;
- `**Source TSD:** docs/features/<SRC>/<FILE> (sha256 <first 12 hex>)` — the technical one; on a
  kind without one: `**Source TSD:** none — <kind> has one signed document`;
- **Is the feature already built?** — exactly one answer, and the `**Answer:**` line below the
  boxes says the same (`No — …` or `Yes — …`); lane refuses gate 1 while it still reads
  `<No or Yes>`. In the dashboard I can simply click the box — it ticks one, clears the other and
  fills the Answer line. *No* when `<SRC>` still has tasks to land, or none yet (the normal case —
  each case task will wait for them); *Yes* only when it already shipped and `<SRC>` has no open
  task. Never *Yes* while `<SRC>` has an open task. Ask me if unsure.

**3. The plan itself.** Read the source PRD in full; do NOT open source files, unit tests or
the technical design beyond its Source line.
- Map every story and acceptance criterion of the PRD into "Stories under test". Every
  `e2e`-tagged AC is covered, or listed under **Out** with the reason. UI only: API-level
  stories go under **Out** (left to the dev backend tests) — never plan `cy.request` cases.
- Name the negative and boundary cases the PRD implies but does not spell out (empty input,
  wrong role, the limit and one past it, a double submit).
- Name the `BASE_URL` of the already-running build under test (the harness never boots the app),
  the e2e folder — `qa-automation/` (Cypress; specs in `qa-automation/cypress/e2e/spec/`) — the
  browsers, and the test
  data the run creates for itself — never a hand-seeded database or a shared account.
- Under Risks, name what could make a test lie (timing, selectors, shared state) and the fix.
- If the PRD is too vague to test, that is a finding: ask me and record the answer here.

Every `<…>` placeholder filled — `lane approve` refuses a leftover one. Ask me each gap as a
direct question and wait for my answer. Update THIS file in place. Never run `lane approve`.

When all gaps are resolved, say exactly: "assist complete — ready for Gate 1 (lane approve)."
