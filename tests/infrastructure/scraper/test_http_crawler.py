import asyncio
import socket
import unittest
from collections.abc import Callable, Mapping
from unittest.mock import patch

import httpx2

from core.crawler.model import CrawlError
from core.entity.website import Website
from infrastructure.scraper.http_crawler import HTTPCrawler

Handler = Callable[[httpx2.Request], httpx2.Response]

PUBLIC_DNS = {
    "slot.test": ["93.184.216.34"],
    "mirror.test": ["93.184.216.35"],
    "v6.test": ["2606:2800:220:1:248:1893:25c8:1946"],
    "internal.test": ["10.0.0.5"],
    "mixed.test": ["93.184.216.34", "127.0.0.1"],
}


def _fake_getaddrinfo(
    records: Mapping[str, list[str]],
) -> Callable[..., list[tuple]]:
    def getaddrinfo(host: str, *_: object, **__: object) -> list[tuple]:
        if host not in records:
            raise socket.gaierror("unknown host")
        return [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", (address, 0))
            for address in records[host]
        ]

    return getaddrinfo


def _crawl(
    url: str,
    handler: Handler,
    *,
    max_content_length: int = 50_000,
    dns: Mapping[str, list[str]] = PUBLIC_DNS,
) -> Website:
    crawler = HTTPCrawler(
        max_content_length=max_content_length,
        transport=httpx2.MockTransport(handler),
    )
    with patch(
        "infrastructure.scraper.http_crawler.socket.getaddrinfo",
        _fake_getaddrinfo(dns),
    ):
        return asyncio.run(crawler.crawl(url))


def _html(body: str, **headers: str) -> httpx2.Response:
    return httpx2.Response(
        200,
        content=body.encode(),
        headers={"content-type": "text/html; charset=utf-8", **headers},
    )


class TestHTTPCrawler(unittest.TestCase):
    def test_requests_pinned_ip_with_original_host_and_sni(self) -> None:
        requests: list[httpx2.Request] = []

        def handler(request: httpx2.Request) -> httpx2.Response:
            requests.append(request)
            return _html("<title>Slot</title>")

        website = _crawl("https://slot.test/promo?a=1", handler)

        self.assertEqual(website.html_content, "<title>Slot</title>")
        self.assertEqual(website.status_code, 200)
        self.assertEqual(website.normalized_url, "https://slot.test/promo?a=1")
        request = requests[0]
        self.assertEqual(str(request.url), "https://93.184.216.34/promo?a=1")
        self.assertEqual(request.headers["host"], "slot.test")
        self.assertEqual(request.extensions["sni_hostname"], "slot.test")

    def test_ipv6_addresses_are_bracketed(self) -> None:
        requests: list[httpx2.Request] = []

        def handler(request: httpx2.Request) -> httpx2.Response:
            requests.append(request)
            return _html("ok")

        _crawl("http://v6.test:8080/", handler)

        self.assertEqual(
            str(requests[0].url),
            "http://[2606:2800:220:1:248:1893:25c8:1946]:8080/",
        )
        self.assertEqual(requests[0].headers["host"], "v6.test:8080")

    def test_follows_redirects_and_revalidates_each_hop(self) -> None:
        def handler(request: httpx2.Request) -> httpx2.Response:
            if request.headers["host"] == "slot.test":
                return httpx2.Response(
                    302, headers={"location": "https://mirror.test/landing"}
                )
            return _html("mirror")

        website = _crawl("https://slot.test/", handler)

        self.assertEqual(website.html_content, "mirror")
        self.assertEqual(website.normalized_url, "https://mirror.test/landing")

    def test_redirect_to_private_host_is_blocked(self) -> None:
        def handler(_: httpx2.Request) -> httpx2.Response:
            return httpx2.Response(
                302, headers={"location": "http://internal.test/admin"}
            )

        with self.assertRaises(CrawlError):
            _crawl("https://slot.test/", handler)

    def test_host_with_any_private_record_is_blocked(self) -> None:
        with self.assertRaises(CrawlError):
            _crawl("https://mixed.test/", lambda _: _html("never"))

    def test_rejects_invalid_scheme_and_unknown_host(self) -> None:
        for url in ("ftp://slot.test/", "https://unknown.test/"):
            with self.subTest(url=url), self.assertRaises(CrawlError):
                _crawl(url, lambda _: _html("never"))

    def test_too_many_redirects_raises_crawl_error(self) -> None:
        def handler(_: httpx2.Request) -> httpx2.Response:
            return httpx2.Response(302, headers={"location": "/again"})

        with self.assertRaises(CrawlError):
            _crawl("https://slot.test/", handler)

    def test_http_error_status_raises_crawl_error(self) -> None:
        with self.assertRaises(CrawlError):
            _crawl("https://slot.test/", lambda _: httpx2.Response(503))

    def test_truncates_body_to_max_content_length(self) -> None:
        website = _crawl(
            "https://slot.test/",
            lambda _: _html("a" * 10_000),
            max_content_length=100,
        )

        self.assertEqual(website.html_content, "a" * 100)

    def test_non_html_content_is_discarded(self) -> None:
        website = _crawl(
            "https://slot.test/",
            lambda _: httpx2.Response(
                200,
                content=b"%PDF",
                headers={"content-type": "application/pdf"},
            ),
        )

        self.assertEqual(website.html_content, "")
