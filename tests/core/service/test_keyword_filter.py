import unittest

from core.enum.detection_category import DetectionCategory
from core.service.keyword_filter import KeywordFilterService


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

    def test_matches_whole_words_only(self) -> None:
        result = KeywordFilterService().analyze("slotting deposited")

        self.assertEqual(result.indicators, [])

    def test_gambling_keywords_point_to_judol(self) -> None:
        result = KeywordFilterService().analyze("Slot GACOR maxwin")

        self.assertTrue(result.matched)
        self.assertEqual(result.indicators, ["slot", "gacor", "maxwin"])
        self.assertEqual(result.possible_categories, [DetectionCategory.JUDOL])

    def test_phishing_keywords_point_to_phishing(self) -> None:
        result = KeywordFilterService().analyze(
            "Masukkan kata sandi dan kode OTP untuk verifikasi akun"
        )

        self.assertTrue(result.matched)
        self.assertEqual(
            result.possible_categories, [DetectionCategory.PHISHING]
        )

    def test_pinjol_keywords_point_to_pinjol(self) -> None:
        result = KeywordFilterService().analyze(
            "Pinjol cair cepat, pinjaman online tanpa BI checking"
        )

        self.assertEqual(
            result.possible_categories, [DetectionCategory.PINJOL_ILEGAL]
        )

    def test_mixed_evidence_reports_every_category(self) -> None:
        result = KeywordFilterService().analyze(
            "deposit qris lalu masukkan otp"
        )

        self.assertEqual(
            result.possible_categories,
            [DetectionCategory.JUDOL, DetectionCategory.PHISHING],
        )

    def test_no_categories_when_below_threshold(self) -> None:
        result = KeywordFilterService().analyze("kode otp anda")

        self.assertFalse(result.matched)
        self.assertEqual(result.indicators, ["otp"])
        self.assertEqual(result.possible_categories, [])
