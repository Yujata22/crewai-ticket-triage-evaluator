import pytest
from pydantic import ValidationError

from ticket_triage.schemas import (
    GroundTruth,
    LabeledTicket,
    Priority,
    RACIAssignment,
    TicketCategory,
    TicketInput,
    TriageRecommendation,
)


def sample_raci() -> RACIAssignment:
    return RACIAssignment(
        responsible="Payments Engineering",
        accountable="Payments Service Owner",
        consulted=["Database Engineering"],
        informed=["Customer Support"],
    )


def test_labeled_ticket_is_valid() -> None:
    record = LabeledTicket(
        ticket=TicketInput(
            ticket_id="SYN-001",
            title="Payment authorization failures",
            description=(
                "Multiple customers cannot complete payment authorization."
            ),
            service="Payments",
            business_impact="Checkout failures for active customers.",
        ),
        expected=GroundTruth(
            category=TicketCategory.INCIDENT,
            priority=Priority.P1,
            owning_team="Payments Engineering",
            raci=sample_raci(),
            sla_hours=4,
        ),
    )

    payload = record.model_dump(mode="json")

    assert payload["ticket"]["ticket_id"] == "SYN-001"
    assert payload["expected"]["priority"] == "P1"
    assert payload["expected"]["raci"]["accountable"] == (
        "Payments Service Owner"
    )


def test_recommendation_rejects_invalid_confidence() -> None:
    with pytest.raises(ValidationError):
        TriageRecommendation(
            ticket_id="SYN-001",
            category=TicketCategory.INCIDENT,
            priority=Priority.P1,
            owning_team="Payments Engineering",
            raci=sample_raci(),
            sla_hours=4,
            confidence=1.5,
            rationale=(
                "Payment failures affect active customers and require "
                "immediate investigation."
            ),
        )


def test_unknown_fields_are_rejected() -> None:
    with pytest.raises(ValidationError):
        TicketInput(
            ticket_id="SYN-002",
            title="Access request",
            description="An engineer requires access to the analytics service.",
            unsupported_field="unexpected",
        )
