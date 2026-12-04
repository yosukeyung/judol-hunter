from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class WebResponse[T]:
    success: bool
    data: T | None
