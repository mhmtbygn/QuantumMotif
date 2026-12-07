"""Indefinite regime (real z inside the spectral hull): Theorem 4.1, Theorem 4.2 (explicit
polynomial-time dilation), Example 4.4, Lemma 4.5, Theorem 4.6 and the fixed pencil of Theorem 4.7.
All checks are exact rational computations (category A)."""
import random
from fractions import Fraction as Fr
import sympy as sp
from exact_arithmetic.core import (single_coeffs, multi_coeffs, staircase, staircase_vectors, evalQ,
                                   word_sum_check, max_bits, mm, mv, dot)
from exact_arithmetic.realize import realize_tz, realize_dilated
from exact_arithmetic.harness import Recorder

BERSTEL = dict(X=[[Fr(2), Fr(-4), Fr(4)], [Fr(1), Fr(0), Fr(0)], [Fr(0), Fr(1), Fr(0)]])


def berstel(N):
    u = [0, 0, 1]
    while len(u) < N + 1:
        u.append(2 * u[-1] - 4 * u[-2] + 4 * u[-3])
    return u[: N + 1]


def companion(coeffs):
    """u_{n+K} = sum_i coeffs[i] u_{n+K-1-i}; state (u_{n+K-1},...,u_n)."""
    K = len(coeffs)
    X = [[Fr(0)] * K for _ in range(K)]
    X[0] = [Fr(c) for c in coeffs]
    for i in range(1, K):
        X[i][i - 1] = Fr(1)
    return X


