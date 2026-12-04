from google.genai.types import HttpOptionsDict

from core.config.ai import AIProviderConfig
from core.entities.website import Website
from core.models.ai_model_result import AIModelResultModel
from infrastructure.ai.constants import PROMPT
from infrastructure.ai.utils import parse_model_response


class GeminiClassifier:
    provider_name = "gemini"

    def __init__(self, config: AIProviderConfig) -> None:
        if not config.api_key:
            raise ValueError(
                "GEMINI_API_KEY is required for the Gemini classifier"
            )
        from google import genai

        self._client = genai.Client(
            api_key=config.api_key,
            http_options=HttpOptionsDict(timeout=int(config.timeout_s)),
        )
        self._config = config

    async def classify(self, website: Website) -> AIModelResultModel:
        from google.genai import types

        response = await self._client.aio.models.generate_content(
            model=self._config.model,
            contents=f"{PROMPT}\nURL: {website.url}\n{website.extracted_text}",
            config=types.GenerateContentConfig(
                temperature=0.1,
                response_mime_type="application/json",
            ),
        )
        return parse_model_response(
            response.text or "{}", self.provider_name, self._config.model
        )

    async def close(self) -> None:
        self._client.close()
