from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.chat import router as chat_router
from app.core.config import Settings
from app.db.sqlite import ChatRepository
from app.services.openai_chat import OpenAIChatService


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = Settings()
    repository = ChatRepository(settings.database_path)
    await repository.init_schema()

    app.state.settings = settings
    app.state.chat_repository = repository
    app.state.openai_chat_service = OpenAIChatService(settings)

    yield


app = FastAPI(
    title="FastAPI Chat Completions Demo",
    version="0.1.0",
    lifespan=lifespan,
)
app.include_router(chat_router)


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}
