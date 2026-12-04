from typing import ClassVar, Protocol

from core.entities.website import Website
from core.models.ai_model_result import AIModelResultModel


class AIClassifier(Protocol):
    """Protocol implemented by AI classification gateways."""

    provider_name: ClassVar[str]

    async def classify(self, website: Website) -> AIModelResultModel: ...

    async def close(self) -> None: ...
