from collections.abc import Mapping
from types import TracebackType
from typing import Self

import httpx2

from core.config.http import HttpClientConfig


class HttpClient:
    """Synchronous HTTP client backed by ``httpx2.Client``."""

    def __init__(
        self,
        config: HttpClientConfig | None = None,
        *,
        follow_redirects: bool = True,
        verify: bool = True,
        http2: bool = False,
        headers: Mapping[str, str] | None = None,
        client: httpx2.Client | None = None,
    ) -> None:
        resolved = config if config is not None else HttpClientConfig()
        self._config = resolved
        self._client: httpx2.Client = (
            client
            if client is not None
            else httpx2.Client(
                base_url=resolved.url,
                timeout=resolved.timeout_s,
                follow_redirects=follow_redirects,
                verify=verify,
                http2=http2,
                headers=headers,
            )
        )

    @property
    def config(self) -> HttpClientConfig:
        """Return the active HTTP client configuration."""
        return self._config

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.close()

    def close(self) -> None:
        """Close the underlying ``httpx2.Client`` session."""
        self._client.close()

    def request(
        self,
        method: str,
        url: str,
        *,
        params: Mapping[str, str] | None = None,
        headers: Mapping[str, str] | None = None,
        data: Mapping[str, str] | None = None,
        json: object | None = None,
    ) -> httpx2.Response:
        """Send an HTTP request and return the response."""
        return self._client.request(
            method,
            url,
            params=params,
            headers=headers,
            data=data,
            json=json,
        )

    def get(
        self,
        url: str,
        *,
        params: Mapping[str, str] | None = None,
        headers: Mapping[str, str] | None = None,
    ) -> httpx2.Response:
        """Send an HTTP GET request."""
        return self.request("GET", url, params=params, headers=headers)

    def post(
        self,
        url: str,
        *,
        data: Mapping[str, str] | None = None,
        json: object | None = None,
        params: Mapping[str, str] | None = None,
        headers: Mapping[str, str] | None = None,
    ) -> httpx2.Response:
        """Send an HTTP POST request."""
        return self.request(
            "POST",
            url,
            params=params,
            headers=headers,
            data=data,
            json=json,
        )
