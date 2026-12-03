from typing import Protocol

from core.entities.website import Website
from core.model.ai_model_result import AIModelResultModel


class AIModel(Protocol):
    """Protocol implemented by AI classification gateways."""

    provider_name: str

    async def classify(self, website: Website) -> AIModelResultModel:
        ...
