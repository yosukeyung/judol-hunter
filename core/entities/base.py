from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class Entity(ABC):
    @property
    @abstractmethod
    def __tablename__(self) -> str:
        pass
