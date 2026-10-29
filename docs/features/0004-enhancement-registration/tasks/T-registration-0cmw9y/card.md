---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-05"
approved_sha256: "552c816412fe2dab7fbcc5016e78bce8689bb4bd1b9fb9cf8a1fdcc4dc33d700"
---
## Task T-registration-0cmw9y — Reject duplicate and invalid sign-ups
**Parent:** story S-0004.01 · feature 0004 (docs/features/0004-enhancement-registration/ — its PRD.md + TSD.md)
**Slice:** on `POST /api/auth/register` (from T-registration-9x89n7): email normalisation + shape rules and the password length limits in the request schema (422), the duplicate-email check (409), and mapping a unique-constraint race to 409 instead of a 500. Nothing is written on any rejection.
**Acceptance criteria:**
- [ ] AC-1 [behavior]: Registering an email that already exists, ignoring case and surrounding whitespace (`Admin@Example.com ` vs stored `admin@example.com`), returns 409 `{detail: "An account with this email already exists"}`; the user count is unchanged and the existing user's password hash is unchanged. Applies to an inactive existing user too.
- [ ] AC-2 [behavior]: Each invalid email returns 422 with nothing written: empty, no `@`, two `@`, empty local part, a domain with no `.`, a domain with an empty label (`a@b.`, `a@.b`), inner whitespace, longer than 320 characters.
- [ ] AC-3 [behavior]: Password limits return 422 with nothing written: 7 characters rejected, 8 accepted; exactly 72 UTF-8 bytes accepted, 73 bytes rejected, including a multi-byte password under 72 characters but over 72 bytes.
- [ ] AC-4 [behavior]: A missing email or password, a non-string field, or a non-JSON body returns 422.
- [ ] AC-5 [invariant]: A duplicate that gets past the existence check and hits the database's unique constraint (a concurrent registration) returns 409, never a 500, and leaves exactly one user with that email.
**End-to-end AC:** AC-6 [e2e] — Over the HTTP client against the real app and Postgres: register an email → 201; register it again with different case and padding → 409; then log in with the first password → 200 (the existing account is intact).
**Tests:** AC-1, AC-6, AC-2, AC-3, AC-4, AC-5  ← ordered; first = tracer bullet
**Test scope:** backend/tests/T-registration-0cmw9y/
**Done =** reviewable PR, all tests pass, links to chain. One PR per task (default).
