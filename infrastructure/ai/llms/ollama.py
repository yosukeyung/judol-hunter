import httpx2

from core.config.ai import AIProviderConfig
from core.entity.website import Website
from core.model.ai_model_result import AIModelResultModel
from infrastructure.ai.base import ClassificationError
from infrastructure.ai.prompt import load_classifier_prompt
from infrastructure.ai.utils import build_user_message, parse_model_response


class OllamaClassifier:
    provider_name = "ollama"

    def __init__(
        self,
        config: AIProviderConfig,
        http_client: httpx2.AsyncClient,
    ) -> None:
        self._http_client = http_client
        self._config = config

    async def classify(self, website: Website) -> AIModelResultModel:
        """Classify a website with a local Ollama chat model.

        Raises:
            ClassificationError: If the request fails or the response is
                not a valid classification.
        """
        payload = {
            "model": self._config.model,
            "stream": False,
            "format": "json",
            "options": {"temperature": 0.1},
            "messages": [
                {"role": "system", "content": load_classifier_prompt()},
                {"role": "user", "content": build_user_message(website)},
            ],
        }
        try:
            response = await self._http_client.post(
                "/api/chat", json=payload, timeout=self._config.timeout_s
            )
            response.raise_for_status()
            content = response.json().get("message", {}).get("content", "{}")
            return parse_model_response(
                content, self.provider_name, self._config.model
            )
        except (httpx2.HTTPError, ValueError, TypeError, AttributeError) as exc:
            raise ClassificationError(
                f"{self.provider_name} classification failed: {exc}"
            ) from exc

    async def close(self) -> None:
        """Close the HTTP client handed over by ``build_classifier``."""
        await self._http_client.aclose()
