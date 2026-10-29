---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-12"
approved_sha256: "e036346a77c27a771430d67bbc575e81fbe6ac628456d988992a31eff180cbda"
---
# TSD 0005 — Change password (signed-in user)
> Behavior + contracts ONLY. Never name the library/method/pattern (over-spec = defeats spec-first).
> One section per PRD story. Critic anchors to this as the external executable spec.
> Story IDs are S-0005.nn — the 0005 prefix is what resolves this folder (docs/features/0005-*/),
> so the `## TSD S-0005.nn` header below must match the story ID exactly.

**Grounding:** These are the constraints this TSD follows:
- **From BLUEPRINT and CONSTITUTION:**
  - Routers do HTTP only and call `app/crud.py` for all persistence and commits. The new
    route reuses the existing current-user dependency, password check, and token-issuing
    path rather than adding parallel ones.
  - Request and response shapes live in `app/schemas.py`, separate from the ORM models. The
    change-password response reuses the existing token response shape. The new-password
    length rule is the one `RegisterIn` already enforces, shared rather than copied.
  - Passwords are hashed and checked only through `app/security.py`. No password or hash
    appears in any response or log line.
  - The access token lives in `frontend/src/lib/api.ts` module memory. The refresh token
    lives only in the `httpOnly` cookie scoped to `/api/auth`.
  - Components reach auth only through `useAuth`, which is the only caller of the auth
    functions in `lib/api.ts`. Shared UI primitives stay in `components/ui/`, and feature
    components go directly under `components/`.
  - No new tables or columns. `users.password_hash` and `refresh_tokens.revoked_at` are
    enough, and `create_all` stays the only schema mechanism.
- **From the PRD's decisions:** current password required, `400` (not `401`) for a wrong
  current password, new password of 8 characters to 72 bytes that differs from the current
  one, every prior refresh token revoked while the current browser gets fresh tokens,
  backend pytest only, and the UI's `e2e` covered by the QA track's Cypress flow.

**Boundary-rule change:** `/api/auth/change-password` is the first `/api/auth` write route
that requires an access token (`/me` is the only other protected one, and it is read-only).
`BLUEPRINT.md` gets this in the post-landing fold, not during the feature.

**No new config.** The change uses the existing token lifetimes, cookie settings, and JWT
secret from `Settings`.

---

## TSD S-0005.01 — Change password over the API  (PRD §S-0005.01)
| Aspect | Spec |
|--------|------|
| Interfaces | `POST /api/auth/change-password`, header `Authorization: Bearer <access token>`, JSON body `{current_password: string, new_password: string}`. Unknown extra fields are ignored. **200** returns the same body as login, `{access_token, token_type: "bearer", expires_in}`, and sets the same `refresh_token` cookie as login (`HttpOnly; SameSite=Lax; Path=/api/auth; Max-Age=<refresh lifetime>`, plus `Secure` when configured). **400** returns `{detail: "Current password is incorrect"}`. **401** returns the same body and `WWW-Authenticate: Bearer` header as the other protected routes. **422** uses the API's standard validation-error shape. |
| Data / State | `users`: on success, updates the caller's `password_hash` only. No other column or row changes. `refresh_tokens`: on success, sets `revoked_at` on every row of the caller that isn't already revoked, then inserts one row for the newly issued refresh token. Rows of other users are untouched. On any non-200 outcome nothing is written. The success writes are all-or-nothing: the password is never left changed while the pre-change refresh tokens still work, and pre-change tokens are never revoked without the password changing. |
| Behavior | **Authenticate first:** a missing, malformed, expired, wrongly-signed, or refresh-type token, or a token for an unknown or inactive user → 401, before the body is looked at. **Validate** (any failure → 422, nothing written): both fields are present and are strings; `current_password` is non-empty; `new_password` is at least 8 characters and at most 72 bytes when UTF-8 encoded (the same rule and limits as registration); `new_password` is not exactly equal to `current_password`. **Re-authenticate:** if `current_password` doesn't match the caller's stored hash → 400. The stored hash and all refresh tokens stay as they were. **Success:** store a one-way, salted, adaptive hash of `new_password` (never the plaintext), revoke all of the caller's prior refresh tokens (including the one in this request's cookie, if any), then issue a new access token and refresh cookie exactly as a successful login would. After success: `POST /api/auth/login` with the new password → 200 and with the old password → 401; `POST /api/auth/refresh` with any pre-change cookie → 401 (and clears the cookie, per TSD 0003); refresh with the cookie from this response → 200; the returned access token works on `GET /api/auth/me` and `/api/tasks`. Access tokens issued before the change keep working until they expire (accepted in the PRD). A backend restart doesn't reset a seeded user's changed password. |
| Access | A caller with a valid access token, changing only their own password. There's no way to name another user. |
| Boundaries | Clock (token issue, expiry, and `revoked_at`), injected as in TSD 0003. |
| Tests | **unit:** the new-password rule: rejects 7 characters, accepts 8, accepts exactly 72 bytes, rejects 73 bytes (including a multi-byte case under 72 characters but over 72 bytes); rejects a new password equal to the current one; accepts one that differs only in case. **integration:** log in, change → 200, body shape, cookie attributes; stored hash differs from before and isn't the plaintext; body has no `password`, `current_password`, `new_password`, or `password_hash` key. Login with new password → 200, with old → 401. Wrong current password → 400 with the exact `detail`, hash unchanged, refresh tokens unchanged (the pre-request cookie still refreshes). Each 422 case (missing field, non-string, too short, too long, same as current, non-JSON body) → 422, hash unchanged. No token, malformed header, expired token (via the clock), refresh token used as bearer, and inactive user → 401, hash unchanged. Revocation: give the user two refresh tokens (two logins) and give a second user one; after the change both of the first user's old cookies → 401 on refresh, the new cookie → 200, the second user's cookie → 200. Seeded user: change the password, re-run the seed, and the new password still logs in. **e2e:** over the HTTP client against the real app and Postgres, with two separate cookie jars: log in as the same user in both, change the password from the first, then the second jar's refresh → 401, the first jar's refresh → 200, login with the new password → 200, login with the old → 401, and `POST /api/tasks` then `GET /api/tasks` with the new access token succeed. |

