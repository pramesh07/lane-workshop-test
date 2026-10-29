---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-02"
approved_sha256: "783de12a53a38fbae8e040dcc6fdbb636d33ae8c2b7219f0ee6011f2be28376f"
---
## Task T-auth-9qtrvk — Login screen, auth hook, and logout button
**Parent:** story S-0003.06 · feature 0003-master-auth (docs/features/0003-master-auth/ — its PRD + TSD)
**Slice:** `useAuth` hook (status loading/authenticated/unauthenticated, user, login, logout; restores session via refresh on load; subscribes to the client's auth-failure signal), `login-form.tsx` from existing `ui/` primitives, `App.tsx` gating (board + `useTasks` mount only when authenticated), logout button in the board header.
**Acceptance criteria:**
- [ ] AC-1 [behavior]: Unauthenticated → only the login form renders; loading → neutral loading state.
- [ ] AC-2 [behavior]: Valid credentials → board renders; invalid → error toast, form kept with email filled; submit disabled while in flight.
- [ ] AC-3 [behavior]: Page load with a valid refresh cookie shows the board without a login prompt (S-0003.04 b).
- [ ] AC-4 [behavior]: Logout button in the board header returns to the login form (S-0003.05 frontend).
- [ ] AC-5 [invariant]: Components touch auth only via `useAuth`; `useAuth` is the only caller of the auth functions in `lib/api.ts`; `ui/` holds only primitives; `@/` imports.
**End-to-end AC:** AC-6 [e2e] — open app → log in → board → log out, verified by human review of the diff (no dev-server run).
**Tests:** N/A — integration: frontend-only wiring; stakeholder ruled out frontend tests, Playwright, and dev-server testing. Verified by human review against TSD S-0003.06 + `npm run build` type check.
**Test scope:** none (no automated tests)
**Done =** reviewable PR, all tests pass, links to chain. One PR per task (default).
