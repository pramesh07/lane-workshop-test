## TSD S-0003.06 — Login screen  (PRD §S-0003.06)
| Aspect | Spec |
|--------|------|
| Interfaces | **New `useAuth` hook** in `frontend/src/hooks/`, which exposes `{status: "loading" \| "authenticated" \| "unauthenticated", user, login(email, password), logout()}`. It's the only caller of the auth functions in `lib/api.ts`. **New `login-form.tsx`** feature component in `frontend/src/components/`, built from the existing `ui/` primitives (Card, Label, Input, Button). `App.tsx` chooses what to render based on `status`. |
| Data / State | Auth state lives in the hook. Nothing is persisted to browser storage. |
| Behavior | While `loading`, a neutral loading state shows. While `unauthenticated`, only the login form shows. While `authenticated`, the board shows with a logout button in its header, and the board's task hook mounts only once authenticated. Submitting the form disables it until the request finishes. Bad credentials show an error toast and keep the form with the email still filled in. When the API client signals a failed refresh (S-0003.04a), the app goes to `unauthenticated`. |
| Access | Any visitor sees the login form. Only authenticated users see the board. |
| Boundaries | none |
| Tests | **No automated tests** (stakeholder decision: no frontend runner, Playwright, or dev-server testing). Verified by human review of the diff against this section. The type check (`tsc -b` via the existing build) must pass. |
