import asyncio
import unittest

from core.entities.classification import Classification
from core.entities.website import Website
from core.types.detection_category import DetectionCategory
from infrastructure.ai.model import parse_model_response


class TestClassifier:
    provider_name = "test"

    async def classify(self, website: Website) -> Classification:
        text = " ".join(
            value
            for value in (
                website.title,
                website.meta_description,
                website.extracted_text,
            )
            if value
        ).casefold()
        category = (
            DetectionCategory.PINJOL_ILEGAL
            if "pinjol" in text or "pinjaman online" in text
            else DetectionCategory.JUDOL
        )
        return Classification(
            website.url,
            True,
            category,
            75,
            [category.value],
            "Test classification.",
            "test",
            "rules",
        )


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
        result = asyncio.run(TestClassifier().classify(website))
        self.assertEqual(result.category, DetectionCategory.PINJOL_ILEGAL)
