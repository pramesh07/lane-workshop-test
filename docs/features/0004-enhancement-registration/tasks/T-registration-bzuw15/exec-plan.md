---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-06"
# planned_behaviors — machine-read count of RED→GREEN cycles (B-N). Leave empty to let
# lane infer from B-N labels below; SET it when an AC becomes a regression guard so
# `lane next` knows the remaining count (frontmatter edits need no re-approval).
planned_behaviors: ""
approved_sha256: "099b76c5511825ef4ef9413d4666caf5088b17d1b6cf9b664d1af87c2510f73d"
---
## Exec Plan — Task T-registration-bzuw15
> Authored during planning, before any code. ★GATE where this kind signs the plan — run `lane` and read the step: at `approve-plan` a DEV/SA approves via `lane approve` BEFORE any code (lane writes the stamp). When `lane` says there is no plan gate on this kind, this document is drafted and never signed, and the approved spec is what bounds it. Resolve all ambiguities first either way.

**Will build:** (mapped to each AC)
- AC-1 → a new `components/register-form.tsx` (Card/Label/Input/Button, the same layout and classes as `login-form.tsx`): title "Create account"; Email (`type=email`, `autoComplete="username"`), Password and Confirm password (`type=password`, `autoComplete="new-password"`); a `link`-variant "Sign in" button to switch back. `login-form.tsx` gains a `link`-variant "Create account" button below the form (its submit logic is untouched). `App.tsx`'s unauthenticated branch renders a small `SignedOutView` that holds the mode (`"signin" | "register"`, default `"signin"`). It unmounts on sign-in, so after "Log out" the sign-in form is shown again.
- AC-2 → before calling `onRegister`: if password ≠ confirm → `toast.error("Passwords do not match")`; if password is shorter than 8 characters → `toast.error("Password must be at least 8 characters")`. In both cases no request is sent. No `minLength` attribute, because the browser's own bubble would replace the toast. All fields and the button are disabled while `submitting` ("Creating account…").
- AC-3 → `useAuth().register` = `api.register` → `api.me()` → `authenticated`, exactly like `login`. `App` hands it to the view, and the board renders with no second login.
- AC-4 → `api.register` throws `Error(detail)` when the response's `detail` is a string, otherwise `Error("Please check your email and password")` (the 422 list, a non-JSON body, or a network error). The form catches it, shows `toast.error(err.message)`, keeps the email, and clears both password fields. The shared `errorFrom` and login are not changed.
- AC-5 → `register-form.tsx` gets `onRegister` as a prop, never `api` (CONSTITUTION convention 3 / the BLUEPRINT boundary). `useAuth` is the only caller of `api.register`, which goes through `authFetch` (`credentials: "include"`) and `storeTokens` (module memory). The body is `{email, password}` only. Imports use `@/`; no new file goes in `ui/`.
- AC-6 (e2e) → checked by human review of the diff. The 0005 acceptance cards (TC-13/14/16–21) prove it in Chromium once this lands.
**Approach:** frontend only: `lib/api.ts` (+`register`), `hooks/use-auth.ts` (+`register`), `components/register-form.tsx` (new), `components/login-form.tsx` (+ the switch control), `App.tsx` (`SignedOutView` + mode). No backend change.
**Boundaries & mocks:** none. No tests on this card (`Tests: N/A`, ratified 2026-10-05). The gate is `npm run build` (`tsc -b` + vite build) plus the human review.
-
**Behaviors (TDD order):** none, because `tests_mode: na`. The build order is api → hook → form → App, keeping the type check green at each commit.
**PR will contain:**
- `frontend/src/lib/api.ts`, `frontend/src/hooks/use-auth.ts`, `frontend/src/components/register-form.tsx` (new), `frontend/src/components/login-form.tsx`, `frontend/src/App.tsx`
**Open questions / ambiguities:** (MUST be resolved before execution)
- None. Copy choices: switch controls "Create account" / "Sign in"; client error toasts "Passwords do not match" / "Password must be at least 8 characters"; the fallback "Please check your email and password" (the TSD's own example).
**Path:** L (lean, default)
**Escalation signals hit (≥2 → R):** security-adjacent (token handling reuses the existing `storeTokens`). That's 1 signal, so L.
**If overriding R→L:** n/a
- [ ] Refactor pass done (on green; tests unchanged) — before PR
