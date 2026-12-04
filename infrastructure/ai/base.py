from typing import Protocol

from core.entity.website import Website
from core.model.ai_model_result import AIModelResultModel


class ClassificationError(Exception):
    """Raised when an AI provider fails to produce a usable classification."""


class AIClassifier(Protocol):
    """Protocol implemented by AI classification gateways.

    Implementations must raise ``ClassificationError`` for provider,
    transport, or response-parsing failures.
    """

    provider_name: str

    async def classify(self, website: Website) -> AIModelResultModel: ...

    async def close(self) -> None: ...
