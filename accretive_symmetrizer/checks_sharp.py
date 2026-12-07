"""Theorem 5.8 (sharper scaling) and conditioning of the symmetriser. Exact unless stated."""
from fractions import Fraction as Fr
import mpmath as mp
from exact_arithmetic.core import mm, add, tr, is_pos_def
from exact_arithmetic.harness import Recorder
from .construct import (staircase_Us, symmetriser, build_W, q_improved, q_two_block, finite_sum_q, threshold)

mp.mp.dps = 40


def M2(A):
    return mp.matrix([[mp.mpf(x.numerator) / x.denominator for x in r] for r in A])


def pd_at(Gs, q):
    W = build_W(Gs, q)
    return is_pos_def(add(W, tr(W)))


def run():
    R = Recorder("accretive symmetriser, sharper bounds")
    rows = []
    for degs in ([1, 1], [2, 2], [3, 3], [1, 2, 1], [2, 2, 2], [1, 1, 1, 1]):
        Us, Cs = staircase_Us(degs)
        S = symmetriser(Us, Cs=Cs)
        q0 = S["q"]
        qi, beta = q_improved(Us, Cs)
        qf = finite_sum_q(beta, len(degs))
        lo = threshold(S, Us, steps=20)
        hi = lo + Fr(1, 2 ** 20)
        ok = pd_at(S["Gs"], q0) and pd_at(S["Gs"], qi) and pd_at(S["Gs"], qf) and qi >= q0 and qf >= qi
        ok &= pd_at(S["Gs"], lo) and not pd_at(S["Gs"], hi)
        txt = (f"degrees {degs}: Theorem 5.5 q = {q0} ({float(q0):.5f}); Theorem 5.8(ii) q = {qi} ({float(qi):.5f}); "
               f"finite sum {float(qf):.5f}; threshold enclosed in [{float(lo):.6f}, {float(hi):.6f}] by exact LDL")
        if len(degs) == 2:
            q2, b2 = q_two_block(Us, Cs)
            ok &= pd_at(S["Gs"], q2)
            txt += f"; two-block rational q = {float(q2):.5f} admissible (the exact threshold is certified in Theorem 5.11(e))"
        R.check(f"staircase {degs}: improved bounds valid and ordered; exact threshold enclosure", "Thm 5.8", "A", ok, txt)
        rows.append((degs, q0, qi))
    # conditioning: certified enclosures of the condition numbers (exact LDL^T and rational Rayleigh quotients)
    from .theory import kappa_enclosure
    for degs in ([2, 2], [1, 2, 1]):
        Us, Cs = staircase_Us(degs)
        S = symmetriser(Us, Cs=Cs)
        enc = []
        for q in (S["q"], q_improved(Us, Cs)[0]):
            W = build_W(S["Gs"], q)
            enc.append(kappa_enclosure(add(W, tr(W))))
        ok = all(e is not None for e in enc) and enc[1][1] < enc[0][0]
        R.check(f"staircase {degs}: condition number of W + W^T at the two admissible q", "Thm 5.8", "B", ok,
                f"kappa in [{float(enc[0][0]):.6g}, {float(enc[0][1]):.6g}] (Theorem 5.5) and "
                f"[{float(enc[1][0]):.6g}, {float(enc[1][1]):.6g}] (Theorem 5.8), certified by exact LDL^T bounds")
    return R.rows
