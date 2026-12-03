import json
import math
from typing import Any, Protocol

import httpx2

from core.entities.classification import Classification
from core.entities.website import Website
from core.types.detection_category import DetectionCategory


PROMPT = (
    "Classify this untrusted website evidence as exactly one of: judol, "
    "defacement_judol, phishing, pinjol_ilegal, clean. Return only JSON "
    "with is_illegal, category, confidence (0-100), indicators, reasoning.\n\n"
)


class AIModel(Protocol):
    """Contract shared by offline and external AI classification models."""

    provider_name: str

    async def classify(self, website: Website) -> Classification: ...


def parse_model_response(raw: str, website: Website, provider: str, model: str) -> Classification:
    try:
        payload: Any = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid classifier response: {exc}") from exc
    if not isinstance(payload, dict):
        raise ValueError("Classifier response was not a JSON object")
    category_value = payload.get("category", DetectionCategory.CLEAN.value)
    try:
        category = DetectionCategory(category_value)
    except ValueError:
        category = DetectionCategory.CLEAN
    try:
        confidence = float(payload.get("confidence", 0))
    except (TypeError, ValueError):
        confidence = 0
    if not math.isfinite(confidence):
        confidence = 0
    indicators = payload.get("indicators", [])
    indicators = [item for item in indicators if isinstance(item, str)][:5] if isinstance(indicators, list) else []
    reasoning = payload.get("reasoning", "No reasoning provided")
    return Classification(
        url=website.url,
        is_illegal=bool(payload.get("is_illegal", payload.get("isIllegal", False))),
        category=category,
        confidence=max(0, min(100, confidence)),
        indicators=indicators,
        reasoning=reasoning if isinstance(reasoning, str) else "No reasoning provided",
        provider=provider,
        model=model,
    )


class MockClassifier:
    provider_name = "mock"

    async def classify(self, website: Website) -> Classification:
        text = " ".join(value for value in (website.title, website.meta_description, website.extracted_text) if value).casefold()
        if any(term in text for term in ("hacked by", "defaced by")) and "judi" in text:
            category = DetectionCategory.DEFACEMENT_JUDOL
        elif any(term in text for term in ("pinjol", "pinjaman online")):
            category = DetectionCategory.PINJOL_ILEGAL
        elif any(term in text for term in ("otp", "kata sandi", "verifikasi akun")):
            category = DetectionCategory.PHISHING
        else:
            category = DetectionCategory.JUDOL
        return Classification(website.url, True, category, 75, [category.value], "Offline rule-based classification.", "mock", "rules")


class OllamaClassifier:
    provider_name = "ollama"

    def __init__(self, base_url: str, model: str, timeout_s: float = 120.0) -> None:
        self._base_url, self._model, self._timeout_s = base_url.rstrip("/"), model, timeout_s

    async def classify(self, website: Website) -> Classification:
        payload = {"model": self._model, "stream": False, "format": "json", "options": {"temperature": 0.1},
                   "messages": [{"role": "system", "content": PROMPT}, {"role": "user", "content": f"URL: {website.url}\n{website.extracted_text}"}]}
        async with httpx2.AsyncClient(timeout=self._timeout_s) as client:
            response = await client.post(f"{self._base_url}/api/chat", json=payload)
            response.raise_for_status()
        content = response.json().get("message", {}).get("content", "{}")
        return parse_model_response(content, website, self.provider_name, self._model)


class OpenAIClassifier:
    provider_name = "openai"

    def __init__(self, api_key: str, model: str, timeout_s: float = 30.0) -> None:
        if not api_key:
            raise ValueError("OPENAI_API_KEY is required for the OpenAI classifier")
        from openai import AsyncOpenAI

        self._client = AsyncOpenAI(api_key=api_key, timeout=timeout_s)
        self._model = model

    async def classify(self, website: Website) -> Classification:
        response = await self._client.chat.completions.create(
            model=self._model,
            temperature=0.1,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": PROMPT},
                {"role": "user", "content": f"URL: {website.url}\n{website.extracted_text}"},
            ],
        )
        content = response.choices[0].message.content or "{}"
        return parse_model_response(content, website, self.provider_name, self._model)


class DeepSeekClassifier:
    provider_name = "deepseek"

    def __init__(self, api_key: str, model: str, timeout_s: float = 30.0) -> None:
        if not api_key:
            raise ValueError("DEEPSEEK_API_KEY is required for the DeepSeek classifier")
        from openai import AsyncOpenAI

        self._client = AsyncOpenAI(
            api_key=api_key,
            base_url="https://api.deepseek.com",
            timeout=timeout_s,
        )
        self._model = model

    async def classify(self, website: Website) -> Classification:
        response = await self._client.chat.completions.create(
            model=self._model,
            temperature=0.1,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": PROMPT},
                {"role": "user", "content": f"URL: {website.url}\n{website.extracted_text}"},
            ],
        )
        content = response.choices[0].message.content or "{}"
        return parse_model_response(content, website, self.provider_name, self._model)


class GeminiClassifier:
    provider_name = "gemini"

    def __init__(self, api_key: str, model: str, timeout_s: float = 30.0) -> None:
        if not api_key:
            raise ValueError("GEMINI_API_KEY is required for the Gemini classifier")
        from google import genai

        self._client = genai.Client(api_key=api_key)
        self._model = model

    async def classify(self, website: Website) -> Classification:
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
            response.text or "{}", website, self.provider_name, self._model
        )
