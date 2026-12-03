import asyncio
import tempfile
import unittest
from pathlib import Path

from core.entities.classification import Classification
from core.types.detection_category import DetectionCategory
from repository.impl.result_repository_impl import JSONResultRepository


class TestJSONResultRepository(unittest.TestCase):
    def test_saves_and_reads_latest_result_for_url(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repository = JSONResultRepository(Path(directory) / "results.json")
            result = Classification(
                url="https://example.test",
                is_illegal=True,
                category=DetectionCategory.JUDOL,
                confidence=75,
                indicators=["slot"],
                reasoning="Evidence",
                provider="mock",
                model="rules",
            )

            asyncio.run(repository.save(result))
            loaded = asyncio.run(repository.get_by_url(result.url))

        self.assertEqual(loaded, result)

    def test_returns_none_for_unknown_url(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repository = JSONResultRepository(Path(directory) / "results.json")

            loaded = asyncio.run(repository.get_by_url("https://missing.test"))

        self.assertIsNone(loaded)
