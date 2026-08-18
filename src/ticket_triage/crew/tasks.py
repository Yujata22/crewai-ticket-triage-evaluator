from crewai import Agent, Task

from ticket_triage.config import build_policy_context
from ticket_triage.schemas import TicketInput, TriageRecommendation


def build_impact_task(ticket: TicketInput, agent: Agent) -> Task:
    return Task(
        description=f"""
/no_think

Analyze this ticket's category, scope, business impact, priority, SLA,
confidence, missing information, and need for human review.

Use only evidence in the ticket. Follow the organizational policy exactly.

POLICY:
{build_policy_context()}

TICKET:
{ticket.model_dump_json(indent=2)}
""".strip(),
        expected_output=(
            "A concise, evidence-based impact analysis containing category, "
            "priority, SLA hours, confidence, missing facts, and review status."
        ),
        agent=agent,
    )


def build_ownership_task(
    ticket: TicketInput,
    agent: Agent,
    impact_task: Task,
) -> Task:
    return Task(
        description=f"""
/no_think

Determine the owning team and RACI assignment for this ticket. Use the impact
analysis supplied in context, but independently verify it against the policy.
Never assign every team to every role.

POLICY:
{build_policy_context()}

TICKET:
{ticket.model_dump_json(indent=2)}
""".strip(),
        expected_output=(
            "An ownership recommendation containing owning team, responsible, "
            "one accountable owner, consulted stakeholders, and informed stakeholders."
        ),
        agent=agent,
        context=[impact_task],
    )


def build_review_task(
    ticket: TicketInput,
    agent: Agent,
    impact_task: Task,
    ownership_task: Task,
) -> Task:
    return Task(
        description=f"""
/no_think

Produce the final recommendation by reviewing the two specialist analyses.

Requirements:
- Preserve ticket_id exactly as {ticket.ticket_id}.
- Resolve disagreements using the organizational policy.
- Verify that priority and SLA hours match.
- Do not invent missing facts.
- Set human_review_required when ownership or impact is uncertain.
- Provide an evidence-based rationale of at least 20 characters.
- Return only the required structured result.

POLICY:
{build_policy_context()}

ORIGINAL TICKET:
{ticket.model_dump_json(indent=2)}
""".strip(),
        expected_output="One complete policy-compliant triage recommendation.",
        agent=agent,
        context=[impact_task, ownership_task],
        output_pydantic=TriageRecommendation,
    )
