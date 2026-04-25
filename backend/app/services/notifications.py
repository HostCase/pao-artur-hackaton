from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Iterable

logger = logging.getLogger(__name__)


@dataclass
class PushPayload:
    title: str
    body: str
    data: dict


class NotificationService:
    """Stub push sender. Wire to FCM/APNs in production by replacing `_deliver`."""

    def send_to_tokens(self, tokens: Iterable[str], payload: PushPayload) -> int:
        sent = 0
        for token in tokens:
            if self._deliver(token, payload):
                sent += 1
        return sent

    def _deliver(self, token: str, payload: PushPayload) -> bool:
        logger.info("push -> %s :: %s | %s | %s", token[:12], payload.title, payload.body, payload.data)
        return True
