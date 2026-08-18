from collections import Counter
from pathlib import Path

from pydantic import TypeAdapter

from ticket_triage.schemas import LabeledTicket

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATASET_PATH = PROJECT_ROOT / "data" / "synthetic" / "tickets.json"

LABELED_TICKETS_ADAPTER = TypeAdapter(list[LabeledTicket])


def load_labeled_tickets(
    path: str | Path | None = None,
) -> list[LabeledTicket]:
    """Load and validate labeled synthetic tickets."""

    dataset_path = Path(path) if path else DEFAULT_DATASET_PATH

    if not dataset_path.exists():
        raise FileNotFoundError(f"Dataset was not found: {dataset_path}")

    records = LABELED_TICKETS_ADAPTER.validate_json(dataset_path.read_text(encoding="utf-8"))

    if not records:
        raise ValueError("The evaluation dataset is empty.")

    ticket_ids = [record.ticket.ticket_id for record in records]
    counts = Counter(ticket_ids)

    duplicates = sorted(ticket_id for ticket_id, count in counts.items() if count > 1)

    if duplicates:
        duplicate_list = ", ".join(duplicates)
        raise ValueError(f"Duplicate ticket IDs found: {duplicate_list}")

    return records
