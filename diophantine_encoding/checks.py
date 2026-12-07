"""Diophantine reductions of Theorem 4.6(c): the transformation Q~(n,t) = Q(n)^2 + (t-1)^2 and the
case distinction on Q(0). Exact checks on finite boxes (category A); the logical equivalences
themselves are proved in the manuscript, the boxes only exercise them."""
import random
from fractions import Fraction as Fr
from itertools import product
from exact_arithmetic.core import staircase, staircase_vectors, evalQ, multi_coeffs
from exact_arithmetic.realize import realize_dilated
from exact_arithmetic.harness import Recorder


def poly_mul(A, B):
    C = {}
    for ea, ca in A.items():
        for eb, cb in B.items():
            e = tuple(x + y for x, y in zip(ea, eb))
            C[e] = C.get(e, 0) + ca * cb
    return {e: c for e, c in C.items() if c}


def tilde(Q, d):
    """Q~(n, t) = Q(n)^2 + (t - 1)^2 in d + 1 variables."""
    Qe = {e + (0,): c for e, c in Q.items()}
    T = poly_mul(Qe, Qe)
    for e, c in {(0,) * d + (2,): 1, (0,) * d + (1,): -2, (0,) * (d + 1): 1}.items():
        T[e] = T.get(e, 0) + c
    return {e: c for e, c in T.items() if c}


def upward_closed_in_box(support, box):
    for n in support:
        for m in product(*[range(x, s) for x, s in zip(n, box)]):
            if m not in support:
                return False
    return True


def run():
    R = Recorder("Diophantine encoding")
    rng = random.Random(41)
    ok = True
    for _ in range(25):
        d = rng.randint(1, 2)
        Q = {}
        for _ in range(3):
            e = tuple(rng.randint(0, 2) for _ in range(d))
            Q[e] = Q.get(e, 0) + rng.randint(-4, 4)
        Qt = tilde(Q, d)
        for n in product(*[range(7)] * d):
            for t in range(4):
                lhs = evalQ(Qt, n + (t,)) == 0
                rhs = evalQ(Q, n) == 0 and t == 1
                ok &= lhs == rhs
        ok &= evalQ(Qt, (0,) * (d + 1)) == evalQ(Q, (0,) * d) ** 2 + 1
    R.check("Q~ = 0 iff (Q = 0 and t = 1); Q~(0,0) = Q(0)^2 + 1 (25 random Q, boxes 7^d x 4)", "Thm 4.6(c)", "A", ok)

    # Realised pencils for Q~ with Q = n1 - 2 (has a zero) and Q = 2 n1 + 1 (no zero)
    res = {}
    for name, Q in (("Q = n1 - 2", {(1,): 1, (0,): -2}), ("Q = 2 n1 + 1", {(1,): 2, (0,): 1})):
        Qt = tilde(Q, 1)
        degs = [2, 2]
        Ms, _, _, _ = staircase(degs)
        x, y = staircase_vectors(Qt, degs)
        H0, Vs, z, a, b = realize_dilated(Ms, x, y, Fr(0))
        F = multi_coeffs(H0, Vs, z, a, b, (7, 5))
        exact = all(F[n] == evalQ(Qt, n) for n in F)
        supp = {n for n in F if F[n] != 0}
        res[name] = (exact, upward_closed_in_box(supp, (7, 5)), (0, 0) in supp)
    ok = (res["Q = n1 - 2"] == (True, False, True)) and (res["Q = 2 n1 + 1"] == (True, True, True))
    R.check("Realised arrays of Q~: support not upward closed when Q has a zero, full support otherwise", "Thm 4.6(c)",
            "A", ok, str(res))

    # Case distinction without an extra coupling: Q(0) != 0
    Q = {(2, 0): 1, (0, 2): -2, (0, 0): -1}          # Q(0) = -1, zeros (1,0),(3,2),...
    Ms, _, _, _ = staircase([2, 2])
    x, y = staircase_vectors(Q, [2, 2])
    H0, Vs, z, a, b = realize_dilated(Ms, x, y, Fr(0))
    F = multi_coeffs(H0, Vs, z, a, b, (8, 6))
    supp = {n for n in F if F[n] != 0}
    R.check("Q(0) != 0 and Q has a zero: (0,0) in the support, support not upward closed", "Thm 4.6(c)", "A",
            (0, 0) in supp and not upward_closed_in_box(supp, (8, 6)))
    return R.rows
