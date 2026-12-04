import unittest

from core.entity.website import Website
from core.enum.detection_category import DetectionCategory
from infrastructure.ai.utils import build_user_message, parse_model_response


class TestParseModelResponse(unittest.TestCase):
    def test_clamps_confidence_and_validates_category(self) -> None:
        result = parse_model_response(
            '{"is_illegal": true, "category": "judol", "confidence": 120, '
            '"indicators": ["slot"], "reasoning": "evidence"}',
            "test",
            "model",
        )

        self.assertTrue(result.is_illegal)
        self.assertEqual(result.category, DetectionCategory.JUDOL)
        self.assertEqual(result.confidence, 100)
        self.assertEqual(result.indicators, ["slot"])
        self.assertEqual((result.provider, result.model), ("test", "model"))

    def test_unknown_category_and_bad_fields_fall_back(self) -> None:
        result = parse_model_response(
            '{"isIllegal": true, "category": "casino", "confidence": "NaN", '
            '"indicators": [1, "a", "b", "c", "d", "e", "f"], '
            '"reasoning": 42}',
            "test",
            "model",
        )

        self.assertTrue(result.is_illegal)
        self.assertEqual(result.category, DetectionCategory.CLEAN)
        self.assertEqual(result.confidence, 0)
        self.assertEqual(result.indicators, ["a", "b", "c", "d", "e"])
        self.assertEqual(result.reasoning, "No reasoning provided")

    def test_invalid_json_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            parse_model_response("not json", "test", "model")

    def test_non_object_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            parse_model_response("[]", "test", "model")


class TestBuildUserMessage(unittest.TestCase):
    def test_fences_untrusted_evidence(self) -> None:
        website = Website(
            url="https://x.test",
            normalized_url="https://x.test",
            extracted_text="TITLE: hi",
        )

        self.assertEqual(
            build_user_message(website),
            "URL: https://x.test\n<website_evidence>\nTITLE: hi\n"
            "</website_evidence>",
        )
