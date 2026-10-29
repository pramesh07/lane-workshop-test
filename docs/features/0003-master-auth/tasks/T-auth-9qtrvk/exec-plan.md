---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-02"
# planned_behaviors — machine-read count of RED→GREEN cycles (B-N). Leave empty to let
# lane infer from B-N labels below; SET it when an AC becomes a regression guard so
# `lane next` knows the remaining count (frontmatter edits need no re-approval).
planned_behaviors: "0"
approved_sha256: "3bce8ea4ea44c43125840861fddaa1168dc930ad5c194b65264ab73c0e16fcd7"
---
## Exec Plan — Task T-auth-9qtrvk
> Authored during planning, before any code. ★GATE: DEV/SA approve via `lane approve` BEFORE any code (lane writes the stamp). Resolve all ambiguities first.

**Tests: N/A** (approved card): this task wires up frontend code only. The stakeholder ruled out frontend tests, Playwright and dev-server testing. Verification is your review of the diff against snapshot-TSD S-0003.06, plus the type check in `npm run build`.

**Will build:** (mapped to each AC)
- AC-1, AC-2, AC-3: a new `frontend/src/hooks/use-auth.ts` hook, `useAuth()`. It returns `{status: "loading" | "authenticated" | "unauthenticated", user: AuthUser | null, login(email, password), logout()}`.
  - **On mount:** it restores the session by calling `api.refresh()` and then `api.me()`. Success means `authenticated`; failure means `unauthenticated`.
  - **On a failed refresh mid-session:** it subscribes to `onAuthFailure` and switches to `unauthenticated`.
  - **`login`:** calls `api.login` then `api.me`. On failure it rethrows, so the form can show the error.
  - **`logout`:** calls `api.logout`, then goes to `unauthenticated` whatever the result.
  - It's the only caller of `api.login`, `api.refresh`, `api.me` and `api.logout`.
- AC-1, AC-2: a new feature component, `frontend/src/components/login-form.tsx`, built from the existing `ui/` Card, Label, Input and Button.
  - It has email and password fields and a submit button, and the controls are disabled while the request runs.
  - Bad credentials show `toast.error(...)`, and the email stays filled in.
  - It receives `onLogin` as a prop.
- AC-1, AC-2, AC-4: `App.tsx` calls `useAuth()` and renders:
  - `loading`: a centered "Loading…" message.
  - `unauthenticated`: `<LoginForm onLogin={login} />`.
  - `authenticated`: `<Board userEmail={user.email} onLogout={logout} />`.

  The board, and so `useTasks`, only mounts once the user is authenticated. The `<Toaster />` always renders.
- AC-4: `board.tsx`'s header gets the signed-in email and a "Log out" button (a `LogOut` icon), both coming from the props.

**Approach:** high-level only — NOT implementation prescription
- **No React context:** `App` is the single owner of auth state and passes callbacks down. That matches how components already get data from hooks (CONSTITUTION rule 3).
- **StrictMode:** React StrictMode runs the mount effect twice in development. Both calls share the one in-flight refresh promise in `api.ts`, so the first rotation doesn't revoke the token the second call sends. The hook also ignores results that arrive after it unmounts.

**Boundaries & mocks:** none. No tests, per the card.

**Behaviors (TDD order):** none. This is a Tests: N/A task, and lane routes it to implement → review.

**PR will contain:**
- New: `frontend/src/hooks/use-auth.ts` and `frontend/src/components/login-form.tsx`.
- Edited: `frontend/src/App.tsx` (gating) and `frontend/src/components/board.tsx` (the `userEmail` and `onLogout` props and the header button).

**Open questions / ambiguities:** (MUST be resolved before execution)
- **Existing rule violation:** `board.tsx` calling `api.exportTasksCsv()` directly breaks CONSTITUTION rule 3. That predates this feature, and I'm leaving it as-is unless you want it moved into `useTasks` in this task.

**Path:** L (lean, default)
**Escalation signals hit (≥2 → R):** none.
**If overriding R→L:** n/a
- [ ] Refactor pass done (on green; tests unchanged) — before PR
