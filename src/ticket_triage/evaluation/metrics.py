from ticket_triage.schemas import GroundTruth, TriageRecommendation


def normalize(value: str) -> str:
    return " ".join(value.casefold().split())


def same_members(left: list[str], right: list[str]) -> bool:
    return {normalize(item) for item in left} == {
        normalize(item) for item in right
    }


def score_recommendation(
    prediction: TriageRecommendation,
    expected: GroundTruth,
) -> dict[str, bool | float]:
    scores = {
        "category_correct": prediction.category == expected.category,
        "priority_correct": prediction.priority == expected.priority,
        "owner_correct": (
            normalize(prediction.owning_team)
            == normalize(expected.owning_team)
        ),
        "sla_correct": prediction.sla_hours == expected.sla_hours,
        "responsible_correct": (
            normalize(prediction.raci.responsible)
            == normalize(expected.raci.responsible)
        ),
        "accountable_correct": (
            normalize(prediction.raci.accountable)
            == normalize(expected.raci.accountable)
        ),
        "consulted_correct": same_members(
            prediction.raci.consulted,
            expected.raci.consulted,
        ),
        "informed_correct": same_members(
            prediction.raci.informed,
            expected.raci.informed,
        ),
    }

    core_fields = [
        scores["category_correct"],
        scores["priority_correct"],
        scores["owner_correct"],
        scores["sla_correct"],
    ]

    raci_fields = [
        scores["responsible_correct"],
        scores["accountable_correct"],
        scores["consulted_correct"],
        scores["informed_correct"],
    ]

    return {
        **scores,
        "core_accuracy": sum(core_fields) / len(core_fields),
        "raci_accuracy": sum(raci_fields) / len(raci_fields),
        "overall_accuracy": sum(scores.values()) / len(scores),
        "exact_match": all(scores.values()),
    }