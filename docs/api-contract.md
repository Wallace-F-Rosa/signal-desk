# Message service API contract

Chosen resource paths use the `/api` prefix. Study-guide examples that show
bare `/messages` describe the same use case; Signal Desk implements
`/api/messages`.

Base URL (local): `http://localhost:8000`

CORS allows `http://localhost:4200` and `http://127.0.0.1:4200` for `GET` and
`POST` with `Content-Type`.

---

## `GET /health`

Process liveness. Does not check PostgreSQL.

| | |
|--|--|
| Success | `200` |
| Body | `{"status":"ok"}` |

---

## `GET /ready`

Dependency readiness. Runs `SELECT 1` against PostgreSQL.

| | |
|--|--|
| Success | `200` — `{"status":"ready"}` |
| Database unavailable | `503` — `{"detail":"Database is unavailable"}` |

`/health` and `/ready` can disagree when the process is up and PostgreSQL is down.

---

## `POST /api/messages`

Create and persist a message.

**Request**

| Header | Value |
|--------|-------|
| `Content-Type` | `application/json` |

```json
{"text":"hello"}
```

| Field | Rules |
|-------|-------|
| `text` | Required string; trimmed; min length 1 after trim; max length 5000 |

**Responses**

| Status | When | Body |
|--------|------|------|
| `201` | Created | `{"id":42,"text":"hello","created_at":"<iso-8601>","status":"sent"}` |
| `422` | Validation failed (missing, blank, or overlength `text`) | FastAPI validation error document |
| `503` | Database write failed | `{"detail":"Unable to save message"}` |

---

## `GET /api/messages`

List messages ordered by `created_at` ascending, then `id` ascending.

**Responses**

| Status | When | Body |
|--------|------|------|
| `200` | Success | JSON array of message objects (may be empty `[]`) |
| `503` | Database read failed | `{"detail":"Unable to load messages"}` |

Message object shape:

```json
{
  "id": 1,
  "text": "hello",
  "created_at": "2026-12-07T12:00:00Z",
  "status": "sent"
}
```

---

## Other status codes

| Status | When |
|--------|------|
| `404` | Unknown path (for example `/does-not-exist`) |
| `405` | Unsupported method on a known path |

Clients should treat status codes and JSON bodies as the contract. Do not parse
human-readable log lines to decide success or failure.
