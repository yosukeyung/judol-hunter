from collections.abc import Mapping
from types import TracebackType

from core.models.web_response import WebResponse


class HttpClient:
    async def __aenter__(self) -> None: ...

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None: ...

    async def close(self) -> None: ...

    async def get[T](
        self,
        url: str,
        *,
        params: Mapping[str, str] | None = None,
        headers: Mapping[str, str] | None = None,
    ) -> WebResponse[T]: ...

    def post[T](
        self,
        url: str,
        *,
        data: Mapping[str, str] | None = None,
        json: object | None = None,
        params: Mapping[str, str] | None = None,
        headers: Mapping[str, str] | None = None,
    ) -> WebResponse[T]: ...
