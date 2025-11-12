> Note: In a production deployment you might prefer using an independent scheduler (Kubernetes CronJob, Airflow, or Celery Beat). This implementation demonstrates how to schedule cleanup via Celery Beat.

---

## Notes & Simplifications

* For simplicity, user verification uses a randomly generated `verification_code` saved on the user model and printed to the app console (see `app/services/email.py`). In production:

  * Use signed verification tokens (e.g. JWT or time-limited signed URLs) rather than storing raw codes in DB.
  * Use real email provider or SMS gateway.

* I included automatic table creation at startup (`Base.metadata.create_all`) for convenience. For production use Alembic migrations; scaffolding included in the repo but not populated here.

* Refresh tokens are implemented as JWTs with a longer expiration. For revocation support, keep refresh tokens in DB or a revocation list.

* Celery is configured to run cleanup periodically. For local testing you can run `celery -A app.tasks.celery_app.celery worker --loglevel=info` and `celery -A app.tasks.celery_app.celery beat --loglevel=info` (or use docker-compose that starts them).

* All endpoints have `summary` and `description` fields (see routers).

---

## How to run (development)

1. Copy `.env.example` to `.env` and set `SECRET_KEY` (and any other values as needed).
2. Build and run with Docker Compose:

```bash
docker-compose up --build
```

3. Open `http://localhost:8000/docs` to view Swagger UI.

4. Register a user (POST `/auth/signup`). The verification code will appear in the app logs/console.

5. Verify using POST `/auth/verify?email=...&code=...`.

6. Login with `grant_type=password` (use OAuth2PasswordRequestForm) at `/auth/login` to obtain access and refresh tokens.

---

## What else I'd implement with more time

* Proper Alembic migration files + CI pipeline to run migrations.
* Email provider integration and templates, and rate-limiting for verification sends.
* Refresh token storage and revocation.
* Unit and integration tests.
* Docker healthchecks and readiness probes.
* RBAC beyond simple string role checks (policy-based access control).
