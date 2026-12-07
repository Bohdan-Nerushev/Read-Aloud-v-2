"""Thread-safe in-process pub/sub event bus for application events."""

from __future__ import annotations

import threading
from collections import defaultdict
from collections.abc import Callable
from typing import Any

EventHandler = Callable[[str, Any], None]


class EventBus:
    """Simple thread-safe topic pub/sub bus decoupled from UI frameworks."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._subscribers: dict[str, list[EventHandler]] = defaultdict(list)
        self._wildcard_subscribers: list[EventHandler] = []

    def subscribe(self, topic: str, handler: EventHandler) -> None:
        """Subscribe handler to a specific topic."""
        with self._lock:
            handlers = self._subscribers[topic]
            if handler not in handlers:
                handlers.append(handler)

    def subscribe_all(self, handler: EventHandler) -> None:
        """Subscribe handler to receive all published topics."""
        with self._lock:
            if handler not in self._wildcard_subscribers:
                self._wildcard_subscribers.append(handler)

    def unsubscribe(self, handler: EventHandler, topic: str | None = None) -> None:
        """Remove handler from a specific topic, or from all topics if topic is None."""
        with self._lock:
            if topic is not None:
                handlers = self._subscribers.get(topic)
                if handlers and handler in handlers:
                    handlers.remove(handler)
                return

            if handler in self._wildcard_subscribers:
                self._wildcard_subscribers.remove(handler)
            for handlers in self._subscribers.values():
                if handler in handlers:
                    handlers.remove(handler)

    def publish(self, topic: str, payload: Any = None) -> None:
        """Publish payload to all subscribers of topic and wildcard subscribers."""
        if payload is None:
            event_payload: Any = {}
        elif isinstance(payload, dict):
            event_payload = dict(payload)
        else:
            event_payload = payload
        with self._lock:
            targets = list(self._subscribers.get(topic, ())) + list(self._wildcard_subscribers)
        for handler in targets:
            handler(topic, event_payload)
