from src.bounce_policy import BounceEvent, handle_event
from src.infrai_client import SuppressionRecord


class FakeClient:
    def __init__(self) -> None:
        self.records: set[str] = set()
        self.writes: list[SuppressionRecord] = []

    def suppression_check(self, email: str) -> bool:
        return email in self.records

    def suppression_add(self, record: SuppressionRecord) -> None:
        self.records.add(record.email)
        self.writes.append(record)


def test_hard_bounce_suppresses_once_and_soft_bounce_is_observed() -> None:
    client = FakeClient()
    hard = BounceEvent("msg-42", "dev@example.com", "hard", "2026.10")
    soft = BounceEvent("msg-43", "qa@example.com", "soft", "2026.10")

    assert handle_event(hard, client)["action"] == "suppressed"
    assert handle_event(hard, client)["action"] == "already_suppressed"
    assert handle_event(soft, client)["action"] == "observed"
    assert [record.email for record in client.writes] == ["dev@example.com"]
