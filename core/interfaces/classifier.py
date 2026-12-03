from typing import Protocol

from core.entities.website import Website
from core.model.ai_model_result import AIModelResultModel


class Classifier(Protocol):
    async def classify(self, website: Website) -> AIModelResultModel: ...
