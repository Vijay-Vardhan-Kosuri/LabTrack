# Authentication Flow

1. **Login (`POST /api/v1/auth/login/`)**:
   - Validates email and password.
   - Enforces account lockout (`LOGIN_ATTEMPTS_LIMIT` / `LOGIN_LOCKOUT_DURATION`).
   - Logs every attempt (success or failure) in `LoginHistory` with client IP and User-Agent.
   - Issues short-lived JWT Access Token (30 min) and Refresh Token (7 days).
2. **Token Refresh (`POST /api/v1/auth/token/refresh/`)**:
   - Rotates refresh tokens (`ROTATE_REFRESH_TOKENS = True`) and blacklists prior tokens (`BLACKLIST_AFTER_ROTATION = True`).
3. **Logout (`POST /api/v1/auth/logout/`)**:
   - Blacklists the active refresh token immediately.
4. **Password Reset (`POST /api/v1/auth/password-reset/` & `/confirm/`)**:
   - Generates time-limited single-use `PasswordResetToken`.
