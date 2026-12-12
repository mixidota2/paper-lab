"""Count disjoint reading paths in two synthetic, equal-sized arms."""
import json
from pathlib import Path

PATHS = ("changed_row", "other_rows", "search", "no_progress")
FIXTURE = {"control": (20, 35, 45, 900), "treatment": (35, 27, 38, 900)}


def summarize(counts, assigned):
    if len(counts) != len(PATHS) or any(type(n) is not int or n < 0 for n in counts):
        raise ValueError("expected four nonnegative integer counts")
    if assigned <= 0 or sum(counts) != assigned:
        raise ValueError("counts must cover all assigned accounts")
    return {"assigned": assigned, "paths": dict(zip(PATHS, counts)),
            "readers": sum(counts[:-1])}


def evaluate():
    control, treatment = (summarize(counts, 1000) for counts in FIXTURE.values())
    differences = {p: treatment["paths"][p] - control["paths"][p] for p in PATHS}
    differences["all_readers"] = treatment["readers"] - control["readers"]
    return {"fixture": "synthetic", "control": control, "treatment": treatment,
            "difference_accounts": differences,
            "difference_percentage_points": {p: d / 10 for p, d in differences.items()}}


if __name__ == "__main__":
    Path(__file__).with_name("results.json").write_text(
        json.dumps(evaluate(), indent=2) + "\n", encoding="utf-8"
    )
