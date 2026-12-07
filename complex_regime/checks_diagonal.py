"""Proposition 5.15 and Example 5.16: rational diagonal H0. Exact (A)."""
from fractions import Fraction as Fr
from exact_arithmetic.core import jordan_unipotent, staircase_vectors, inv, mm, rank, eye, add, scal
from exact_arithmetic.harness import Recorder
from exact_arithmetic.gauss import G
from accretive_symmetrizer.construct import staircase_Us, symmetriser
from accretive_symmetrizer.theory import is_cas
from .diagonal import realise_diagonal, verify_diag, eigen_criterion
from .rational import coeffs

MI = [G(1), G(0, -1), G(-1), G(0, 1)]
EXAMPLES = {2: [[1, 0], [0, 2]], 3: [[3, -1, -1], [-1, 1, 0], [-1, 0, 3]], 4: [[2, -1, -1, 1], [-1, 2, 1, 0], [-1, 1, 2, 0], [1, 0, 0, 2]]}


def run():
    R = Recorder("rational diagonal H0")
    for m, Y in EXAMPLES.items():
        Y = [[Fr(v) for v in r] for r in Y]
        J = jordan_unipotent(m)
        W = mm(inv(J), Y)
        ok = is_cas([J], W)
        Q = {(m - 1,): 1, (0,): -3}
        x, y = staircase_vectors(Q, [m - 1])
        for eta, xi in ((Fr(1), Fr(1, 3)), (Fr(1, 2), Fr(0)), (Fr(2), Fr(-1)), (Fr(2, 3), Fr(5)), (Fr(3, 7), Fr(-2, 9))):
            # the symmetriser 2 eta W makes Pi = W + W^T independent of eta (Example 5.16)
            out = realise_diagonal([J], [[2 * eta * v for v in r] for r in W], x, y, eta=eta, xi=xi)
            if out is None:
                ok = False
                continue
            F = coeffs(out["H0"], out["Vs"], out["z"], out["a"], out["b"], (30,))
            ok &= verify_diag(out) and all(F[(n,)] == MI[n % 4] * G(n ** (m - 1) - 3) for n in range(30))
        R.check(f"one coupling, Jordan block of size {m}: rational diagonal H0 and Gaussian-rational V >= 0 without doubling",
                "Ex 5.16", "A", ok,
                f"dimension {m} = deg Q + 1 (minimal); W = J^-1 Y; levels {[str(v) for v in out['levels']]} at z = -2/9 + 3i/7; "
                f"c_n = (-i)^n (n^{m - 1} - 3) exactly for n < 30 and five energies, symmetriser 2 eta W")
    # the criterion fails for the symmetriser of Theorem 5.5 on the (1,1) staircase: irrational eigenvalues
    Us, Cs = staircase_Us([1, 1])
    S = symmetriser(Us, Cs=Cs)
    R.check("criterion of Proposition 5.15(a) detects irrational levels for the (1,1) staircase symmetriser of Theorem 5.5",
            "Prop 5.15(a)", "A", eigen_criterion(S["W"], Fr(1)) is None, "eigenvalues of i eta (W+W^T)^-1 (W-W^T) not all rational")
    # scalar H0 impossible: V_j R0 similar to -i M_j would force M_j diagonalisable; staircase factors are not
    ok = True
    for degs in ([1, 1], [2, 1, 1]):
        Us, Cs = staircase_Us(degs)
        S = symmetriser(Us, Cs=Cs)
        for M in S["Ms"]:
            # M has eigenvalues 0 and 1 only; diagonalisable iff (M)(M - I) = 0
            ok &= mm(M, add(M, eye(len(M)), -1)) != [[Fr(0)] * len(M) for _ in M]
    R.check("scalar H0 excluded: every staircase matrix M_j is non-diagonalisable", "Prop 5.15(b)", "A", ok,
            "M_j (M_j - I) is nonzero, so M_j is not similar to a Hermitian matrix")
    return R.rows
