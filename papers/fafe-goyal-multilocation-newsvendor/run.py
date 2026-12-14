"""Regenerate the Fafe–Goyal teaching fixture, not the authors' results."""
import argparse
import json
from itertools import permutations
from math import sqrt
from pathlib import Path

STATUS = {"mechanism":"PARTIAL", "performance":"NOT TESTED",
          "scaling":"NOT TESTED", "production_applicability":"NOT TESTED"}


def evaluate(q, money):
    total = 2*q
    unsettled = (4-total)**3/24
    holding = total-2+unsettled
    moved = (2-q)**2/2-unsettled
    return dict(initial_per_store=q, initial_total=total, holding_cost=holding,
                backlog_cost=4*unsettled, transfer_cost=money*moved,
                expected_total_cost=holding+4*unsettled+money*moved, transferred_units=moved)


def comparison(money):
    alpha = money/5
    u = .4/(alpha+sqrt(alpha**2+1.6*(1-alpha)))
    return {"unit_transfer_cost":money, "joint_stocking":evaluate(2*(1-u),money),
            "independent_stocking":evaluate(1.6,money)}


def compute():
    matchings = [{"origins":[0,3], "destinations":list(dest),
                  "cost":sum(abs(s-d) for s,d in zip((0,3),dest))}
                 for dest in permutations((2,5))]
    return {"verification":STATUS, "kind":"synthetic",
            "assumptions":{"holding_cost":1,"backlog_cost":4,"independent_uniform_demand":[0,2]},
            "policies":[comparison(t/20) for t in range(101)],
            "route_example":{"nearest_first_cost":6,"min_full_match_cost":min(x["cost"] for x in matchings),
                             "matchings":matchings}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path(__file__).with_name("results.json"))
    args = parser.parse_args()
    args.out.write_text(json.dumps(compute(),indent=2,allow_nan=False)+"\n",encoding="utf-8")


if __name__ == "__main__":
    main()
