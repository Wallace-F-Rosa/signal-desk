# Signal Desk Milestone Status

Assessment date: 2026-12-07

## Current state

Signal Desk has **Milestones 0–3 complete**. Next learning work starts at
Milestone 4 (Docker fundamentals for Angular and FastAPI).

The implemented request path is:

```text
Browser -> Angular -> HTTP/REST -> FastAPI -> PostgreSQL
```

## Milestone evaluation

### Milestone 0: Establish the mental model

**Status: Complete**

- The three components and their responsibilities are documented in
  `ARCHITECTURE.md`.
- The browser is separated from PostgreSQL by the API service.
- The submit, persist, and retrieve use case is documented as
  `POST/GET /api/messages`.
- Angular state is identified as transient; PostgreSQL is identified as durable
  storage.
- Verified 2026-12-07 against the running request path and architecture doc.

### Milestone 1: Linux, networking, and troubleshooting

**Status: Complete**

- PostgreSQL can be run through Docker Compose.
- FastAPI can be run locally on port 8000 via `uv run fastapi run src/main.py`.
- `GET /health` is implemented.
- Local setup docs point at the correct app entry module.
- Symptom → evidence for connection refused, timeout, 404, 500/503, and stopped
  service checks is recorded in `docs/troubleshooting-evidence.md`.

### Milestone 2: HTTP and REST contract

**Status: Complete**

- `GET /health` reports process health.
- `GET /ready` reports PostgreSQL readiness.
- `POST /api/messages` creates a message and returns 201.
- `GET /api/messages` lists messages.
- Pydantic validation rejects blank or overlength message text.
- Database failures return HTTP 503 with a response detail.
- CORS is configured for the local Angular origin.
- `/api/messages` is documented as the chosen contract in `docs/api-contract.md`
  and `ARCHITECTURE.md`.
- Backend HTTP contract tests cover health, ready, create/list, validation, and
  503 database failures (`messages/tests/test_api_contract.py`).
- Angular title, message service, and UI load/submit/error tests pass.

### Milestone 3: Database and service boundaries

**Status: Complete**

- `messages` table fields: `id`, `text`, `created_at`, `status`.
- Database URL is environment-driven.
- Creates commit explicitly and roll back on database errors.
- Alembic `script_location` points at `messages/migrations/` and uses
  `DATABASE_URL`.
- Initial revision `20261207_0001` creates the table plus
  `ix_messages_created_at_id`.
- Runtime `CREATE TABLE IF NOT EXISTS` / `init_db` startup bootstrap removed.
- Schema, indexes, transaction boundary, and backup/restore procedure are in
  `docs/database.md`.
- Migration and rollback coverage added in `messages/tests/test_schema_migration.py`.

## Milestones not yet started

- Milestone 4: Docker fundamentals for the Angular and FastAPI components
- Milestone 5: reproducible development and testing quality gates
- Milestone 6: Kubernetes fundamentals
- Milestone 7: GitHub Actions and CI/CD
- Milestone 8: security and supply chain
- Milestone 9: observability and reliability
- Milestone 10: operations and recovery
- Milestone 11: cloud deployment
- Milestone 12: asynchronous communication patterns

## Verification state

- Angular unit tests: 7 passed.
- Backend tests: 14 passed.

## Next concrete milestone work

1. Package Angular and FastAPI as container images (Milestone 4).
2. Run the three components together with Compose on an application network.
3. Practice the Milestone 4 break/diagnose cases from the study guide.
