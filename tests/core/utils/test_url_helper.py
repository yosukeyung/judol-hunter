import unittest

from core.utils.url_helper import normalize_url


class TestNormalizeUrl(unittest.TestCase):
    def test_strips_default_port_tracking_params_and_fragment(self) -> None:
        self.assertEqual(
            normalize_url("HTTPS://Example.com:443/path?utm_source=x#part"),
            "https://example.com/path",
        )

    def test_drops_www_trailing_slash_and_referral_params(self) -> None:
        self.assertEqual(
            normalize_url("https://www.x.test/a/?ref=1&aff=2&page=3"),
            "https://x.test/a?page=3",
        )

    def test_keeps_non_default_port(self) -> None:
        self.assertEqual(
            normalize_url("http://x.test:8080"), "http://x.test:8080/"
        )

    def test_returns_stripped_input_when_not_absolute(self) -> None:
        self.assertEqual(normalize_url("  not a url  "), "not a url")
