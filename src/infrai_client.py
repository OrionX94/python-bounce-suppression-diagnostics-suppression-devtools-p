from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any, Mapping


class InfraiError(RuntimeError):
    def __init__(self, error: Any, status: int) -> None:
        super().__init__(str(error))
        self.error = error
        self.status = status


@dataclass(frozen=True)
class SuppressionRecord:
    email: str


class InfraiClient:
    """Small envelope-aware client for the three calls used by this service."""

    def __init__(self, api_key: str | None = None, opener: Any = urllib.request.urlopen) -> None:
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]
        self.opener = opener
        self.base_url = "https://api.infrai.cc"

    def _request(self, method: str, path: str, body: Mapping[str, Any] | None = None,
                 query: Mapping[str, str] | None = None) -> Any:
        url = self.base_url + path
        if query:
            url += "?" + urllib.parse.urlencode(query)
        payload = None if body is None else json.dumps(body).encode("utf-8")
        request = urllib.request.Request(url, data=payload, method=method)
        request.add_header("Authorization", f"Bearer {self.api_key}")
        request.add_header("Content-Type", "application/json")
        for attempt in range(3):
            try:
                with self.opener(request) as response:
                    status = response.status
                    envelope = json.loads(response.read().decode("utf-8"))
                if not envelope.get("ok"):
                    raise InfraiError(envelope.get("error"), status)
                return envelope.get("data")
            except urllib.error.HTTPError as exc:
                raw = exc.read().decode("utf-8")
                envelope = json.loads(raw)
                if not envelope.get("ok"):
                    if exc.code == 429 and attempt < 2:
                        delay = float(exc.headers.get("Retry-After", 2 ** attempt))
                        time.sleep(delay)
                        continue
                    raise InfraiError(envelope.get("error"), exc.code) from exc
                raise InfraiError(envelope.get("error"), exc.code)

    def suppression_check(self, email: str) -> Any:
        return self._request("GET", f"/v1/email/suppression/check/{urllib.parse.quote(email, safe='')}")

    def suppression_add(self, record: SuppressionRecord) -> Any:
        # Canonical call shape: infrai.email.suppression.add
        return self._request("POST", "/v1/email/suppression/add", {"email": record.email})

    def event_list(self, message_id: str) -> Any:
        return self._request("GET", "/v1/email/event/list", query={"message_id": message_id})