## TSD S-0005.02 — Change-password dialog  (PRD §S-0005.02)
| Aspect | Spec |
|--------|------|
| Interfaces | **`lib/api.ts`:** a new `changePassword(currentPassword, newPassword)` that posts to `/api/auth/change-password` through the existing bearer-authenticated path (so an expired access token is refreshed and the request retried once, as for `/api/tasks`), with credentials included so the new refresh cookie is stored. On success it replaces the access token in module memory. On failure it throws an `Error` whose message is readable text (see Behavior). **`useAuth`:** gains `changePassword(currentPassword, newPassword)`. It stays `authenticated` with the same user on success, and remains the only caller of the auth functions in `api.ts`. **New `change-password-dialog.tsx`** feature component in `frontend/src/components/`, built from the existing `ui/` primitives (Dialog, Label, Input, Button). The board header gets a "Change password" button next to "Log out". The board receives the change action from `App.tsx` as a prop, the same way it receives `onLogout`. |
| Data / State | In-component state only: open/closed, the three password fields, and a submitting flag. The confirm value is never sent to the API. Nothing goes to browser storage. |
| Behavior | **Accessible names** (the QA track queries by role and label): the header button and the dialog's submit button are buttons named "Change password"; the dialog has the role `dialog` and the title "Change password"; the fields are labelled "Current password", "New password", and "Confirm new password", all `type=password`, with `autocomplete=current-password` on the first and `autocomplete=new-password` on the other two; there is a "Cancel" button. **Before sending:** if confirm differs from new, the new password is under 8 characters, or the new password equals the current one, show an error toast and send no request. **While submitting:** the submit button and fields are disabled, so a double click sends one request. **On success:** close the dialog, clear all three fields, show the success toast "Password changed", and stay on the board, still signed in. **On failure:** show an error toast and keep the dialog open with the entered values. The toast text is the server's `detail` when it's a string (so the 400 message shows as-is). When `detail` isn't a string (the 422 validation shape), or the request can't be sent, show a fixed readable message, such as "Please check your new password", never a raw object or `[object Object]`. If the session can't be refreshed, the existing session-expired handling applies (signed out to the login screen). **Cancel / close** (button, Escape, or overlay) clears all three fields. Log out, task actions, and the login and register forms don't change. |
| Access | A signed-in user on the board. |
| Boundaries | none |
| Tests | **No frontend tests in this feature** (stakeholder decision). The PRD's `e2e` AC (S-0005.02 AC-5) is covered by the QA (acceptance) track's Cypress flow in `qa-automation/`, which queries the accessible names above. At review: check the diff against this section and the Grounding conventions (no `api.*` calls from components, no browser storage, `@/` imports). The type check (`tsc -b` via `npm run build`) must pass. |
