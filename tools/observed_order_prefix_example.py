"""Small teaching example, not the original paper's optimizer."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Order:
    placed: int
    received: int | None

def observed_prefix(orders, n):
    out = []
    for order in orders:  # input order is the order placed
        if order.received is None or order.received > n:
            break
        if order.received < order.placed:
            raise ValueError("An order cannot arrive before it is placed")
        out.append(order.received - order.placed)
    return out

def replay(demands, observed_leads, s, S, initial=7):
    inventory, pending, placed = initial, [], 0
    out = []
    for day, demand in enumerate(demands, 1):
        arrival = sum(q for date, q in pending if date == day)
        pending = [(date, q) for date, q in pending if date != day]
        inventory += arrival
        position = inventory + sum(q for _, q in pending)
        quantity = 0
        if position <= s:
            if placed == len(observed_leads):
                break
            quantity = S - position
            lead = observed_leads[placed]
            placed += 1
            if lead == 0:
                inventory += quantity
            else:
                pending.append((day + lead, quantity))
        inventory -= demand  # negative is an outstanding order, not unrecorded lost demand
        cost = max(0, inventory) + 4 * max(0, -inventory) + 3 * bool(quantity)
        out.append(dict(day=day, demand=demand, order=quantity, ending=inventory, cost=cost))
    return out

if __name__ == "__main__":
    demand = [4, 3, 6, 4, 2, 5]
    order_log = [Order(1, 3), Order(2, None), Order(3, 4)]
    leads = observed_prefix(order_log, n=6)
    assert leads == [2]
    a = replay(demand, leads, s=5, S=6)
    b = replay(demand, leads, s=2, S=10)
    horizon = min(len(a), len(b))
    assert (len(a), len(b), horizon) == (2, 4, 2)
    assert (sum(r["cost"] for r in a), sum(r["cost"] for r in b)) == (6, 70)
    assert (sum(r["cost"] for r in a[:horizon]), sum(r["cost"] for r in b[:horizon])) == (6, 3)
    for name, series in (("A", a), ("B", b)):
        print(name, "records:", series, "common-horizon cost:", sum(r["cost"] for r in series[:horizon]))
    # Verifies both the information boundary and the dependence of the horizon on the rule.
    assert observed_prefix([Order(1, 3), Order(2, 7), Order(3, 4)], n=6)==[2]
    assert observed_prefix([Order(1, 3), Order(2, 7), Order(3, 4)], n=7)==[2,5,1]
    assert not replay(demand, [], s=8, S=10)
