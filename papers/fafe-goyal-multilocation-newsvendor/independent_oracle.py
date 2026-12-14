"""Standard-library numerical check of the invented example, not author data."""
from itertools import product, permutations
from math import isclose

def per_state(q1, q2, d1, d2, ell):
    spare = max(q1-d1,0)+max(q2-d2,0)
    short = max(d1-q1,0)+max(d2-q2,0)
    transfer = min(spare, short)
    return spare-transfer, short-transfer, transfer, spare+4*short+(ell-5)*transfer

def midpoint_samples(q, ell, n=560):
    points=[2*(i+.5)/n for i in range(n)]
    acc=[0.0]*4
    for a,b in product(points, repeat=2):
        for i,x in enumerate(per_state(q,q,a,b,ell)):
            acc[i]+=x
    return [a/n/n for a in acc]

def solve(ell):
    lo,hi=.5,1.
    for _ in range(65):
        r=(lo+hi)/2
        mixture=ell/5*r+(1-ell/5)*(1-2*(1-r)**2)
        if mixture < .8: lo=r
        else: hi=r
    return lo+hi

expected=[(0,1.367544467966,1.156725957288),(2.5,1.475304923404,1.415116949290),(5,1.6,1.6)]
for ell, q_expected, cost_expected in expected:
    q=solve(ell)
    assert isclose(q,q_expected,abs_tol=1e-11)
    holding,short,transfer,cost=midpoint_samples(q,ell)
    assert isclose(cost,cost_expected,abs_tol=2e-5)
    assert isclose(cost,holding+4*short+ell*transfer,abs_tol=2e-10)
    print(f"shipping={ell:g}; q={q:.12f}; total_q={2*q:.12f}; E[hold]={holding:.9f}, E[short]={short:.9f}, E[ship]={transfer:.9f}; quadrature_cost={cost:.9f}")
    assert midpoint_samples(q-.05,ell,n=160)[-1] > cost
    assert midpoint_samples(q+.05,ell,n=160)[-1] > cost
costs=[(dest,sum(abs(a-b) for a,b in zip((0,3),dest))) for dest in permutations((2,5))]
assert costs==[((2,5),4),((5,2),6)]
print("two admissible assignments:",costs)
assert (1+3)/2==2 and (1*1+9*3)/(1+9)==2.8
print("scenario-weighted and transferred-unit-weighted means differ: 2 vs 2.8")
