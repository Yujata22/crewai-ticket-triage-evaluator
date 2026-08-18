from ticket_triage.config import (
    PRIORITY_RULES,
    build_policy_context,
    get_service_ownership,
)
from ticket_triage.schemas import Priority


def test_priority_rules_contain_expected_slas() -> None:
    assert PRIORITY_RULES[Priority.P0].sla_hours == 1
    assert PRIORITY_RULES[Priority.P1].sla_hours == 4
    assert PRIORITY_RULES[Priority.P2].sla_hours == 24
    assert PRIORITY_RULES[Priority.P3].sla_hours == 72


def test_service_alias_resolves_ownership() -> None:
    ownership = get_service_ownership("LOGIN")

    assert ownership is not None
    assert ownership.owning_team == ("Identity and Access Management")


def test_unknown_service_returns_none() -> None:
    assert get_service_ownership("Unknown Service") is None


def test_policy_context_contains_shared_rules() -> None:
    context = build_policy_context()

    assert "Priority and SLA policy:" in context
    assert "Service ownership policy:" in context
    assert "RACI assignment rules:" in context
    assert "Payments Engineering" in context
