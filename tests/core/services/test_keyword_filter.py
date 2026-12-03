import unittest

from core.services.keyword_filter import KeywordFilterService


class TestKeywordFilterService(unittest.TestCase):
    def test_requires_multiple_indicators(self) -> None:
        self.assertFalse(KeywordFilterService().matches("slot"))
        self.assertTrue(
            KeywordFilterService().matches("slot gacor deposit qris")
        )

    def test_normal_content_does_not_match(self) -> None:
        self.assertFalse(
            KeywordFilterService().matches("Website resmi perusahaan teknologi")
        )
