import json
from unittest.mock import Mock

from ticket_triage.baseline import (
    build_baseline_prompt,
    extract_json_object,
    run_baseline,
)
from ticket_triage.schemas import TicketInput


def sample_ticket() -> TicketInput:
    return TicketInput(
        ticket_id="TEST-001",
        title="Payment API returns errors",
        description="Multiple users receive errors while submitting payments.",
        service="payments",
        business_impact="Multiple customers cannot complete checkout.",
    )


def valid_response() -> dict:
    return {
        "ticket_id": "TEST-001",
        "category": "incident",
        "priority": "P1",
        "owning_team": "Payments Engineering",
        "raci": {
            "responsible": "Payments Engineering",
            "accountable": "Payments Service Owner",
            "consulted": ["Observability Platform"],
            "informed": ["Customer Support"],
        },
        "sla_hours": 4,
        "confidence": 0.9,
        "human_review_required": False,
        "missing_information": [],
        "rationale": (
            "Multiple customers cannot complete payments, creating "
            "significant customer and revenue impact."
        ),
    }


def test_extract_json_from_markdown_response():
    response = f"```json\n{json.dumps(valid_response())}\n```"

    extracted = extract_json_object(response)

    assert json.loads(extracted) == valid_response()


def test_prompt_contains_ticket_and_policy():
    prompt = build_baseline_prompt(sample_ticket())

    assert "TEST-001" in prompt
    assert "Payments Engineering" in prompt
    assert "Priority and SLA policy" in prompt


def test_run_baseline_returns_valid_recommendation():
    llm = Mock()
    llm.call.return_value = json.dumps(valid_response())

    result = run_baseline(sample_ticket(), llm=llm)

    assert result.recommendation.priority.value == "P1"
    assert result.recommendation.owning_team == "Payments Engineering"
    assert result.recommendation.sla_hours == 4
    assert result.latency_seconds >= 0
