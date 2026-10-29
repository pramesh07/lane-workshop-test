---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-05"
approved_sha256: "632c22c477693e48dfa2cedb008fdd107818262338ba65f6b234d81dfa0eef48"
---
## Task T-registration-bzuw15 — Sign-up screen (create account from the login screen)
**Parent:** story S-0004.02 · feature 0004 (docs/features/0004-enhancement-registration/ — its PRD.md + TSD.md)
**Slice:** `api.register(email, password)` in `lib/api.ts` (through `authFetch`, token stored like `login`, readable error messages), `useAuth().register` (loads `me` → `authenticated`), a new `register-form.tsx` feature component from existing `ui/` primitives, and an unauthenticated view in `App.tsx` that switches between sign-in and create-account.
**Acceptance criteria:**
- [ ] AC-1 [behavior]: The unauthenticated screen shows sign-in by default, with a control to switch to "Create account" and back. The register form has email (`type=email`, `autocomplete=username`), password, and confirm-password fields (`autocomplete=new-password`), matching the login form's look.
- [ ] AC-2 [behavior]: Mismatched passwords, or a password under 8 characters, show an error toast and send no request. The form is disabled while submitting.
- [ ] AC-3 [behavior]: A successful registration shows the board without a second login.
- [ ] AC-4 [behavior]: On failure, an error toast shows the server's `detail` when it's a string (the 409 message as-is), or "Please check your email and password" when it isn't (the 422 shape), never `[object Object]`. The email is kept and both password fields are cleared. The login form's behavior is unchanged.
- [ ] AC-5 [invariant]: Components reach registration only through `useAuth`; `useAuth` is the only caller of `api.register`; the access token stays in `api.ts` module memory (no browser storage); confirm-password is never sent; `ui/` holds only primitives; `@/` imports.
**End-to-end AC:** AC-6 [e2e] — Open the app → switch to "Create account" → register → board → log out → sign back in with the new credentials. Verified by human review of the diff (no dev-server run).
**Tests:** N/A — integration: frontend-only wiring; frontend tests, Playwright, and dev-server testing are ruled out (PRD 0004 testing scope), and the stakeholder ratified this N/A at breakdown on 2026-10-05. Verified by human review against TSD S-0004.02 plus the `npm run build` type check.
**Test scope:** none (no automated tests)
**Done =** reviewable PR, all tests pass, links to chain. One PR per task (default).
