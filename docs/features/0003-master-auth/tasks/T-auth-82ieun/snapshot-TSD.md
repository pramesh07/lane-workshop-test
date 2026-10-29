## TSD S-0003.05 — Log out  (PRD §S-0003.05)
| Aspect | Spec |
|--------|------|
| Interfaces | **Backend:** `POST /api/auth/logout`, which takes no body and reads the `refresh_token` cookie. It always returns **204** and clears the cookie. **Frontend:** a logout control in the board header, exposed through the auth hook. |
| Data / State | `refresh_tokens`: sets `revoked_at` on the presented `jti`, if it exists and isn't already revoked. |
| Behavior | **Backend:** a valid cookie gets its token revoked. A missing, invalid, or already revoked cookie is still a 204, with no error. **Frontend:** logout calls the endpoint, clears the in-memory access token whatever the response, and shows the login screen. |
| Access | Public, so a stale or expired session can always log out. |
| Boundaries | none |
| Tests | **integration (backend):** login → logout gives 204, a cleared cookie, and a revoked row; logout with no cookie gives 204; logging out twice gives 204 both times. **e2e (backend):** login → logout → refresh with the pre-logout cookie gives 401. **Frontend: no automated tests**, verified by human review. |