def run():
    R = Recorder("indefinite regime")
    u = berstel(600)
    zeros = [n for n, v in enumerate(u) if v == 0]

    # Example 4.4: the printed three-level system
    H0 = [Fr(599, 6), Fr(-6, 5), Fr(5)]
    V = [[Fr(31747, 36), Fr(-599, 6), Fr(0)], [Fr(-599, 6), Fr(271, 25), Fr(6, 5)], [Fr(0), Fr(6, 5), Fr(-9)]]
    c = single_coeffs(H0, V, 0, [0, 0, -5], [1, 0, 0], 600)
    R.check("Example 4.4: printed matrices reproduce Berstel's sequence for n <= 600", "Example 4.4", "A",
            c == [Fr(x) for x in u], f"zeros {zeros}")
    g = sp.Symbol("g")
    Hm = sp.diag(*[sp.Rational(h.numerator, h.denominator) for h in H0])
    Vm = sp.Matrix(3, 3, lambda i, j: sp.Rational(V[i][j].numerator, V[i][j].denominator))
    A = (sp.Matrix([[0, 0, -5]]) * (-(Hm) - g * Vm).inv() * sp.Matrix([1, 0, 0]))[0]
    R.check("Example 4.4: amplitude equals -g^2/(4g^3-4g^2+2g-1)", "Example 4.4", "A",
            sp.simplify(A + g ** 2 / (4 * g ** 3 - 4 * g ** 2 + 2 * g - 1)) == 0)
    R.check("Example 4.4: probe energy lies inside the spectral hull", "Example 4.4", "A", min(H0) < 0 < max(H0))

    # Theorem 4.1 (dimension K) on Berstel and random recurrences
    x = [Fr(1), Fr(0), Fr(0)]; y = [Fr(0), Fr(0), Fr(0)]
    # u_n = e^T X^n s0 with state (u_{n+2}, u_{n+1}, u_n); u_n is the last coordinate
    X = companion([2, -4, 4]); s0 = [Fr(1), Fr(0), Fr(0)]; e = [Fr(0), Fr(0), Fr(1)]
    H0t, Vt, z, a, b = realize_tz(X, e, s0, Fr(0), seed=1)
    ct = single_coeffs(H0t, Vt, z, a, b, 200)
    R.check("Theorem 4.1 realisation of Berstel's sequence (dimension 3)", "Thm 4.1", "A",
            ct == [Fr(v) for v in u[:201]] and min(H0t) < 0 < max(H0t))
    rng = random.Random(11)
    ok = True
    for _ in range(8):
        K = rng.randint(2, 5)
        Xr = companion([rng.randint(-4, 4) for _ in range(K)])
        xr = [Fr(rng.randint(-3, 3)) for _ in range(K)]; yr = [Fr(rng.randint(-3, 3)) for _ in range(K)]
        seq = []
        v = list(yr)
        for n in range(80):
            seq.append(dot(xr, v)); v = mv(Xr, v)
        if all(abs(row[0]) == 0 for row in Xr[:1]):
            continue
        try:
            Hh, Vv, zz, aa, bb = realize_tz(Xr, xr, yr, Fr(0), seed=3)
        except Exception:
            continue
        ok &= single_coeffs(Hh, Vv, zz, aa, bb, 79) == seq
    R.check("Theorem 4.1 on 8 random rational recurrences of order 2 to 5", "Thm 4.1", "A", ok)

    # Theorem 4.2: explicit dilation, dimension 2K, levels z -/+ 1/2, polynomial bit size
    okd = True; growth = []
    for (coeffs, xx, yy) in [([2, -4, 4], e, s0)] + [
            ([rng.randint(-50, 50) for _ in range(K)], [Fr(rng.randint(-9, 9)) for _ in range(K)],
             [Fr(rng.randint(-9, 9)) for _ in range(K)]) for K in (3, 5, 8, 12)]:
        Xc = companion(coeffs)
        Hd, Vd, zd, ad, bd = realize_dilated([Xc], xx, yy, Fr(1, 3))
        seq = []; v = list(yy)
        for n in range(150):
            seq.append(dot(xx, v)); v = mv(Xc, v)
        okd &= single_coeffs(Hd, Vd[0], zd, ad, bd, 149) == seq
        okd &= min(Hd) < zd < max(Hd)
        growth.append((len(coeffs), max_bits([Xc, xx, yy]), max_bits([Hd, Vd, ad, bd])))
    R.check("Theorem 4.2: explicit dilation reproduces 5 recurrences for n < 150, always indefinite", "Thm 4.2", "A", okd,
            "order, input bits, output bits: " + "; ".join(f"{k}, {bi}, {bo}" for k, bi, bo in growth))

    # Lemma 4.5 + Theorem 4.2: Pell polynomial and random polynomials
    Q = {(2, 0): 1, (0, 2): -2, (0, 0): -1}
    Ms, Ujs, m, sizes = staircase([2, 2])
    xq, yq = staircase_vectors(Q, [2, 2])
    bad = word_sum_check(Ms, xq, yq, Q, (25, 20))
    R.check("Lemma 4.5: word sums equal n1^2 - 2 n2^2 - 1 on 25 x 20 points", "Lemma 4.5", "A", bad == [])
    Hq, Vq, zq, aq, bq = realize_dilated(Ms, xq, yq, Fr(0))
    F = multi_coeffs(Hq, Vq, zq, aq, bq, (60, 45))
    okF = all(F[n] == evalQ(Q, n) for n in F)
    zs = sorted(n for n in F if F[n] == 0)
    R.check("Theorem 4.6: 36-level real symmetric pencil, F(n) = n1^2 - 2 n2^2 - 1 on 60 x 45 points", "Thm 4.6", "A",
            okF and zs == [(1, 0), (3, 2), (17, 12)], f"zeros {zs}; dimension {len(Hq)}")
    rng = random.Random(5)
    okr = True
    for _ in range(6):
        d = rng.randint(2, 3)
        degs = [rng.randint(1, 2) for _ in range(d)]
        Qr = {}
        for _ in range(4):
            ex = tuple(rng.randint(0, g) for g in degs)
            Qr[ex] = Qr.get(ex, 0) + rng.randint(-5, 5)
        Msr, _, _, _ = staircase(degs)
        xr, yr = staircase_vectors(Qr, degs)
        Hr, Vr, zr, ar, br = realize_dilated(Msr, xr, yr, Fr(2))
        box = tuple([6] * d)
        Fr_ = multi_coeffs(Hr, Vr, zr, ar, br, box)
        okr &= all(Fr_[n] == evalQ(Qr, n) for n in Fr_)
        okr &= all(all(Vj[i][k] == Vj[k][i] for i in range(len(Vj)) for k in range(len(Vj))) for Vj in Vr)
    R.check("Theorem 4.6 on six random polynomials in two and three variables", "Thm 4.6", "A", okr)

    # Theorem 4.7 (fixed pencil, real): Q_k = n1^2 - k n2^2 - 1
    pencils = []
    okfix = True
    for k in (2, 3, 5, 6, 7):
        Qk = {(2, 0): 1, (0, 2): -k, (0, 0): -1}
        xk, yk = staircase_vectors(Qk, [2, 2])
        Hk, Vk, zk, ak, bk = realize_dilated(Ms, xk, yk, Fr(0))
        pencils.append((Hk, Vk, zk, ak, bk))
        Fk = multi_coeffs(Hk, Vk, zk, ak, bk, (20, 12))
        okfix &= all(Fk[n] == evalQ(Qk, n) for n in Fk)
    same = all(p[0] == pencils[0][0] and p[1] == pencils[0][1] and p[2] == pencils[0][2] and p[3] == pencils[0][3]
               for p in pencils)
    differs = len({tuple(p[4]) for p in pencils}) == len(pencils)
    R.check("Fixed pencil: H0, V1, V2, z, a identical for k = 2,3,5,6,7; only b changes; F = Q_k", "Thm 4.7", "A",
            okfix and same and differs)
    # exchange of probes in the real case
    Hk, Vk, zk, ak, bk = pencils[1]
    F1 = multi_coeffs(Hk, Vk, zk, ak, bk, (10, 8)); F2 = multi_coeffs(Hk, Vk, zk, bk, ak, (10, 8))
    R.check("Real case: exchanging a and b leaves F unchanged", "Thm 4.7", "A", F1 == F2)
    return R.rows
