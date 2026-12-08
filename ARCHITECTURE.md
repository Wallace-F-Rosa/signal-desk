# Signal Desk architecture (v0)

![Current architecture for messages](docs/message%20rest.png)

## Request path

```text
Browser -> Angular (signal-interface) -> HTTP/REST -> FastAPI (message-service) -> PostgreSQL
```

## Web interface (Angular)

Responsibilities:

- Present the user interface for composing and viewing messages
- Hold only transient client-side state (form input, loading/error flags, in-memory list)
- Call the message service over HTTP; never connect to PostgreSQL directly

Keeping credentials and SQL off the browser avoids leaking database access and removes an uncontrolled write path into storage.

## Message service (FastAPI)

Responsibilities:

- Own the API contract, validation, and business logic
- Persist and retrieve messages in PostgreSQL
- Expose process and dependency health separately from the message API

Primary use case:

| Method | Path | Purpose |
|--------|------|---------|
| `POST` | `/api/messages` | Create a message and persist it |
| `GET` | `/api/messages` | List previously sent messages |
| `GET` | `/health` | Process liveness (no database check) |
| `GET` | `/ready` | Dependency readiness (PostgreSQL reachable) |

The `/api` prefix is the chosen versioned contract for message resources. Study-guide examples that show bare `/messages` refer to the same use case.

## PostgreSQL

Responsibilities:

- Durable storage for messages (`id`, `text`, `created_at`, `status`)
- Survive API process restarts; Angular state does not

## Transient vs durable

| Location | What lives there | Durability |
|----------|------------------|------------|
| Angular | Draft text, UI loading/error state, fetched list copy | Transient |
| FastAPI process | Request handling, open DB sessions | Transient |
| PostgreSQL | Committed message rows | Durable |
