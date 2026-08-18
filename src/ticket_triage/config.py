from dataclasses import dataclass

from ticket_triage.schemas import Priority


@dataclass(frozen=True)
class PriorityRule:
    definition: str
    sla_hours: int


@dataclass(frozen=True)
class ServiceOwnership:
    owning_team: str
    accountable_role: str


PRIORITY_RULES: dict[Priority, PriorityRule] = {
    Priority.P0: PriorityRule(
        definition=(
            "Complete service outage, confirmed security emergency, "
            "or widespread inability for customers to use a critical service."
        ),
        sla_hours=1,
    ),
    Priority.P1: PriorityRule(
        definition=(
            "Severe service degradation or major customer impact "
            "where a critical function remains partially available."
        ),
        sla_hours=4,
    ),
    Priority.P2: PriorityRule(
        definition=(
            "Limited customer or team impact, standard access request, "
            "or technical defect with a reasonable workaround."
        ),
        sla_hours=24,
    ),
    Priority.P3: PriorityRule(
        definition=(
            "Documentation issue, minor improvement, general question, "
            "or low-impact task that does not block current work."
        ),
        sla_hours=72,
    ),
}


SERVICE_OWNERSHIP: dict[str, ServiceOwnership] = {
    "identity": ServiceOwnership(
        owning_team="Identity and Access Management",
        accountable_role="Identity Service Owner",
    ),
    "payments": ServiceOwnership(
        owning_team="Payments Engineering",
        accountable_role="Payments Service Owner",
    ),
    "analytics warehouse": ServiceOwnership(
        owning_team="Data Platform",
        accountable_role="Data Platform Owner",
    ),
    "continuous integration": ServiceOwnership(
        owning_team="Developer Productivity",
        accountable_role="CI Platform Owner",
    ),
    "observability": ServiceOwnership(
        owning_team="Observability Platform",
        accountable_role="Observability Platform Owner",
    ),
}


SERVICE_ALIASES: dict[str, str] = {
    "authentication": "identity",
    "login": "identity",
    "payment": "payments",
    "checkout": "payments",
    "analytics": "analytics warehouse",
    "data warehouse": "analytics warehouse",
    "ci": "continuous integration",
    "ci/cd": "continuous integration",
    "monitoring": "observability",
}


RACI_POLICY = """
RACI assignment rules:
- Responsible: the team performing the investigation or implementation.
- Accountable: exactly one service owner answerable for the outcome.
- Consulted: teams, specialists, dependencies, or approvers whose input is required.
- Informed: stakeholders who need progress or resolution updates.
- Do not assign every team to every RACI role.
- Request human review when ownership cannot be determined from the ticket.
""".strip()


def normalize_service_name(service: str) -> str:
    """Normalize a service name and resolve known aliases."""

    normalized = service.strip().lower()
    return SERVICE_ALIASES.get(normalized, normalized)


def get_service_ownership(
    service: str | None,
) -> ServiceOwnership | None:
    """Return ownership information for a known service."""

    if not service:
        return None

    normalized = normalize_service_name(service)
    return SERVICE_OWNERSHIP.get(normalized)


def build_policy_context() -> str:
    """Build shared policy text for the baseline and CrewAI prompts."""

    priority_lines = []

    for priority, rule in PRIORITY_RULES.items():
        priority_lines.append(
            f"{priority.value}: {rule.definition} Target SLA: {rule.sla_hours} hours."
        )

    ownership_lines = []

    for service, ownership in SERVICE_OWNERSHIP.items():
        ownership_lines.append(
            f"{service}: owning team={ownership.owning_team}; "
            f"accountable role={ownership.accountable_role}."
        )

    return "\n".join(
        [
            "Priority and SLA policy:",
            *priority_lines,
            "",
            "Service ownership policy:",
            *ownership_lines,
            "",
            RACI_POLICY,
            "",
            (
                "Priority must be based on business impact, affected users, "
                "scope, and workaround availability. Do not prioritize a "
                "ticket only because its wording sounds urgent."
            ),
        ]
    )
