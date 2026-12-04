import asyncio
import json
import unittest

import httpx2

from core.config.ai import AIProviderConfig
from core.entity.website import Website
from core.enum.detection_category import DetectionCategory
from infrastructure.ai.base import ClassificationError
from infrastructure.ai.llms.ollama import OllamaClassifier

WEBSITE = Website(
    url="https://slot.test",
    normalized_url="https://slot.test",
    extracted_text="TITLE: Slot Gacor",
)


def _classify(handler: httpx2.MockTransport) -> object:
    async def scenario() -> object:
        client = httpx2.AsyncClient(
            base_url="http://ollama.test", transport=handler
        )
        classifier = OllamaClassifier(AIProviderConfig(model="m"), client)
        try:
            return await classifier.classify(WEBSITE)
        finally:
            await classifier.close()

    return asyncio.run(scenario())


class TestOllamaClassifier(unittest.TestCase):
    def test_sends_prompt_and_parses_response(self) -> None:
        requests: list[httpx2.Request] = []

        def handler(request: httpx2.Request) -> httpx2.Response:
            requests.append(request)
            content = json.dumps(
                {"is_illegal": True, "category": "judol", "confidence": 80}
            )
            return httpx2.Response(200, json={"message": {"content": content}})

        result = _classify(httpx2.MockTransport(handler))

        self.assertEqual(result.category, DetectionCategory.JUDOL)
        self.assertEqual(result.provider, "ollama")
        body = json.loads(requests[0].content)
        self.assertEqual(requests[0].url.path, "/api/chat")
        self.assertEqual(body["messages"][0]["role"], "system")
        self.assertIn("<website_evidence>", body["messages"][1]["content"])

    def test_http_error_becomes_classification_error(self) -> None:
        transport = httpx2.MockTransport(lambda _: httpx2.Response(500))

        with self.assertRaises(ClassificationError):
            _classify(transport)

    def test_invalid_model_output_becomes_classification_error(self) -> None:
        transport = httpx2.MockTransport(
            lambda _: httpx2.Response(
                200, json={"message": {"content": "not json"}}
            )
        )

        with self.assertRaises(ClassificationError):
            _classify(transport)
