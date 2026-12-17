from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

from .infrai_client import InfraiClient, SuppressionRecord


@dataclass(frozen=True)
class BounceEvent:
    message_id: str
    email: str
    bounce_type: str
    release: str


class SuppressionWriter(Protocol):
    def suppression_check(self, email: str) -> Any: ...
    def suppression_add(self, record: SuppressionRecord) -> Any: ...


def handle_event(event: BounceEvent, client: SuppressionWriter | InfraiClient) -> dict[str, Any]:
    if event.bounce_type != "hard":
        return {"action": "observed", "release": event.release, "message_id": event.message_id}
    current = client.suppression_check(event.email)
    if current:
        return {"action": "already_suppressed", "release": event.release, "message_id": event.message_id}
    client.suppression_add(SuppressionRecord(event.email))
    return {"action": "suppressed", "release": event.release, "message_id": event.message_id}
