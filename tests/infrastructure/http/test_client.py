import unittest
from unittest.mock import MagicMock, patch

from core.config.http import HttpClientConfig
from infrastructure.http.client import HttpClient


class TestHttpClient(unittest.TestCase):
    """Unit tests for HttpClient."""

    def test_initializes_httpx2_client_with_defaults(self) -> None:
        with patch("infrastructure.http.client.httpx2.Client") as mock_client:
            http = HttpClient()

        mock_client.assert_called_once_with(
            base_url="",
            timeout=10.0,
            follow_redirects=True,
            verify=True,
            http2=False,
            headers=None,
        )
        self.assertEqual(http.config, HttpClientConfig())
        http.close()
        mock_client.return_value.close.assert_called_once()

    def test_initializes_httpx2_client_with_custom_config(self) -> None:
        config = HttpClientConfig(
            url="https://example.test",
            timeout_s=5.0,
            batch_size=10,
            cooldown_s=1.0,
        )
        with patch("infrastructure.http.client.httpx2.Client") as mock_client:
            http = HttpClient(
                config,
                follow_redirects=False,
                verify=False,
                http2=True,
                headers={"User-Agent": "judol-hunter/0.1"},
            )

        mock_client.assert_called_once_with(
            base_url="https://example.test",
            timeout=5.0,
            follow_redirects=False,
            verify=False,
            http2=True,
            headers={"User-Agent": "judol-hunter/0.1"},
        )
        self.assertEqual(http.config, config)

    def test_context_manager_closes_client(self) -> None:
        mock_client = MagicMock()
        with HttpClient(client=mock_client) as http:
            http.get("/health")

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
        http = HttpClient(client=mock_client)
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
