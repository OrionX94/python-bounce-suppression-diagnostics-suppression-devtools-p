from __future__ import annotations

import json
from wsgiref.simple_server import make_server
from typing import Any

from .bounce_policy import BounceEvent, handle_event
from .infrai_client import InfraiClient


def application(environ: dict[str, Any], start_response: Any) -> list[bytes]:
    if environ.get("REQUEST_METHOD") != "POST" or environ.get("PATH_INFO") != "/diagnostics":
        start_response("404 Not Found", [("Content-Type", "application/json")])
        return [b'{"error":"not found"}']
    size = int(environ.get("CONTENT_LENGTH") or 0)
    event = BounceEvent(**json.loads(environ["wsgi.input"].read(size)))
    result = handle_event(event, InfraiClient())
    start_response("200 OK", [("Content-Type", "application/json")])
    return [json.dumps(result).encode("utf-8")]


if __name__ == "__main__":
    with make_server("127.0.0.1", 8080, application) as server:
        print("diagnostics service listening on http://127.0.0.1:8080")
        server.serve_forever()
