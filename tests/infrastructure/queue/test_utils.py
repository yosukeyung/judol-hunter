import unittest

from infrastructure.queue.utils import build_illegal_urls_redis_key


class TestQueueUtils(unittest.TestCase):
    """Unit tests for Redis queue key utilities."""

    def test_build_illegal_urls_redis_key_with_prefix(self) -> None:
        self.assertEqual(
            build_illegal_urls_redis_key("hackathon_anti_judol:"),
            "hackathon_anti_judol:illegal_urls",
        )

    def test_build_illegal_urls_redis_key_with_empty_prefix(self) -> None:
        self.assertEqual(build_illegal_urls_redis_key(""), "illegal_urls")
