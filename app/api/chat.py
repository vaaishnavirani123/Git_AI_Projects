from fastapi import APIRouter, HTTPException, Request, status
from openai import OpenAIError

from app.db.sqlite import ChatRepository
from app.schemas.chat import ChatCreateResponse, ChatMessageRequest, ChatMessageResponse
from app.services.openai_chat import MissingOpenAIAPIKeyError, OpenAIChatService

router = APIRouter(prefix="/chat", tags=["chat"])


def get_chat_repository(request: Request) -> ChatRepository:
    return request.app.state.chat_repository


def get_openai_chat_service(request: Request) -> OpenAIChatService:
    return request.app.state.openai_chat_service


@router.post("", response_model=ChatCreateResponse, status_code=status.HTTP_201_CREATED)
async def create_chat(request: Request) -> ChatCreateResponse:
    repository = get_chat_repository(request)
    chat_id = await repository.create_chat()
    return ChatCreateResponse(id=chat_id)


@router.post("/{chat_id}", response_model=ChatMessageResponse)
async def send_message(request: Request, chat_id: str, payload: ChatMessageRequest) -> ChatMessageResponse:
    repository = get_chat_repository(request)
    openai_chat_service = get_openai_chat_service(request)

    if not await repository.chat_exists(chat_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Chat '{chat_id}' does not exist.",
        )

    previous_messages = await repository.list_messages(chat_id)
    messages = [*previous_messages, {"role": "user", "content": payload.message}]

    try:
        assistant_reply = await openai_chat_service.generate_reply(messages)
    except MissingOpenAIAPIKeyError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="OPENAI_API_KEY is not configured on the server.",
        ) from exc
    except OpenAIError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"OpenAI API request failed: {exc}",
        ) from exc

    await repository.append_exchange(
        chat_id=chat_id,
        user_content=payload.message,
        assistant_content=assistant_reply,
    )

    return ChatMessageResponse(response=assistant_reply)
