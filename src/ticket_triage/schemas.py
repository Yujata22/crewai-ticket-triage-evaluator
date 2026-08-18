from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class StrictModel(BaseModel):
    """Base model shared by all project schemas."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )


class TicketSource(str, Enum):
    SYNTHETIC = "synthetic"
    GITHUB = "github"
    MANUAL = "manual"


class TicketCategory(str, Enum):
    INCIDENT = "incident"
    BUG = "bug"
    ACCESS_REQUEST = "access_request"
    SERVICE_REQUEST = "service_request"
    OPERATIONAL_TASK = "operational_task"
    DOCUMENTATION = "documentation"
    QUESTION = "question"


class Priority(str, Enum):
    P0 = "P0"
    P1 = "P1"
    P2 = "P2"
    P3 = "P3"


class RACIAssignment(StrictModel):
    """Responsibility assignments for a ticket."""

    responsible: str = Field(
        min_length=2,
        description="Team or person performing the work.",
    )
    accountable: str = Field(
        min_length=2,
        description="Single owner accountable for the outcome.",
    )
    consulted: list[str] = Field(
        default_factory=list,
        description="Teams or people whose input is required.",
    )
    informed: list[str] = Field(
        default_factory=list,
        description="Teams or people who should receive updates.",
    )


class TicketInput(StrictModel):
    """Normalized input accepted by both evaluated systems."""

    ticket_id: str = Field(min_length=1)
    title: str = Field(min_length=3)
    description: str = Field(min_length=10)

    source: TicketSource = TicketSource.SYNTHETIC
    service: str | None = None
    business_impact: str | None = None

    labels: list[str] = Field(default_factory=list)
    current_assignees: list[str] = Field(default_factory=list)

    created_at: str | None = None
    updated_at: str | None = None
    source_url: str | None = None


class GroundTruth(StrictModel):
    """Human-defined expected answer for a synthetic ticket."""

    category: TicketCategory
    priority: Priority
    owning_team: str = Field(min_length=2)
    raci: RACIAssignment
    sla_hours: int = Field(ge=1, le=720)


class LabeledTicket(StrictModel):
    """Synthetic evaluation record containing input and expected output."""

    ticket: TicketInput
    expected: GroundTruth


class TriageRecommendation(StrictModel):
    """Structured prediction produced by the baseline or CrewAI."""

    ticket_id: str = Field(min_length=1)

    category: TicketCategory
    priority: Priority
    owning_team: str = Field(min_length=2)

    raci: RACIAssignment
    sla_hours: int = Field(ge=1, le=720)

    confidence: float = Field(ge=0.0, le=1.0)
    human_review_required: bool = False
    missing_information: list[str] = Field(default_factory=list)

    rationale: str = Field(
        min_length=20,
        description="Evidence-based explanation for the recommendation.",
    )
