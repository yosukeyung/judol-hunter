import asyncio
import unittest
from unittest.mock import MagicMock, patch

from infrastructure.http.httpx import HttpxClient


class TestHttpxClient(unittest.TestCase):
    """Unit tests for HttpxClient."""

    def test_initializes_httpx2_client_with_defaults(self) -> None:
        with patch("infrastructure.http.httpx.httpx2.Client") as mock_client:
            http = HttpxClient("https://example.test")

        mock_client.assert_called_once_with(
            base_url="https://example.test",
            follow_redirects=True,
            verify=True,
            http2=False,
            headers=None,
        )
        http.close()
        mock_client.return_value.close.assert_called_once()

    def test_initializes_httpx2_client_with_custom_options(self) -> None:
        with patch("infrastructure.http.httpx.httpx2.Client") as mock_client:
            HttpxClient(
                "https://example.test",
                follow_redirects=False,
                verify=False,
                http2=True,
                headers={"User-Agent": "judol-hunter/0.1"},
            )

        mock_client.assert_called_once_with(
            base_url="https://example.test",
            follow_redirects=False,
            verify=False,
            http2=True,
            headers={"User-Agent": "judol-hunter/0.1"},
        )

    def test_async_context_manager_closes_client(self) -> None:
        mock_client = MagicMock()

        async def scenario() -> None:
            async with HttpxClient("", client=mock_client) as http:
                http.get("/health")

        asyncio.run(scenario())

        mock_client.request.assert_called_once_with(
            "GET",
            "/health",
            params=None,
            headers=None,
            data=None,
            json=None,
        )
        mock_client.close.assert_called_once()

    def test_post_forwards_payload(self) -> None:
        mock_client = MagicMock()
        http = HttpxClient("", client=mock_client)
        payload = {"url": "https://example.test"}

        http.post("/scan", json=payload, headers={"X-Test": "1"})

        mock_client.request.assert_called_once_with(
            "POST",
            "/scan",
            params=None,
            headers={"X-Test": "1"},
            data=None,
            json=payload,
        )
