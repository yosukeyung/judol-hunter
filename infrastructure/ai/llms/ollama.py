import httpx2

from core.config.ai import AIProviderConfig
from core.entities.website import Website
from core.models.ai_model_result import AIModelResultModel
from infrastructure.ai.constants import PROMPT
from infrastructure.ai.utils import parse_model_response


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
        payload = {
            "model": self._config.model,
            "stream": False,
            "format": "json",
            "options": {"temperature": 0.1},
            "messages": [
                {"role": "system", "content": PROMPT},
                {
                    "role": "user",
                    "content": f"URL: {website.url}\n{website.extracted_text}",
                },
            ],
        }
        response = await self._http_client.post(
            "/api/chat", json=payload, timeout=self._config.timeout_s
        )
        response.raise_for_status()
        content = response.json().get("message", {}).get("content", "{}")
        return parse_model_response(
            content, self.provider_name, self._config.model
        )

    async def close(self) -> None:
        """Close the injected HTTP client owned by the composition root."""
        await self._http_client.aclose()
