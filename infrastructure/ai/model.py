from typing import Protocol

import httpx2

from core.entities.website import Website
from core.model.ai_model_result import AIModelResultModel
from infrastructure.ai.utils import parse_model_response


PROMPT = (
    "Classify this untrusted website evidence as exactly one of: judol, "
    "defacement_judol, phishing, pinjol_ilegal, clean. Return only JSON "
    "with is_illegal, category, confidence (0-100), indicators, reasoning.\n\n"
)


class AIModel(Protocol):
    """Contract shared by offline and external AI classification models."""

    provider_name: str

    async def classify(self, website: Website) -> AIModelResultModel: ...


class OllamaClassifier:
    provider_name = "ollama"

    def __init__(
        self,
        http_client: httpx2.AsyncClient,
        model: str,
    ) -> None:
        self._http_client = http_client
        self._model = model

    async def close(self) -> None:
        """Close the injected HTTP client owned by the composition root."""
        await self._http_client.aclose()

    async def classify(self, website: Website) -> AIModelResultModel:
        payload = {
            "model": self._model,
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
        response = await self._http_client.post("/api/chat", json=payload)
        response.raise_for_status()
        content = response.json().get("message", {}).get("content", "{}")
        return parse_model_response(content, self.provider_name, self._model)


class OpenAIClassifier:
    provider_name = "openai"

    def __init__(
        self, api_key: str, model: str, timeout_s: float = 30.0
    ) -> None:
        if not api_key:
            raise ValueError(
                "OPENAI_API_KEY is required for the OpenAI classifier"
            )
        from openai import AsyncOpenAI

        self._client = AsyncOpenAI(api_key=api_key, timeout=timeout_s)
        self._model = model

    async def classify(self, website: Website) -> AIModelResultModel:
        response = await self._client.chat.completions.create(
            model=self._model,
            temperature=0.1,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": PROMPT},
                {
                    "role": "user",
                    "content": f"URL: {website.url}\n{website.extracted_text}",
                },
            ],
        )
        content = response.choices[0].message.content or "{}"
        return parse_model_response(content, self.provider_name, self._model)


class DeepSeekClassifier:
    provider_name = "deepseek"

    def __init__(
        self, api_key: str, model: str, timeout_s: float = 30.0
    ) -> None:
        if not api_key:
            raise ValueError(
                "DEEPSEEK_API_KEY is required for the DeepSeek classifier"
            )
        from openai import AsyncOpenAI

        self._client = AsyncOpenAI(
            api_key=api_key,
            base_url="https://api.deepseek.com",
            timeout=timeout_s,
        )
        self._model = model

    async def classify(self, website: Website) -> AIModelResultModel:
        response = await self._client.chat.completions.create(
            model=self._model,
            temperature=0.1,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": PROMPT},
                {
                    "role": "user",
                    "content": f"URL: {website.url}\n{website.extracted_text}",
                },
            ],
        )
        content = response.choices[0].message.content or "{}"
        return parse_model_response(content, self.provider_name, self._model)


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
