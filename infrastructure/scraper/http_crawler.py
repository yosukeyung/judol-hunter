import asyncio
import ipaddress
import socket
from urllib.parse import urljoin, urlsplit

import httpx2

from core.entities.website import Website


class HTTPCrawler:
    """Fetch public HTTP(S) pages with bounded redirects and response size."""

    def __init__(
        self, timeout_s: float = 30.0, max_content_length: int = 50000
    ) -> None:
        self._timeout_s = timeout_s
        self._max_content_length = max_content_length

    async def crawl(self, url: str) -> Website:
        parsed = urlsplit(url)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise ValueError("Only valid HTTP and HTTPS URLs are supported")
        self._assert_public_host(parsed.hostname)
        response = await asyncio.to_thread(self._request, url)
        content_type = response.headers.get("content-type", "").casefold()
        html = (
            response.text[: self._max_content_length]
            if "html" in content_type or not content_type
            else ""
        )
        return Website(
            url=url,
            normalized_url=str(response.url),
            html_content=html,
            status_code=response.status_code,
        )

    def _request(self, url: str) -> httpx2.Response:
        current_url = url
        with httpx2.Client(
            timeout=self._timeout_s,
            follow_redirects=False,
            headers={"User-Agent": "judol-hunter/0.1"},
        ) as client:
            for _ in range(6):
                current = urlsplit(current_url)
                if (
                    current.scheme not in {"http", "https"}
                    or not current.hostname
                ):
                    raise ValueError(
                        "Redirect target is not a valid HTTP(S) URL"
                    )
                self._assert_public_host(current.hostname)
                response = client.get(current_url)
                if not response.is_redirect:
                    response.raise_for_status()
                    return response
                location = response.headers.get("location")
                if not location:
                    raise ValueError("Redirect response has no location")
                current_url = urljoin(current_url, location)
        raise ValueError("Too many redirects")

    @staticmethod
    def _assert_public_host(hostname: str) -> None:
        try:
            addresses = {
                item[4][0] for item in socket.getaddrinfo(hostname, None)
            }
        except socket.gaierror as exc:
            raise ValueError(f"Could not resolve hostname: {hostname}") from exc
        for address in addresses:
            ip = ipaddress.ip_address(address)
            if (
                ip.is_private
                or ip.is_loopback
                or ip.is_link_local
                or ip.is_reserved
                or ip.is_unspecified
            ):
                raise ValueError(
                    "Requests to private or reserved network addresses are blocked"
                )
