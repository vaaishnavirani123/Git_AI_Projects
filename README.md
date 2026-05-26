# FastAPI Chat Completions Demo

A minimal GPTs-style backend with:

- `POST /chat` to create a chat.
- `POST /chat/{chat_id}` to send a message and receive the assistant reply.
- SQLite persistence for chats and messages.
- OpenAI Chat Completions with `gpt-5-nano-2025-08-07`.

## Setup

```bash
cd fastapi_chat_completions_demo
uv sync
cp .env.example .env
```

Put your real API key in `.env`. Do not commit `.env`.

## Run

```bash
uv run fastapi dev app/main.py
```

The API will be available at `http://127.0.0.1:8000`.

## Example

```bash
curl -X POST http://127.0.0.1:8000/chat
```

```bash
curl -X POST http://127.0.0.1:8000/chat/<chat_id> \
  -H "Content-Type: application/json" \
  -d '{"message":"Hello!"}'
```
