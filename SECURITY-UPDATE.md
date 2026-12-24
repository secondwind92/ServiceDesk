# Security update

Apply over existing project. Keep .env, .gitignore and database volume. Existing database password must initially match the old configuration; rotate it separately using ALTER ROLE and update .env together. Generate JWT_SECRET with Python secrets.token_hex(32). Rebuild with docker compose up --build -d. Existing sessions must sign in again.

Rate limiting is per client IP, per process, ten attempts per minute; not a distributed production limiter. Password changes invalidate old tokens. Sign-out remains client-side only. CORS and API URL are configurable. Existing employee ownership, migrations, full integration tests and deployment security remain outstanding. Never publish .env or database backups.
