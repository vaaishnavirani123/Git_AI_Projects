from openai import AsyncOpenAI

from app.core.config import Settings


class MissingOpenAIAPIKeyError(RuntimeError):
    """Raised when a chat completion is requested without server-side credentials."""


class OpenAIChatService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._client: AsyncOpenAI | None = None

    async def generate_reply(self, messages: list[dict[str, str]]) -> str:
        client = self._get_client()
        completion = await client.chat.completions.create(
            model=self.settings.openai_model,
            messages=messages,
        )

        if not completion.choices:
            return ""

        return completion.choices[0].message.content or ""

    def _get_client(self) -> AsyncOpenAI:
        if self.settings.openai_api_key is None:
            raise MissingOpenAIAPIKeyError("OPENAI_API_KEY is required.")

        if self._client is None:
            self._client = AsyncOpenAI(api_key=self.settings.openai_api_key.get_secret_value())

        return self._client
