## TSD S-0003.01 — Default user is seeded  (PRD §S-0003.01)
| Aspect | Spec |
|--------|------|
| Interfaces | No new HTTP surface. A seeding step runs during backend startup, after tables are created. The way the app reads seed config from `Settings` must let tests override it. |
| Data / State | New `users` table: `id` (UUID PK), `email` (unique, not null, stored lowercased), `password_hash` (not null), `is_active` (bool, default true), `created_at`. A user's public output shape is `{id, email}`, defined as a schema separate from the ORM model. |
| Behavior | If both seed settings are set and no user with that email exists (case-insensitive), the step creates the user with a one-way, salted, adaptive hash of the password. If the user exists, it does nothing: no duplicate, no password change. If either seed setting is empty, it skips without error and logs a warning. Running it twice is safe. |
| Access | Internal to startup. Not exposed over HTTP. |
| Boundaries | none |
| Tests | **unit:** hashing a password gives a value that isn't the plaintext and verifies against it; a wrong password doesn't verify. **integration:** seeding on an empty `users` table creates 1 user, and seeding again leaves 1 user with an unchanged hash; with the seed settings empty, nothing is created and no error is raised. **e2e:** with the table empty, run the seed and then `POST /api/auth/login` with the seed credentials returns 200. |
