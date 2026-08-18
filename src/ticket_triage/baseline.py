import json
import re
from dataclasses import dataclass
from time import perf_counter

from crewai import LLM
from pydantic import ValidationError

from ticket_triage.config import build_policy_context
from ticket_triage.llm_client import build_llm
from ticket_triage.schemas import TicketInput, TriageRecommendation


class BaselineOutputError(RuntimeError):
    """Raised when the baseline returns an invalid response."""


@dataclass(frozen=True)
class BaselineRun:
    recommendation: TriageRecommendation
    latency_seconds: float
    raw_response: str


def extract_json_object(response: str) -> str:
    """Extract the first complete JSON object from an LLM response."""

    cleaned = re.sub(
        r"<think>.*?</think>",
        "",
        response,
        flags=re.DOTALL,
    ).strip()

    cleaned = cleaned.replace("```json", "").replace("```", "").strip()

    start = cleaned.find("{")
    end = cleaned.rfind("}")

    if start == -1 or end == -1 or end <= start:
        raise BaselineOutputError("The model response did not contain a JSON object")

    return cleaned[start : end + 1]


def build_baseline_prompt(ticket: TicketInput) -> str:
    schema = json.dumps(
        TriageRecommendation.model_json_schema(),
        indent=2,
    )

    return f"""
/no_think

You are a technical support ticket triage specialist.

Analyze the ticket using the supplied organizational policy. Produce one
structured recommendation. Do not invent business impact, ownership, or
missing facts.

Important requirements:
- Preserve the exact ticket_id.
- Assign exactly one category, priority, owning team, and accountable owner.
- Follow the priority-to-SLA mapping in the policy.
- Set human_review_required to true when evidence is insufficient.
- Identify missing information rather than inventing it.
- Return only one valid JSON object.
- Do not include markdown or explanatory text outside the JSON.

ORGANIZATIONAL POLICY:
{build_policy_context()}

TICKET:
{ticket.model_dump_json(indent=2)}

REQUIRED JSON SCHEMA:
{schema}
""".strip()


def run_baseline(
    ticket: TicketInput,
    llm: LLM | None = None,
) -> BaselineRun:
    model = llm or build_llm()
    prompt = build_baseline_prompt(ticket)

    started_at = perf_counter()
    raw_response = str(model.call(prompt))
    latency_seconds = perf_counter() - started_at

    try:
        recommendation = TriageRecommendation.model_validate_json(
            extract_json_object(raw_response)
        )
    except (ValidationError, ValueError) as error:
        raise BaselineOutputError(
            f"Invalid structured output: {error}"
        ) from error

    if recommendation.ticket_id != ticket.ticket_id:
        raise BaselineOutputError(
            "The recommendation ticket_id does not match the input ticket"
        )

    return BaselineRun(
        recommendation=recommendation,
        latency_seconds=latency_seconds,
        raw_response=raw_response,
    )
