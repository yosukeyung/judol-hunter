import unittest

from core.services.keyword_filter import KeywordFilter


class TestKeywordFilter(unittest.TestCase):
    def test_requires_multiple_indicators(self) -> None:
        self.assertFalse(KeywordFilter().matches("slot"))
        self.assertTrue(KeywordFilter().matches("slot gacor deposit qris"))

    def test_normal_content_does_not_match(self) -> None:
        self.assertFalse(KeywordFilter().matches("Website resmi perusahaan teknologi"))
