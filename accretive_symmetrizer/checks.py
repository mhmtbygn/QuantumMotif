"""Checks of Theorem 5.5 (explicit common accretive symmetriser). Exact (category A) except the
reported threshold, which is an exact bisection and is reported for information only."""
import random
from fractions import Fraction as Fr
from exact_arithmetic.core import mm, tr, add, is_pos_def, zeros, eye, scal
from exact_arithmetic.harness import Recorder
from .construct import symmetriser, staircase_Us, verify, threshold, lyapunov


def run():
    R = Recorder("accretive symmetriser")
    # Jordan factor: ||U||_2 < 2 certified exactly via 4I - U U^T positive definite
    from exact_arithmetic.core import jordan_unipotent
    okn = True
    for m in range(1, 7):
        J = jordan_unipotent(m)
        okn &= is_pos_def(add(scal(Fr(4), eye(m)), mm(J, tr(J)), -1))
    R.check("||J_m||_2 < 2 for m = 1..6 (4I - J J^T positive definite)", "Thm 5.5", "A", okn,
            "gives delta > 1/4 for every staircase")
    summary = []
    for degs in ([2, 2], [1, 2, 1], [1, 1, 1, 1], [3, 1]):
        Us, Cs = staircase_Us(degs)
        S = symmetriser(Us, Cs=Cs)
        v = verify(S)
        ok = all(v.values())
        qstar = threshold(S, Us, steps=14)
        summary.append(f"degrees {degs}: D = {len(S['W'])}, delta >= {S['delta']}, B <= {S['B']}, q = {S['q']}, "
                       f"exact threshold about {float(qstar):.4f}")
        R.check(f"staircase {degs}: M_j W = s_j J_j (x) C_j symmetric PSD, C_j PD, W + W^T PD at explicit q",
                "Thm 5.5", "A", ok and S["q"] <= qstar, summary[-1])
    # general positive-stable factors
    rng = random.Random(55)
    okg = 0
    for t in range(6):
        m = rng.randint(2, 4)
        Us = []
        while len(Us) < 3:
            U = [[Fr(rng.randint(-3, 3)) for _ in range(m)] for _ in range(m)]
            for i in range(m):
                U[i][i] = Fr(abs(U[i][i]) + 1 + sum(abs(x) for k, x in enumerate(U[i]) if k != i))  # Gershgorin: positive stable
            Us.append(U)
        S = symmetriser(Us)
        okg += all(verify(S).values())
    R.check("Theorem 5.5 for 6 triples of random positive-stable factors (Gershgorin-dominant)", "Thm 5.5", "A",
            okg == 6, f"{okg}/6")
    return R.rows
