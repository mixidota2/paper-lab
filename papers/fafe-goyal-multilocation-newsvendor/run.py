"""Regenerate the Fafe–Goyal teaching fixture, not the authors' results."""
import argparse
import json
from decimal import Context, Decimal, ROUND_HALF_EVEN, localcontext
from itertools import permutations
from pathlib import Path

STATUS = {"mechanism":"PARTIAL", "performance":"NOT TESTED",
          "scaling":"NOT TESTED", "production_applicability":"NOT TESTED"}


# Binary float powers delegate to the platform math library, which can change
# the last serialized digit. Calculate in a fixed decimal context and round
# only the exported results, not intermediate values.
FIXTURE_CONTEXT = Context(prec=40, rounding=ROUND_HALF_EVEN)
OUTPUT_UNIT = Decimal("0.000000000000001")


def evaluate(q, money):
    total = 2*q
    unsettled = (4-total)**3/24
    holding = total-2+unsettled
    moved = (2-q)**2/2-unsettled
    values = dict(initial_per_store=q, initial_total=total, holding_cost=holding,
                  backlog_cost=4*unsettled, transfer_cost=money*moved,
                  expected_total_cost=holding+4*unsettled+money*moved, transferred_units=moved)
    return {key: float(value.quantize(OUTPUT_UNIT)) for key, value in values.items()}


def comparison(money):
    alpha = money/5
    u = Decimal("0.4")/(alpha+(alpha**2+Decimal("1.6")*(1-alpha)).sqrt())
    return {"unit_transfer_cost":float(money), "joint_stocking":evaluate(2*(1-u),money),
            "independent_stocking":evaluate(Decimal("1.6"),money)}


def compute():
    matchings = [{"origins":[0,3], "destinations":list(dest),
                  "cost":sum(abs(s-d) for s,d in zip((0,3),dest))}
                 for dest in permutations((2,5))]
    with localcontext(FIXTURE_CONTEXT):
        policies = [comparison(Decimal(t)/20) for t in range(101)]
    return {"verification":STATUS, "kind":"synthetic",
            "assumptions":{"holding_cost":1,"backlog_cost":4,"independent_uniform_demand":[0,2]},
            "policies":policies,
            "route_example":{"nearest_first_cost":6,"min_full_match_cost":min(x["cost"] for x in matchings),
                             "matchings":matchings}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path(__file__).with_name("results.json"))
    args = parser.parse_args()
    args.out.write_text(json.dumps(compute(),indent=2,allow_nan=False)+"\n",encoding="utf-8")


if __name__ == "__main__":
    main()
