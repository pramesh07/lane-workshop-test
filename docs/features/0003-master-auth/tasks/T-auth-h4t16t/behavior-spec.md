# Behavior Spec — T-auth-h4t16t: Seed default user from config
> Source: task card ACs + docs/features/0003-master-auth/tasks/T-auth-h4t16t/snapshot-TSD.md
> One test at a time. B-1 = tracer bullet. Never write B-N+1 before B-N is GREEN.
> Fill a behavior's Given/When/Then JUST BEFORE you `lane red` it — `lane red` checks
> only the behavior it's about to prove, so later B-N may stay stubs until their turn.
> B-N below seed from the card's drivable ACs (behavior / e2e) — a starting point, not
> final. One AC may be several behaviors (split it); the Critic may surface more (add
> them). B-numbering is the Coordinator's, not fixed by AC count. Invariant /
> non-functional ACs are not RED→GREEN cycles — any are listed in their own section.

## B-1 (tracer bullet): AC-2 [behavior]: Running the seed step on an empty `users` table with seed settings set produces exactly one active user with that (lowercased) email.
- Given: the `users` table is empty
- When: seeding with `"  Admin@Example.com "` / `"s3cret-pass"`
- Then: exactly one user exists, with email `admin@example.com`, active; its stored hash != `s3cret-pass`, verifies against `s3cret-pass`, and rejects `wrong`

## B-2: AC-3 [behavior]: Running the seed step again leaves exactly one user and the stored hash unchanged.
- Given: the seed has already run once for `admin@example.com`
- When: seeding again with the same email (and a different password)
- Then: still exactly one user, and its stored hash is unchanged

## B-3: AC-4 [behavior]: With either seed setting empty, the seed step creates nothing and raises no error.
- Given: the `users` table is empty
- When: seeding with an empty email, and separately with an empty password
- Then: no user is created and no exception is raised

## B-4: AC-6 [e2e]: The backend startup path runs the seed.
- Given: the `users` table is empty and `settings.seed_user_email` / `seed_user_password` are overridden
- When: the app's startup runs (entering `TestClient(app)` as a context manager)
- Then: the seeded user exists in the database

## Invariants & non-functional ACs (NOT RED→GREEN cycles)
> Not standalone behaviors to drive. An invariant this task introduces is asserted in
> the test of the behavior above that creates it (state which), at that behavior's RED —
> alone it would pass at RED. `lane red --regression` is only for one that held before
> this task. Non-functional ACs are validated out-of-band (load test, etc.).
- AC-1 [invariant]: A hashed password is not equal to the plaintext, verifies against the plaintext, and rejects a wrong password. — coverage: asserted in the B-1 test
- AC-5 [invariant]: Seed credentials and JWT secret are read from `Settings`/env only; `.env.example` holds placeholders. — coverage: config-only, checked at review (no runtime surface)

