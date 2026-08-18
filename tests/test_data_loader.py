from pathlib import Path

import pytest

from ticket_triage.data_loader import load_labeled_tickets


def test_default_dataset_loads_successfully() -> None:
    records = load_labeled_tickets()

    assert len(records) == 5
    assert records[0].ticket.ticket_id == "SYN-001"


def test_dataset_ticket_ids_are_unique() -> None:
    records = load_labeled_tickets()

    ticket_ids = [
        record.ticket.ticket_id
        for record in records
    ]

    assert len(ticket_ids) == len(set(ticket_ids))


def test_missing_dataset_raises_error(
    tmp_path: Path,
) -> None:
    missing_path = tmp_path / "missing.json"

    with pytest.raises(
        FileNotFoundError,
        match="Dataset was not found",
    ):
        load_labeled_tickets(missing_path)
