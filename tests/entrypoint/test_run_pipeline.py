import asyncio
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import AsyncMock, patch

from core.config.app import AppConfig
from core.config.database import DatabaseConfig
from core.config.redis import RedisConfig
from core.entity.classification import Classification
from core.enum.detection_category import DetectionCategory
from core.model.ai_model_result import AIModelResultModel
from core.model.crawl import CrawlItem
from entrypoint.run_pipeline import load_items, run


def _write_json(directory: str, payload: object) -> Path:
    path = Path(directory) / "input.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


class TestLoadItems(unittest.TestCase):
    def test_parses_objects_and_plain_urls(self) -> None:
        payload = [
            {"url": "https://a.test", "rawHtmlOrText": "<p>hi</p>"},
            {"url": "https://b.test"},
            "https://c.test",
        ]
        with TemporaryDirectory() as tmpdir:
            items = load_items(_write_json(tmpdir, payload))

        self.assertEqual(
            items,
            [
                CrawlItem("https://a.test", "<p>hi</p>"),
                CrawlItem("https://b.test"),
                CrawlItem("https://c.test"),
            ],
        )

    def test_rejects_non_array_input(self) -> None:
        with TemporaryDirectory() as tmpdir:
            path = _write_json(tmpdir, {"url": "https://a.test"})
            with self.assertRaises(TypeError):
                load_items(path)

    def test_rejects_item_without_url(self) -> None:
        with TemporaryDirectory() as tmpdir:
            path = _write_json(tmpdir, [{"rawHtmlOrText": "x"}])
            with self.assertRaises(TypeError):
                load_items(path)


class TestRunPipeline(unittest.TestCase):
    def test_classifies_samples_and_closes_classifier(self) -> None:
        payload = [
            {
                "url": "https://slot.test",
                "rawHtmlOrText": "<title>Slot Gacor</title>Deposit QRIS",
            },
            {"url": "https://news.test", "rawHtmlOrText": "<p>Berita</p>"},
        ]
        classifier = AsyncMock()
        classifier.classify.return_value = AIModelResultModel(
            True, DetectionCategory.JUDOL, 90, ["slot"], "x", "fake", "m"
        )
        config = AppConfig(database=DatabaseConfig(), redis=RedisConfig())

        with (
            TemporaryDirectory() as tmpdir,
            patch(
                "entrypoint.run_pipeline.build_classifier",
                return_value=classifier,
            ),
            self.assertLogs("entrypoint.run_pipeline", level="INFO"),
        ):
            results = asyncio.run(run(config, _write_json(tmpdir, payload)))

        self.assertTrue(
            all(isinstance(result, Classification) for result in results)
        )
        self.assertEqual(
            [result.category for result in results],
            [DetectionCategory.JUDOL, DetectionCategory.CLEAN],
        )
        classifier.close.assert_awaited_once()
