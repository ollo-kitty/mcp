import logging
from collections.abc import Callable
from typing import Any

from dd_arch.domain.log.adapter.port.i_event_publisher_port import (
    IEventPublisherPort,
)

EventSubscriber = Callable[[Any], None]


class EventPublisherPort(IEventPublisherPort):
    def __init__(
        self,
        subscribers: list[EventSubscriber] | None = None,
        logger: logging.Logger | None = None,
    ) -> None:
        self._subscribers = subscribers or []
        self._logger = logger or logging.getLogger(__name__)

    def subscribe(self, subscriber: EventSubscriber) -> None:
        self._subscribers.append(subscriber)

    def publish(self, event: Any) -> None:
        for subscriber in list(self._subscribers):
            try:
                subscriber(event)
            except Exception:
                self._logger.exception("event subscriber failed")
