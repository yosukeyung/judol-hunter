from core.entities.website import Website
from core.model.ai_model_result import AIModelResultModel
from infrastructure.ai.constants import PROMPT
from infrastructure.ai.utils import parse_model_response


class GeminiClassifier:
    provider_name = "gemini"

    def __init__(
        self, api_key: str, model: str, timeout_s: float = 30.0
    ) -> None:
        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY is required for the Gemini classifier"
            )
        from google import genai

        self._client = genai.Client(api_key=api_key)
        self._model = model

    async def classify(self, website: Website) -> AIModelResultModel:
        from google.genai import types

        response = await self._client.aio.models.generate_content(
            model=self._model,
            contents=f"{PROMPT}\nURL: {website.url}\n{website.extracted_text}",
            config=types.GenerateContentConfig(
                temperature=0.1,
                response_mime_type="application/json",
            ),
        )
        return parse_model_response(
            response.text or "{}", self.provider_name, self._model
        )
