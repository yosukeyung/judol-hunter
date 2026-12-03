from core.entities.website import Website
from core.model.ai_model_result import AIModelResultModel
from infrastructure.ai.constants import PROMPT
from infrastructure.ai.utils import parse_model_response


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
