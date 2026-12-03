from typing import Protocol

from core.entities.classification import Classification
from core.entities.website import Website


class Classifier(Protocol):
    async def classify(self, website: Website) -> Classification: ...
