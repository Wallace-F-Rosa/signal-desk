# Troubleshooting evidence (Milestone 1)

Recorded on 2026-12-07 against a local Windows host. Commands use `curl.exe`
and `netstat` so PowerShell does not alias `curl` to `Invoke-WebRequest`.

Start the API with:

```bash
cd messages
uv run fastapi run src/main.py --host 0.0.0.0 --port 8000
```

Healthy baseline:

```bash
curl.exe -i http://127.0.0.1:8000/health
```

Expected:

```http
HTTP/1.1 200 OK
{"status":"ok"}
```

---

## Connection refused

**Setup:** API process not running; nothing listening on port 8000.

**Commands:**

```bash
curl.exe -i --connect-timeout 2 http://127.0.0.1:8000/health
netstat -ano | findstr ":8000"
```

**Evidence captured:**

```text
curl: (7) Failed to connect to 127.0.0.1:8000 after 0 ms: Could not connect to server
(no listeners on :8000)
```

**Next evidence:** confirm whether a process should be listening (`ps` / Task Manager /
`Get-Process`), then start the API and re-check `/health`.

---

## Request timeout

**Setup:** destination that does not accept the TCP connection promptly
(non-listening / filtered address).

**Command:**

```bash
curl.exe -i --connect-timeout 2 --max-time 3 http://172.217.255.255:9/
```

**Evidence captured:**

```text
curl: (28) Connection timed out after 2003 milliseconds
```

**How this differs from refused:** refused fails immediately (nothing listening
locally). Timeout means packets are not answered in time — firewall, wrong host,
or a hung remote peer. Next evidence: traceroute/route, firewall rules, and
whether the intended process is alive and listening.

---

## HTTP 404

**Setup:** API running; request a path that is not part of the contract.

**Command:**

```bash
curl.exe -i http://127.0.0.1:8000/does-not-exist
```

**Expected evidence:**

```http
HTTP/1.1 404 Not Found
```

Body is FastAPI's JSON `{"detail":"Not Found"}`.

**Next evidence:** compare the requested path with the contract
(`GET /health`, `GET /ready`, `GET|POST /api/messages`). A 404 means the process
accepted TCP and HTTP; the route is wrong, not that the service is down.

---

## HTTP 500 vs current 503 database failures

The message service maps database failures to **HTTP 503**, not 500:

```bash
# With PostgreSQL stopped while the API process is still up:
curl.exe -i http://127.0.0.1:8000/ready
```

**Expected evidence:**

```http
HTTP/1.1 503 Service Unavailable
{"detail":"Database is unavailable"}
```

`GET /health` should still return `200` in that case — process up, dependency down.

**HTTP 500** would indicate an unhandled server exception. Next evidence then:

1. API process stderr / application logs for the traceback
2. Reproduce with the same request (`curl -i`) and note status + body
3. Confirm whether the failure is in validation, SQL, or unexpected code paths

Validation failures today return **422**, not 500:

```bash
curl.exe -i -X POST http://127.0.0.1:8000/api/messages ^
  -H "Content-Type: application/json" ^
  -d "{\"text\":\"\"}"
```

---

## Stopped service checklist

When the UI or `curl` fails, collect evidence in this order:

| Check | Command (Windows) | Healthy signal |
|-------|-------------------|----------------|
| Process listening | `netstat -ano \| findstr ":8000"` | A `LISTENING` row on `0.0.0.0:8000` or `127.0.0.1:8000` |
| HTTP liveness | `curl.exe -i http://127.0.0.1:8000/health` | `200` + `{"status":"ok"}` |
| Dependency readiness | `curl.exe -i http://127.0.0.1:8000/ready` | `200` + `{"status":"ready"}` |
| Wrong path | `curl.exe -i http://127.0.0.1:8000/nope` | `404` (proves HTTP stack is up) |

If `/health` works and `/ready` is `503`, restart or fix PostgreSQL before
debugging Angular or message routes.
