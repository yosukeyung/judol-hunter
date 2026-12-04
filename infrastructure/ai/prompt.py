from functools import cache
from pathlib import Path

CLASSIFIER_PROMPT_PATH = (
    Path(__file__).resolve().parents[2] / "prompts" / "website_classifier.txt"
)


@cache
def load_classifier_prompt() -> str:
    """Return the website classifier system prompt.

    The prompt lives in ``prompts/website_classifier.txt`` so it can be tuned
    without touching code. It is read once and cached for the process.

    Raises:
        FileNotFoundError: If the prompt file is missing.
    """
    return CLASSIFIER_PROMPT_PATH.read_text(encoding="utf-8").strip()
