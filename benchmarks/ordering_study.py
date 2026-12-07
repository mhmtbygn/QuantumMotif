"""Variable-ordering study for the phase-chain realisations of Theorem 7.2 (release 1.3.3).

For every test polynomial and every ordering of its variables, the exact tensor-train factorisation of the
binomial-basis coefficient tensor (ranks = ranks of the sequential unfoldings) is realised as a phase chain,
the dimension D of the matrix realisation is recorded, and the realised array is compared exactly with the
permuted polynomial on a box. The search over orderings is exhaustive (d <= 5), but it is restricted to
phase chains built from sequential unfoldings: the minimum over orderings is an upper bound for the minimal
realisation dimension, not a global optimum. The lower bound is that of Proposition 7.1.
Writes results/ordering_study.csv. Run:  python benchmarks/ordering_study.py
"""
import csv, os, random, sys, time
from itertools import permutations, product
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from exact_arithmetic.core import evalQ
from realisation.chain import realise, array, tt_factorisation


def degs_of(Q, d):
    return [max(e[j] for e in Q) for j in range(d)]


def families():
    F = []
    F.append(("Pell n1^2 - 2 n2^2 - 1", {(2, 0): 1, (0, 2): -2, (0, 0): -1}, "separable"))
    F.append(("Markov n1^2 + n2^2 + n3^2 - 3 n1 n2 n3", {(2, 0, 0): 1, (0, 2, 0): 1, (0, 0, 2): 1, (1, 1, 1): -3}, "symmetric"))
    F.append(("product (n1 + 2)(n2 - 3)(n3^2 + 1)", {(1, 1, 2): 1, (1, 1, 0): 1, (0, 1, 2): 2, (0, 1, 0): 2,
                                                     (1, 0, 2): -3, (1, 0, 0): -3, (0, 0, 2): -6, (0, 0, 0): -6}, "product"))
    F.append(("separable n1^2 + 2 n2^2 - n3^2 + n4 - 5", {(2, 0, 0, 0): 1, (0, 2, 0, 0): 2, (0, 0, 2, 0): -1,
                                                           (0, 0, 0, 1): 1, (0, 0, 0, 0): -5}, "separable"))
    F.append(("sparse n1^2 n2 + n2 n3^2 - 3 n1 n3 + 5", {(2, 1, 0): 1, (0, 1, 2): 1, (1, 0, 1): -3, (0, 0, 0): 5}, "sparse"))
    F.append(("elementary symmetric e2(n1, ..., n4)", {e: 1 for e in product((0, 1), repeat=4) if sum(e) == 2}, "symmetric"))
    F.append(("high degree n1^5 - 2 n2^5 + n1 n2 - 7", {(5, 0): 1, (0, 5): -2, (1, 1): 1, (0, 0): -7}, "high degree"))
    F.append(("mixed n1 n2^2 + n2 n3^2 n4 - n4^3 + 1", {(1, 2, 0, 0): 1, (0, 1, 2, 1): 1, (0, 0, 0, 3): -1, (0, 0, 0, 0): 1}, "sparse"))
    rnd = random.Random(7)
    for k in range(6):
        d = rnd.choice([3, 4])
        degs = [rnd.randint(1, 2) for _ in range(d)]
        Q = {}
        for e in product(*[range(g + 1) for g in degs]):
            if rnd.random() < 0.6:
                Q[e] = rnd.choice([-3, -2, -1, 1, 2, 3])
        for j, g in enumerate(degs):
            e = [0] * d; e[j] = g
            Q[tuple(e)] = Q.get(tuple(e), 0) or rnd.choice([-2, -1, 1, 2])
        F.append((f"dense random {k + 1} (seed 7), degrees {tuple(degs)}", {e: c for e, c in Q.items() if c}, "dense random"))
    for k in range(6):
        d = rnd.choice([3, 4])
        degs = [rnd.randint(1, 3) for _ in range(d)]
        Q = {(0,) * d: rnd.choice([-5, -1, 1, 5])}
        for _ in range(3):
            Q[tuple(rnd.randint(0, g) for g in degs)] = rnd.choice([-2, -1, 1, 2])
        for j, g in enumerate(degs):
            e = [0] * d; e[j] = g
            Q[tuple(e)] = rnd.choice([-2, -1, 1, 2])
        F.append((f"sparse random Diophantine {k + 1} (seed 7), degrees {tuple(degs)}", {e: c for e, c in Q.items() if c}, "sparse random"))
    return F


def study(name, Q, kind):
    d = len(next(iter(Q)))
    degs0 = degs_of(Q, d)
    lower = sum(g + 1 for g in degs0)
    stair = d
    for g in degs0:
        stair *= g + 1
    rows = []
    for perm in permutations(range(d)):
        Qp = {tuple(e[p] for p in perm): c for e, c in Q.items()}
        degs = degs_of(Qp, d)
        Hs, ranks = tt_factorisation(Qp, degs)
        R = realise(Hs)
        box = tuple(g + 2 for g in degs)
        Fv = array(R["Xs"], R["x"], R["y"], box)
        exact = all(Fv[n] == evalQ(Qp, n) for n in Fv)
        rows.append((perm, R["D"], tuple(ranks), exact))
    Ds = [r[1] for r in rows]
    best = min(Ds)
    return dict(family=name, kind=kind, variables=d, degrees=str(tuple(degs0)), lower_bound=lower,
                staircase_dimension=stair, orderings=len(rows), D_min=best, D_max=max(Ds),
                orderings_at_min=sum(x == best for x in Ds), best_ordering=str(tuple(p + 1 for p in rows[Ds.index(best)][0])),
                ranks_at_best=str(rows[Ds.index(best)][2]), gap_to_lower_bound=best - lower,
                all_orderings_exact=all(r[3] for r in rows))


def run():
    t0 = time.time()
    out = [study(*f) for f in families()]
    path = os.path.join(ROOT, "results", "ordering_study.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader(); w.writerows(out)
    return out, round(time.time() - t0, 1)


if __name__ == "__main__":
    out, sec = run()
    for r in out:
        print(f"{r['family'][:58]:58s} d={r['variables']} LB={r['lower_bound']:3d} Dmin={r['D_min']:3d} Dmax={r['D_max']:3d} "
              f"stair={r['staircase_dimension']:4d} exact={r['all_orderings_exact']}")
    print("seconds", sec)
