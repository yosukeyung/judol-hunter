import httpx2
from google import genai
from google.genai import errors, types

from core.config.ai import AIProviderConfig
from core.entity.website import Website
from core.model.ai_model_result import AIModelResultModel
from infrastructure.ai.base import ClassificationError
from infrastructure.ai.prompt import load_classifier_prompt
from infrastructure.ai.utils import build_user_message, parse_model_response


class GeminiClassifier:
    provider_name = "gemini"

    def __init__(self, config: AIProviderConfig) -> None:
        if not config.api_key:
            raise ValueError(
                "GEMINI_API_KEY is required for the Gemini classifier"
            )

        # google-genai expresses HTTP timeouts in milliseconds.
        self._client = genai.Client(
            api_key=config.api_key,
            http_options=types.HttpOptions(
                timeout=int(config.timeout_s * 1000)
            ),
        )
        self._config = config

    async def classify(self, website: Website) -> AIModelResultModel:
        """Classify a website with the Gemini API.

        Raises:
            ClassificationError: If the request fails or the response is
                not a valid classification.
        """
        try:
            response = await self._client.aio.models.generate_content(
                model=self._config.model,
                contents=build_user_message(website),
                config=types.GenerateContentConfig(
                    system_instruction=load_classifier_prompt(),
                    temperature=0.1,
                    response_mime_type="application/json",
                ),
            )
            return parse_model_response(
                response.text or "{}", self.provider_name, self._config.model
            )
        except (
            errors.APIError,
            httpx2.HTTPError,
            ValueError,
            TypeError,
        ) as exc:
            raise ClassificationError(
                f"{self.provider_name} classification failed: {exc}"
            ) from exc

    async def close(self) -> None:
        await self._client.aio.aclose()
        self._client.close()
