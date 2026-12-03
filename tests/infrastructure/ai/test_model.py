import asyncio
import unittest

from core.entities.website import Website
from core.types.detection_category import DetectionCategory
from infrastructure.ai.model import MockClassifier, parse_model_response


class TestAIModel(unittest.TestCase):
    def test_parse_model_response_clamps_and_validates(self) -> None:
        result = parse_model_response(
            '{"is_illegal": true, "category": "judol", "confidence": 120, '
            '"indicators": ["slot"], "reasoning": "evidence"}',
            Website("https://example.test", "https://example.test"),
            "test",
            "model",
        )
        self.assertEqual(result.category, DetectionCategory.JUDOL)
        self.assertEqual(result.confidence, 100)

    def test_mock_classifier_is_deterministic(self) -> None:
        website = Website(
            "https://example.test",
            "https://example.test",
            extracted_text="pinjol dan pinjaman online cepat",
        )
        result = asyncio.run(MockClassifier().classify(website))
        self.assertEqual(result.category, DetectionCategory.PINJOL_ILEGAL)
