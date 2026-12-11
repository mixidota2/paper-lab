"""Replay a fictitious single-store, single-item promotion plan at its deadline."""
from dataclasses import dataclass
import json


@dataclass(frozen=True)
class Plan:
    target_day: int
    revision: int
    available_hour: int
    promotion: bool


def plan_at(records: list[Plan], day: int, cutoff: int) -> bool | None:
    """A missing plan is distinct from an explicit plan not to run a promotion."""
    revisions = [r for r in records if r.target_day == day and r.available_hour <= cutoff]
    if len({r.revision for r in revisions}) != len(revisions):
        raise ValueError('resolve conflicting revisions before backtesting')
    latest = max(revisions, key=lambda r: r.revision, default=None)
    return latest.promotion if latest else None


def comparison() -> dict:
    # Tuesday is day 0, Wednesday is day 1. Hours index forward from Tuesday 00:00.
    records = [Plan(0, 1, 9, True), Plan(0, 2, 11, False),
               Plan(1, 1, 9, False), Plan(1, 2, 35, True)]
    actual_sales = [10, 16]

    def forecast(plans):
        if any(r is None for r in plans):
            raise ValueError('unknown plans cannot be coded as no promotion')
        return [10 + 6 * r for r in plans]

    predictions = {
        'ignore_plan': [10, 10],
        'as_of_cutoff': forecast([plan_at(records, 0, 10), plan_at(records, 1, 34)]),
        'later_plan': forecast([plan_at(records, 0, 11), plan_at(records, 1, 35)]),
    }
    return {'actual_sales': actual_sales, 'predictions': predictions,
            'mae_units': {k: sum(abs(p - s) for p, s in zip(v, actual_sales, strict=True)) / len(actual_sales)
                          for k, v in predictions.items()}}


if __name__ == '__main__':
    print(json.dumps(comparison(), indent=2))
