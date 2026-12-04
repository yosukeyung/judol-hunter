from openai import AsyncOpenAI, OpenAIError

from core.config.ai import AIProviderConfig
from core.entity.website import Website
from core.model.ai_model_result import AIModelResultModel
from infrastructure.ai.base import ClassificationError
from infrastructure.ai.prompt import load_classifier_prompt
from infrastructure.ai.utils import build_user_message, parse_model_response

DEEPSEEK_BASE_URL = "https://api.deepseek.com"


class DeepSeekClassifier:
    provider_name = "deepseek"

    def __init__(self, config: AIProviderConfig) -> None:
        if not config.api_key:
            raise ValueError(
                "DEEPSEEK_API_KEY is required for the DeepSeek classifier"
            )

        self._client = AsyncOpenAI(
            api_key=config.api_key,
            base_url=DEEPSEEK_BASE_URL,
            timeout=config.timeout_s,
        )
        self._config = config

    async def classify(self, website: Website) -> AIModelResultModel:
        """Classify a website with DeepSeek's OpenAI-compatible API.

        Raises:
            ClassificationError: If the request fails or the response is
                not a valid classification.
        """
        try:
            response = await self._client.chat.completions.create(
                model=self._config.model,
                temperature=0.1,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": load_classifier_prompt()},
                    {"role": "user", "content": build_user_message(website)},
                ],
            )
            content = response.choices[0].message.content or "{}"
            return parse_model_response(
                content, self.provider_name, self._config.model
            )
        except (OpenAIError, ValueError, TypeError) as exc:
            raise ClassificationError(
                f"{self.provider_name} classification failed: {exc}"
            ) from exc

    async def close(self) -> None:
        await self._client.close()
