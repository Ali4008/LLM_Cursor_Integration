# Cursor Custom Model Integration – Issues & Resolutions

This document captures the problems encountered while integrating a Modal-hosted LLM as a custom provider in Cursor IDE, how they were diagnosed, and the exact fixes.

## Environment
- Windows 10/11, Python 3.11
- Modal serverless (FastAPI + llama.cpp)
- Cursor IDE 1.4.x
- OpenAI-compatible endpoints: `/v1/models`, `/v1/chat/completions`

---

## 1) “Empty provider response” in Cursor
- Symptoms: Cursor shows “Provider did not send back a response,” while Modal logs show 200 OK.
- Likely causes:
  - Response not exactly matching OpenAI format
  - Missing/incorrect headers
  - No streaming support when Cursor sends `stream: true`
- Diagnostics:
  - Verify outside Cursor:
    - `GET /v1/models` returns `{ "object": "list", "data": [{ "id": "qwen2.5-0.5b-instruct" }] }`
    - `POST /v1/chat/completions` returns JSON with `choices[0].message.content`
  - Inspect Modal call logs (status codes, durations)
- Fixes:
  - Return exact OpenAI JSON shape:
    - `object: "chat.completion"`, `choices[index].message.{role,content}`, `usage`
  - Headers:
    - `Content-Type: application/json; charset=utf-8`
    - `Cache-Control: no-cache`
    - `Access-Control-Allow-Origin: *`
  - Implement SSE streaming for `stream: true`:
    - `text/event-stream` chunks with `object: "chat.completion.chunk"` and terminal `data: [DONE]`

---

## 2) HTTP 422 Unprocessable Entity
- Symptom: Modal shows 422 on `/v1/chat/completions`.
- Cause: Pydantic schema too strict for Cursor payload (extra fields like `top_p`, `n`, `stop`, penalties, `user`).
- Fix:
  - Mark fields `Optional[...]` with defaults
  - `class Config: extra = "allow"`

---

## 3) Circular self-call in `/v1/chat/completions`
- Symptom: Endpoint POSTed to our own `/chat`, causing flaky behavior/timeouts.
- Fix: Call `llm_instance(...)` directly instead of HTTP-calling the same service.

---

## 4) CORS / Preflight
- Symptom: Cursor verification fails intermittently.
- Fixes:
  - Global CORS allowing `GET, POST, OPTIONS`; headers `Content-Type, Authorization, Accept, User-Agent`
  - Dedicated `OPTIONS` handlers for `/v1/models` and `/v1/chat/completions` (204 responses)

---

## 5) Base URL Formatting
- Use `Override OpenAI Base URL` = `https://<app>.modal.run/v1` (no trailing slash)
- API key can be any value (server should accept `Authorization: Bearer <key>`)
- If issues persist, try base URL without `/v1` and restart Cursor

---

## 6) Cold Starts
- First call can be slow or fail if model isn’t loaded yet.
- Fixes: Add `/load_model` warm-up; increase `min_containers` for production.

---

## 7) Models List Not Appearing
- Cause: `/v1/models` didn’t match OpenAI spec.
- Fix:
```json
{
  "object": "list",
  "data": [
    {"id": "qwen2.5-0.5b-instruct", "object": "model", "created": 1700000000, "owned_by": "modal-llm-service"}
  ]
}
```

---

## 8) PowerShell Quirks During Testing
- `&&` not valid; `curl -H` syntax differs.
- Use separate commands, or prefer a short Python `requests` script.

---

## Final Working Contracts

### `/v1/models` (200)
```json
{
  "object": "list",
  "data": [
    {"id": "qwen2.5-0.5b-instruct", "object": "model", "created": 1755269278, "owned_by": "modal-llm-service"}
  ]
}
```

### `/v1/chat/completions` non-stream (200)
```json
{
  "id": "chatcmpl-xxxxxxx",
  "object": "chat.completion",
  "created": 1755271407,
  "model": "qwen2.5-0.5b-instruct",
  "choices": [
    {"index": 0, "message": {"role": "assistant", "content": "..."}, "finish_reason": "stop"}
  ],
  "usage": {"prompt_tokens": 10, "completion_tokens": 20, "total_tokens": 30}
}
```

### `/v1/chat/completions` stream=true (SSE)
- `Content-Type: text/event-stream`
- Chunks with `object: "chat.completion.chunk"` and terminal `data: [DONE]`

---

## Quick Diagnostic Checklist
- [ ] `GET /v1/models` works
- [ ] `POST /v1/chat/completions` returns valid JSON with content
- [ ] Streaming works when `stream: true`
- [ ] Headers include `Content-Type: application/json; charset=utf-8`
- [ ] CORS preflight returns 204 with correct headers
- [ ] Cursor base URL correct and Cursor restarted after changes

---

## Useful Commands
- Deploy: `modal deploy deploy.py`
- Health: `curl https://<app>.modal.run/health`
- Models: `curl https://<app>.modal.run/v1/models`
- Chat (non-stream):
```bash
curl -X POST https://<app>.modal.run/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"qwen2.5-0.5b-instruct","messages":[{"role":"user","content":"Hello"}]}'
```
- Logs: Modal dashboard → your app → Calls

---

## Lessons Learned
- Cursor is strict about OpenAI wire format and streaming
- Treat unknown request fields as optional
- Avoid internal HTTP loops; call the model directly
- Always set explicit headers and robust CORS
