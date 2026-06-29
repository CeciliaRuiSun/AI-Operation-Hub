from types import SimpleNamespace

from app.services.token_tracker import TokenTracker, estimate_openai_cost


class TraceSpy:
    def __init__(self) -> None:
        self.records = []

    def record_token_usage(self, record) -> None:
        self.records.append(record)


def test_token_tracker_records_normalized_usage() -> None:
    trace = TraceSpy()
    tracker = TokenTracker(trace=trace, enabled=True)

    record = tracker.record(
        usage=SimpleNamespace(input_tokens=10, output_tokens=5),
        user_id=None,
        agent_name="operations_agent",
        model="gpt-4.1-mini",
        latency_ms=12.5,
    )

    assert record is not None
    assert record.prompt_tokens == 10
    assert record.completion_tokens == 5
    assert record.total_tokens == 15
    assert trace.records == [record]


def test_estimate_openai_cost_is_centralized() -> None:
    assert estimate_openai_cost("gpt-4.1-mini", 1_000_000, 1_000_000) == 2.0

