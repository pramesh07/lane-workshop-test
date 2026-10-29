---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-12"
approved_sha256: "84bb598a71ac8000a7d82976f38f4ab2ef15ce1eb4a30c13ad418ec0955e84ed"
---
## Task T-change-password-2f54bj — Change-password dialog on the board
**Parent:** story S-0005.02 · feature 0005 (docs/features/0005-enhancement-change-password/ — its PRD.md + TSD.md)
**Slice:** `api.changePassword(currentPassword, newPassword)` in `lib/api.ts` (through the bearer-authenticated path with refresh-and-retry, credentials included so the new cookie is stored, new access token kept in module memory, readable error messages), `useAuth().changePassword` (stays `authenticated`), a new `change-password-dialog.tsx` feature component from existing `ui/` primitives, and a "Change password" button in the board header wired from `App.tsx` as a prop (like `onLogout`).
**Acceptance criteria:**
- [ ] AC-1 [behavior]: The board header shows a "Change password" button next to "Log out". It opens a dialog (role `dialog`, title "Change password") with `type=password` fields labelled "Current password" (`autocomplete=current-password`), "New password", and "Confirm new password" (`autocomplete=new-password`), a "Cancel" button, and a "Change password" submit button, matching the login and register forms' look.
- [ ] AC-2 [behavior]: A confirm mismatch, a new password under 8 characters, or a new password equal to the current one shows an error toast and sends no request; the dialog stays open with the values kept.
- [ ] AC-3 [behavior]: While submitting, the submit button and fields are disabled, so a double click sends one request. On success the dialog closes, the fields clear, a "Password changed" success toast shows, and the user stays on the board, still signed in (also after a reload).
- [ ] AC-4 [behavior]: On failure an error toast shows the server's `detail` when it's a string (the 400 message as-is), or "Please check your new password" when it isn't (the 422 shape) or the request can't be sent, never `[object Object]`. The dialog stays open with the entered values. If the session can't be refreshed, the existing session-expired handling signs the user out.
- [ ] AC-5 [behavior]: Closing the dialog by "Cancel", the close button, or Escape clears all three fields. Log out, task actions, and the login and register forms don't change.
- [ ] AC-6 [invariant]: Components reach the change only through `useAuth`; `useAuth` is the only caller of `api.changePassword`; the access token stays in `api.ts` module memory (no browser storage); confirm-password is never sent; `ui/` holds only primitives; `@/` imports.
**End-to-end AC:** AC-7 [e2e] — Log in → open "Change password" → change it → stay on the board → log out → the old password is refused → the new one signs in. Covered by the QA track's Cypress flow (feature 0006-acceptance-change-password, TC-01–TC-13 in `qa-automation/`), not by tests in this task.
**Tests:** N/A — integration: frontend-only wiring; the stakeholder ruled out frontend tests for this feature on 2026-10-12 (PRD 0005 testing scope) because the QA track's Cypress acceptance suite (0006-acceptance-change-password) covers the UI. Verified by review against TSD S-0005.02 plus the `npm run build` type check.
**Test scope:** none (no automated tests in this task)
**Done =** reviewable PR, all tests pass, links to chain. One PR per task (default).
