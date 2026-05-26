from pydantic import BaseModel, Field


class ChatCreateResponse(BaseModel):
    id: str


class ChatMessageRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=20_000)


class ChatMessageResponse(BaseModel):
    response: str
