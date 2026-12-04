import unittest

from infrastructure.ai.prompt import (
    CLASSIFIER_PROMPT_PATH,
    load_classifier_prompt,
)


class TestClassifierPrompt(unittest.TestCase):
    def test_loads_prompt_file_from_repository(self) -> None:
        prompt = load_classifier_prompt()

        self.assertTrue(CLASSIFIER_PROMPT_PATH.is_file())
        self.assertEqual(
            prompt,
            CLASSIFIER_PROMPT_PATH.read_text(encoding="utf-8").strip(),
        )

    def test_prompt_lists_every_category(self) -> None:
        prompt = load_classifier_prompt()

        for category in (
            "judol",
            "defacement_judol",
            "phishing",
            "pinjol_ilegal",
            "clean",
        ):
            self.assertIn(category, prompt)
