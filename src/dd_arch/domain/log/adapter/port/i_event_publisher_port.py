from abc import ABC, abstractmethod
from typing import Any


class IEventPublisherPort(ABC):
    @abstractmethod
    def publish(self, event: Any) -> None:
        raise NotImplementedError
