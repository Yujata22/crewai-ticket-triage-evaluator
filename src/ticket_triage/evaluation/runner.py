import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

from pydantic import TypeAdapter

from ticket_triage.baseline import run_baseline
from ticket_triage.crew.workflow import run_crew
from ticket_triage.evaluation.metrics import score_recommendation
from ticket_triage.llm_config import load_llm_config
from ticket_triage.schemas import LabeledTicket

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATASET_PATH = PROJECT_ROOT / "data" / "synthetic" / "tickets.json"


def load_records() -> list[LabeledTicket]:
    return TypeAdapter(list[LabeledTicket]).validate_json(
        DATASET_PATH.read_text()
    )


def evaluate_record(
    record: LabeledTicket,
    architecture: str,
) -> dict:
    model_calls = 1 if architecture == "baseline" else 3

    try:
        if architecture == "baseline":
            run = run_baseline(record.ticket)
        else:
            run = run_crew(record.ticket)

        scores = score_recommendation(
            run.recommendation,
            record.expected,
        )

        return {
            "ticket_id": record.ticket.ticket_id,
            "architecture": architecture,
            "valid_output": True,
            "latency_seconds": round(run.latency_seconds, 3),
            "model_calls": model_calls,
            "api_cost_usd": 0.0,
            **scores,
            "prediction": run.recommendation.model_dump(mode="json"),
            "expected": record.expected.model_dump(mode="json"),
            "error": None,
        }
    except Exception as error:  # noqa: BLE001
        return {
            "ticket_id": record.ticket.ticket_id,
            "architecture": architecture,
            "valid_output": False,
            "latency_seconds": None,
            "model_calls": model_calls,
            "api_cost_usd": 0.0,
            "prediction": None,
            "expected": record.expected.model_dump(mode="json"),
            "error": str(error),
        }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--architecture",
        choices=["baseline", "crewai", "both"],
        default="both",
    )
    parser.add_argument("--limit", type=int, default=2)
    parser.add_argument(
        "--output",
        default="data/results/evaluation_results.json",
    )
    args = parser.parse_args()

    records = load_records()[: args.limit]
    architectures = (
        ["baseline", "crewai"]
        if args.architecture == "both"
        else [args.architecture]
    )

    results = []

    for record in records:
        for architecture in architectures:
            print(
                f"Evaluating {record.ticket.ticket_id} "
                f"with {architecture}...",
                flush=True,
            )
            result = evaluate_record(record, architecture)
            results.append(result)

            status = "passed" if result["valid_output"] else "failed"
            print(f"  {status}", flush=True)

    config = load_llm_config()
    payload = {
        "metadata": {
            "generated_at": datetime.now(UTC).isoformat(),
            "provider": config.provider,
            "model": config.model,
            "dataset": str(DATASET_PATH.relative_to(PROJECT_ROOT)),
            "tickets_evaluated": len(records),
            "local_api_cost_usd": 0.0,
        },
        "results": results,
    }

    output_path = PROJECT_ROOT / args.output
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2))

    successful = sum(result["valid_output"] for result in results)
    print(
        f"\nSaved {len(results)} runs to {output_path}",
        flush=True,
    )
    print(
        f"Valid structured outputs: {successful}/{len(results)}",
        flush=True,
    )


if __name__ == "__main__":
    main()
