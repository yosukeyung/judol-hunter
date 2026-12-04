import asyncio
import codecs
import ipaddress
import socket
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from urllib.parse import urljoin, urlsplit, urlunsplit

import httpx2

from core.crawler.model import CrawlError
from core.entity.website import Website

USER_AGENT = "judol-hunter/0.1"
MAX_REDIRECTS = 5
# Worst-case UTF-8 width, so the byte cap never cuts the character budget.
_MAX_BYTES_PER_CHAR = 4


@dataclass(frozen=True, slots=True)
class _PinnedTarget:
    """A URL rewritten to hit an already-validated IP address."""

    url: str
    host_header: str
    hostname: str


@dataclass(frozen=True, slots=True)
class _FetchedPage:
    url: str
    status_code: int
    content_type: str
    body: str


class HTTPCrawler:
    """Fetch public HTTP(S) pages with bounded redirects and response size.

    Every hop is resolved once, checked against private/reserved ranges, and
    then requested by IP (with the original Host header and TLS SNI) so a
    second DNS lookup cannot point the request at an internal address.
    """

    def __init__(
        self,
        timeout_s: float = 30.0,
        max_content_length: int = 50000,
        *,
        transport: httpx2.BaseTransport | None = None,
    ) -> None:
        self._timeout_s = timeout_s
        self._max_content_length = max_content_length
        self._transport = transport

    async def crawl(self, url: str) -> Website:
        """Fetch ``url`` and return its HTML as website evidence.

        Raises:
            CrawlError: If the URL is invalid, resolves to a non-public
                address, redirects too often, or the request fails.
        """
        try:
            page = await asyncio.to_thread(self._fetch, url)
        except (ValueError, httpx2.HTTPError) as exc:
            raise CrawlError(f"Failed to crawl {url}: {exc}") from exc

        is_html = "html" in page.content_type or not page.content_type
        return Website(
            url=url,
            normalized_url=page.url,
            html_content=page.body if is_html else "",
            status_code=page.status_code,
        )

    def _fetch(self, url: str) -> _FetchedPage:
        current_url = url
        with httpx2.Client(
            timeout=self._timeout_s,
            follow_redirects=False,
            trust_env=False,
            headers={"User-Agent": USER_AGENT},
            transport=self._transport,
        ) as client:
            for _ in range(MAX_REDIRECTS + 1):
                with self._open(client, current_url) as response:
                    if not response.is_redirect:
                        response.raise_for_status()
                        return _FetchedPage(
                            url=current_url,
                            status_code=response.status_code,
                            content_type=response.headers.get(
                                "content-type", ""
                            ).casefold(),
                            body=self._read_limited(response),
                        )
                    location = response.headers.get("location")

                if not location:
                    raise ValueError("Redirect response has no location")
                current_url = urljoin(current_url, location)

        raise ValueError("Too many redirects")

    @contextmanager
    def _open(
        self, client: httpx2.Client, url: str
    ) -> Iterator[httpx2.Response]:
        target = _pin_to_public_ip(url)
        with client.stream(
            "GET",
            target.url,
            headers={"Host": target.host_header},
            extensions={"sni_hostname": target.hostname},
        ) as response:
            yield response

    def _read_limited(self, response: httpx2.Response) -> str:
        byte_limit = self._max_content_length * _MAX_BYTES_PER_CHAR
        chunks: list[bytes] = []
        received = 0
        for chunk in response.iter_bytes():
            chunks.append(chunk)
            received += len(chunk)
            if received >= byte_limit:
                break

        raw = b"".join(chunks)[:byte_limit]
        text = raw.decode(_resolve_encoding(response), errors="replace")
        return text[: self._max_content_length]


def _pin_to_public_ip(url: str) -> _PinnedTarget:
    parsed = urlsplit(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Only valid HTTP and HTTPS URLs are supported")

    hostname = parsed.hostname
    ip = _resolve_public_ip(hostname)
    ip_host = f"[{ip}]" if ip.version == 6 else str(ip)
    port_suffix = f":{parsed.port}" if parsed.port else ""

    pinned_url = urlunsplit(
        (
            parsed.scheme,
            f"{ip_host}{port_suffix}",
            parsed.path or "/",
            parsed.query,
            "",
        )
    )
    return _PinnedTarget(
        url=pinned_url,
        host_header=f"{hostname}{port_suffix}",
        hostname=hostname,
    )


def _resolve_public_ip(
    hostname: str,
) -> ipaddress.IPv4Address | ipaddress.IPv6Address:
    try:
        infos = socket.getaddrinfo(hostname, None)
    except socket.gaierror as exc:
        raise ValueError(f"Could not resolve hostname: {hostname}") from exc

    addresses = [ipaddress.ip_address(info[4][0]) for info in infos]
    if not addresses:
        raise ValueError(f"Could not resolve hostname: {hostname}")

    # Reject the host if *any* record is non-public, not just the one used.
    for address in addresses:
        if _is_blocked(address):
            raise ValueError(
                "Requests to private or reserved network addresses are blocked"
            )

    return addresses[0]


def _is_blocked(address: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    return (
        address.is_private
        or address.is_loopback
        or address.is_link_local
        or address.is_reserved
        or address.is_unspecified
        or address.is_multicast
    )


def _resolve_encoding(response: httpx2.Response) -> str:
    encoding = response.charset_encoding or "utf-8"
    try:
        codecs.lookup(encoding)
    except LookupError:
        return "utf-8"
    return encoding
