# Database and service boundaries (Milestone 3)

## Boundary

```text
Angular -> FastAPI endpoint -> SQLAlchemy session -> PostgreSQL
```

The browser never receives database credentials or SQL. Schema changes are
versioned with Alembic under `messages/migrations/`.

## Messages schema

Table: `messages`

| Column | Type | Notes |
|--------|------|-------|
| `id` | integer, primary key, autoincrement | Surrogate identifier |
| `text` | text, not null | Non-blank after trim (`CHECK (length(trim(text)) > 0)`) |
| `created_at` | timestamptz, not null | Default `CURRENT_TIMESTAMP` |
| `status` | varchar(32), not null | Default `'sent'` |

### Indexes

| Index | Columns | Why |
|-------|---------|-----|
| Primary key | `id` | Point lookups and uniqueness |
| `ix_messages_created_at_id` | `(created_at, id)` | Supports `ORDER BY created_at ASC, id ASC` for `GET /api/messages` |

## Applying migrations

From `messages/`:

```bash
uv sync
uv run alembic upgrade head
```

Do **not** rely on API startup to create tables. Run migrations before starting
the service against an empty database.

## Transaction behavior

Create path (`POST /api/messages`):

```text
begin (implicit) -> INSERT ... RETURNING -> commit
                                 \-> rollback on SQLAlchemyError -> HTTP 503
```

If the API process exits after `INSERT` but **before** `commit`, PostgreSQL
discards the uncommitted transaction. The row is not durable. Clients that did
not receive `201` should not assume the message was stored; retrying create is
safe for this learning API (it may insert a duplicate message text).

List path (`GET /api/messages`) is read-only and does not commit writes.

Sessions are closed when the request finishes (`get_session` finally block).

## Backup and restore exercise

Recorded against Docker Compose Postgres (`postgres` / `postgres` /
`signal_desk`). Run from the repository root with Compose available.

### 1. Backup

```bash
docker compose up -d postgres
docker compose exec -T postgres pg_dump -U postgres -d signal_desk -Fc -f /tmp/signal_desk.dump
docker compose cp postgres:/tmp/signal_desk.dump ./signal_desk.dump
```

### 2. Simulate loss

```bash
docker compose exec -T postgres psql -U postgres -d signal_desk -c "TRUNCATE messages RESTART IDENTITY;"
docker compose exec -T postgres psql -U postgres -d signal_desk -c "SELECT count(*) FROM messages;"
```

Expected after truncate: `0`.

### 3. Restore

```bash
docker compose cp ./signal_desk.dump postgres:/tmp/signal_desk.dump
docker compose exec -T postgres pg_restore -U postgres -d signal_desk --clean --if-exists /tmp/signal_desk.dump
docker compose exec -T postgres psql -U postgres -d signal_desk -c "SELECT count(*) FROM messages;"
```

Expected: row count matches the backup. Delete local `signal_desk.dump` when
finished so dumps are not committed.

### Exercise note (2026-12-07)

Docker was not available in the assessment shell used for this milestone write-up,
so the commands above are the authoritative procedure. Re-run them locally and
attach the `count(*)` before/after outputs when verifying recoverability on your
machine.
