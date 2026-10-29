---
approved_by: "Pramesh Karmacharya"
approved_at: "2026-10-02"
approved_sha256: "89aaee05fd9821e079ed21cf6f007379f470ea724686cab5678cf5a9a4ead26c"
---
## Task T-auth-h4t16t — Seed default user from config
**Parent:** story S-0003.01 · feature 0003-master-auth (docs/features/0003-master-auth/ — its PRD + TSD)
**Slice:** `users` table + output schema, password hashing, auth settings in `Settings` (JWT + seed vars, `.env.example`, docker-compose), idempotent seed step at startup.
**Acceptance criteria:**
- [ ] AC-1 [invariant]: A hashed password is not equal to the plaintext, verifies against the plaintext, and rejects a wrong password.
- [ ] AC-2 [behavior]: Running the seed step on an empty `users` table with seed settings set produces exactly one active user with that (lowercased) email.
- [ ] AC-3 [behavior]: Running the seed step again leaves exactly one user and the stored hash unchanged.
- [ ] AC-4 [behavior]: With either seed setting empty, the seed step creates nothing and raises no error.
- [ ] AC-5 [invariant]: Seed credentials and JWT secret are read from `Settings`/env only; `.env.example` holds placeholders.
**End-to-end AC:** AC-6 [e2e] — The backend startup path runs the seed (with an empty `users` table, importing/starting the app yields the seeded user). Login-level proof lands in T-auth-cs6x3u.
**Tests:** AC-2, AC-3, AC-4, AC-1, AC-6  ← ordered; first = tracer bullet (AC-5 verified at review — config, no runtime surface)
**Test scope:** backend/tests/T-auth-h4t16t/
**Done =** reviewable PR, all tests pass, links to chain. One PR per task (default).
