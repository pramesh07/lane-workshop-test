---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-12"
# planned_behaviors — machine-read count of RED→GREEN cycles (B-N). Leave empty to let
# lane infer from B-N labels below; SET it when an AC becomes a regression guard so
# `lane next` knows the remaining count (frontmatter edits need no re-approval).
planned_behaviors: "0"
approved_sha256: "381460b24c1237ced242b375dcbabc786935e7603368f72e9d19551ba5bd4227"
---
## Exec Plan — Task T-change-password-2f54bj
> Authored during planning, before any code. ★GATE where this kind signs the plan — run `lane` and read the step: at `approve-plan` a DEV/SA approves via `lane approve` BEFORE any code (lane writes the stamp). When `lane` says there is no plan gate on this kind, this document is drafted and never signed, and the approved spec is what bounds it. Resolve all ambiguities first either way.

**Will build:** (mapped to each AC)
- AC-1 → a "Change password" button in the board header, next to "Log out", with the same `ghost` style and a lucide icon. It opens a new `change-password-dialog.tsx` feature component built from the `ui/` primitives (`Dialog`, `DialogContent`, `DialogHeader`, `DialogTitle`, `DialogDescription`, `DialogFooter`, `Label`, `Input`, `Button`), laid out like `task-dialog.tsx`, with fields like `login-form.tsx`. The title is "Change password". There are three `type=password` fields, each with a `Label htmlFor`: "Current password" (`autocomplete=current-password`), "New password" and "Confirm new password" (both `autocomplete=new-password`). The footer has a "Cancel" button and a "Change password" submit button. The fields are not `required`, so the form's own checks below raise the toasts rather than the browser.
- AC-2 → before sending, the dialog checks the fields in this order: confirm differs from new, then new is under 8 characters, then new equals current. Any failure shows an error toast and sends no request. The dialog stays open and keeps the values.
- AC-3 → a `submitting` flag disables the three fields, the submit button and "Cancel" while the request runs, so a double click sends one request. On success the dialog shows the `toast.success("Password changed")`, clears the fields and closes. `useAuth` leaves `status` and `user` as they are, so the board stays. Reload stays signed in because the request is sent with credentials, so the browser stores the rotated refresh cookie.
- AC-4 → `api.changePassword` throws an `Error` whose message is the server's `detail` when that's a string (the 400 "Current password is incorrect" as-is). Otherwise (the 422 list shape, or a `fetch` that throws) the message is the fixed text "Please check your new password", so a raw object or `[object Object]` never shows. The dialog toasts `err.message` and stays open with the values. An expired session goes through `authedFetch`'s existing refresh, then a single retry, then `clearSession` → `onAuthFailure` → `useAuth.signOut`. Nothing new is added for that.
- AC-5 → the dialog's `onOpenChange(false)` (from "Cancel", the close button, Escape or the overlay) clears all three fields. Log out, task actions, `login-form.tsx` and `register-form.tsx` are not changed.
- AC-6 → `board.tsx` gets the change action as an `onChangePassword` prop from `App.tsx`, like `onLogout`. `App.tsx` takes it from `useAuth()`. `useAuth.changePassword` is the only caller of `api.changePassword`. The new access token goes into the module-level `accessToken` through the existing `storeTokens`. Only `current_password` and `new_password` are sent, never the confirm value. Nothing is written to browser storage. `ui/` gets no new files. All imports use `@/`.
**Approach:**
- `lib/api.ts`: add `changePassword(currentPassword, newPassword)`. It posts `{ current_password, new_password }` to `/api/auth/change-password` through `authedFetch` (bearer header, 401 → shared refresh → retry once), passing `credentials: "include"` in `init` so both the first send and the retry store the new cookie. On `ok` it calls `storeTokens(res)`. The error mapping follows the `register` pattern: a `CHANGE_PASSWORD_FALLBACK_MESSAGE` constant, a `try/catch` around the fetch, and a check that `detail` is a string.
- `hooks/use-auth.ts`: add `changePassword` as a `useCallback` that awaits `api.changePassword` and changes no state, and return it with the others.
- `components/change-password-dialog.tsx`: a controlled dialog (`open`, `onOpenChange`, `onSubmit`) that owns the three field values and the `submitting` flag. It does the checks, the toasts (`sonner`) and the clearing described above. While `submitting` is true it ignores close requests, so the result toast always matches a dialog the user can still see.
- `components/board.tsx`: an `onChangePassword` prop, local `open` state for the dialog, the header button, and the dialog rendered next to the existing ones. `App.tsx` passes `changePassword` from `useAuth()`.
**Boundaries & mocks:** none (TSD Boundaries: none). This is frontend wiring to the existing `/api/auth/change-password` route. There are no automated tests in this task, so nothing is faked. The real end-to-end path (AC-7) is covered by the QA track's Cypress flow (feature 0006-acceptance-change-password, TC-01–TC-13 in `qa-automation/`).
**Behaviors (TDD order):** this task has no TDD cycles (`tests_mode: na`, per the approved card's `Tests: N/A`). Build order, each step type-checked with `npm run build`:
- Step 1: `api.changePassword` + `useAuth().changePassword` (AC-4, AC-6).
- Step 2: `change-password-dialog.tsx` (AC-1, AC-2, AC-3, AC-5).
- Step 3: the header button and `onChangePassword` wiring through `board.tsx` and `App.tsx` (AC-1, AC-6).
- Verification: `npm run build` (`tsc -b` + vite build) passes. The reviewer checks the diff against TSD S-0005.02 and Grounding conventions 3–5 plus the browser-storage Hard Rule. The e2e AC (AC-7) belongs to the 0006 Cypress suite, not to this task.
**PR will contain:**
- `frontend/src/lib/api.ts`, `frontend/src/hooks/use-auth.ts`, `frontend/src/components/board.tsx`, `frontend/src/App.tsx`
- new `frontend/src/components/change-password-dialog.tsx`
- no backend changes and no test files
**Open questions / ambiguities:** (MUST be resolved before execution)
- None blocking. Three notes for the approver:
  - While a request is in flight, "Cancel" is disabled and Escape and the overlay don't close the dialog. The TSD only says the fields and submit are disabled. This keeps the success and failure toasts tied to a dialog that is still open.
  - If the session can't be refreshed, `authedFetch` returns the 401 after `clearSession` has already signed the user out, so `changePassword` still throws and its error toast shows briefly over the login screen. This matches how other bearer calls behave today, and the TSD says the existing session-expired handling applies. Nothing extra is planned.
  - `board.tsx` already calls `api.exportTasksCsv()` directly, which is an existing deviation from Convention 3. This task doesn't touch it or add any other direct `api.*` call from a component.
**Path:** L (lean, default)
**Escalation signals hit (≥2 → R):** security (a credential change and access-token handling in the client). That's 1 signal, so L.
**If overriding R→L:** n/a
- [ ] Refactor pass done (on green; tests unchanged) — before PR
