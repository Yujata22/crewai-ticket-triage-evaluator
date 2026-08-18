from dataclasses import dataclass
from time import perf_counter

from crewai import LLM, Crew, Process
from pydantic import ValidationError

from ticket_triage.baseline import extract_json_object
from ticket_triage.crew.agents import (
    build_impact_agent,
    build_ownership_agent,
    build_review_agent,
)
from ticket_triage.crew.tasks import (
    build_impact_task,
    build_ownership_task,
    build_review_task,
)
from ticket_triage.llm_client import build_llm
from ticket_triage.schemas import TicketInput, TriageRecommendation


class CrewOutputError(RuntimeError):
    """Raised when CrewAI returns an invalid final result."""


@dataclass(frozen=True)
class CrewRun:
    recommendation: TriageRecommendation
    latency_seconds: float
    raw_response: str


def run_crew(
    ticket: TicketInput,
    llm: LLM | None = None,
) -> CrewRun:
    model = llm or build_llm()

    impact_agent = build_impact_agent(model)
    ownership_agent = build_ownership_agent(model)
    review_agent = build_review_agent(model)

    impact_task = build_impact_task(ticket, impact_agent)
    ownership_task = build_ownership_task(
        ticket,
        ownership_agent,
        impact_task,
    )
    review_task = build_review_task(
        ticket,
        review_agent,
        impact_task,
        ownership_task,
    )

    crew = Crew(
        agents=[impact_agent, ownership_agent, review_agent],
        tasks=[impact_task, ownership_task, review_task],
        process=Process.sequential,
        memory=False,
        cache=False,
        verbose=False,
    )

    started_at = perf_counter()
    output = crew.kickoff()
    latency_seconds = perf_counter() - started_at

    raw_response = output.raw

    try:
        if output.pydantic is not None:
            recommendation = TriageRecommendation.model_validate(
                output.pydantic
            )
        else:
            recommendation = TriageRecommendation.model_validate_json(
                extract_json_object(raw_response)
            )
    except (ValidationError, ValueError) as error:
        raise CrewOutputError(
            f"Invalid CrewAI structured output: {error}"
        ) from error

    if recommendation.ticket_id != ticket.ticket_id:
        raise CrewOutputError(
            "The recommendation ticket_id does not match the input ticket"
        )

    return CrewRun(
        recommendation=recommendation,
        latency_seconds=latency_seconds,
        raw_response=raw_response,
    )
