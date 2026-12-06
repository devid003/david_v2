# ZIP2 — Standalone Member Website (first functional extraction)

## Deploy to Render
1. Extract this ZIP and put its files in a **separate GitHub repository** (do not overwrite the original bot/dashboard repo).
2. Render → New → Web Service → connect that repository.
3. Runtime Python; build `pip install -r requirements.txt`; start `uvicorn main:app --host 0.0.0.0 --port $PORT`.
4. Add environment variables:
   - `DATABASE_URL`: same PostgreSQL/Neon database URL used by the existing project (shared schema).
   - `SESSION_SECRET`: random secret, 32+ chars (use a password manager / secret generator).
   - `COOKIE_HTTPS=true`.
5. Deploy and test `/health`, login, and `/portal`.

## Scope / known gaps (honest status)
- This is a working standalone **login + portal shell** using the source project's `db.py`, existing PBKDF2 password format, active member records, published videos and resources.
- It intentionally does not expose admin routes or Discord bot startup/imports.
- Signup/redeem-code consumption, Discord membership/approval checks, one-device fingerprint enforcement, ban revocation, full prompt/voiceover/video generation APIs and activity logging are **not yet ported**. Do not switch production traffic until those protections/features are integrated and tested. Keep the original service running during staging.
- It uses the same database schema and DB URL; do not point it at an empty database. Shared database means migrations/schema compatibility matter.
- Before production, set `SESSION_SECRET` and rotate it if disclosed. Never commit `.env` or secrets.
