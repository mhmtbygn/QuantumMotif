"""Definite regime (real z outside the spectral hull): Theorem 3.2, Proposition 3.2, Theorem 3.3,
Proposition 3.5 and Example 3.5. All checks are exact (category A) unless stated otherwise."""
import random
from fractions import Fraction as Fr
from itertools import product
from math import comb, factorial
import sympy as sp
from exact_arithmetic.core import single_coeffs, multi_coeffs, mv, dot, diag
from exact_arithmetic.harness import Recorder


def berlekamp_massey(seq):
    s = [Fr(x) for x in seq]
    C, B = [Fr(1)], [Fr(1)]
    L, m, b = 0, 1, Fr(1)
    for n in range(len(s)):
        d = s[n] + sum(C[i] * s[n - i] for i in range(1, L + 1))
        if d == 0:
            m += 1
            continue
        coef = d / b
        Tm = list(C)
        C = C + [Fr(0)] * max(0, len(B) + m - len(C))
        for i, bi in enumerate(B):
            C[i + m] -= coef * bi
        if 2 * L <= n:
            L, B, b, m = n + 1 - L, Tm, d, 1
        else:
            m += 1
    return C[:L + 1], L


def charpoly_from_bm(C, L):
    t = sp.Symbol("t")
    return sp.Poly(sum(sp.Rational(C[i].numerator, C[i].denominator) * t ** (L - i) for i in range(L + 1)), t)


def sign_changes(seq):
    s = [x for x in seq if x != 0]
    return sum(1 for u, v in zip(s, s[1:]) if (u > 0) != (v > 0))


def random_definite(rng, D, above):
    H0 = [Fr(rng.randint(-9, -1)) for _ in range(D)] if not above else [Fr(rng.randint(1, 9)) for _ in range(D)]
    V = [[Fr(0)] * D for _ in range(D)]
    for i in range(D):
        for j in range(i, D):
            V[i][j] = V[j][i] = Fr(rng.randint(-4, 4))
    a = [Fr(rng.randint(-3, 3)) for _ in range(D)]
    b = [Fr(rng.randint(-3, 3)) for _ in range(D)]
    return H0, V, Fr(0), a, b


def run():
    R = Recorder("definite regime")
    I2 = [[Fr(0), Fr(0)], [Fr(0), Fr(0)]]

    # Zero coupling: counterexample to the former Theorem 3.2(d)
    c = single_coeffs([-1, -1], I2, 0, [1, 2], [1, 2], 30)
    R.check("zero coupling, H0=-I, z=0, V=0, a=b", "Thm 3.1(d)", "A",
            c[0] == 5 and all(x == 0 for x in c[1:]), f"c0={c[0]}, c1..c30 all zero")

    # Eventually zero with nonzero coupling, c0 != 0
    V = diag([0, 1])
    c = single_coeffs([-1, -1], V, 0, [1, 0], [1, 1], 30)
    R.check("eventually zero with V != 0 (a in kernel direction)", "Thm 3.1(d)", "A",
            c[0] == 1 and all(x == 0 for x in c[1:]), "c0=1, c_n=0 for 1<=n<=30")

    # Zero eigenvalue contributes only to c0: M = diag(0, 1, -2) with nonzero weights
    V = diag([0, 1, -2]); a = [2, 1, 1]; b = [3, 1, 1]
    c = single_coeffs([-1, -1, -1], V, 0, a, b, 20)
    w = {0: 6, 1: 1, -2: 1}
    ok = c[0] == sum(w.values()) and all(c[n] == sum(wl * Fr(l) ** n for l, wl in w.items() if l != 0) for n in range(1, 21))
    R.check("zero eigenvalue weight enters c0 only (convention 0^0 = 1)", "Thm 3.1(a)", "A", ok,
            "c0 = sum of all weights; c_n for n>=1 = sum over nonzero eigenvalues")

    # Single active root in a class and a whole vanishing parity class: c_n = 2^n + (-2)^n
    c = single_coeffs([-1, -1], diag([2, -2]), 0, [1, 1], [1, 1], 40)
    ok = all(c[n] == 0 for n in range(1, 41, 2)) and all(c[n] != 0 for n in range(0, 41, 2))
    R.check("whole odd class vanishes, even class has one active root and no zero", "Thm 3.1(b),(d)", "A", ok,
            "beta(1)=0, K0=1")

    # Bound (b) attained: c_{2m} = 9^m - 6*4^m + 15, zeros at m=1,2 (n=2,4)
    V = diag([3, 2, 1]); a = [1, 1, 1]; b = [1, -6, 15]
    c = single_coeffs([-1, -1, -1], V, 0, a, b, 80)
    zeros_even = [n for n in range(2, 81, 2) if c[n] == 0]
    zeros_odd = [n for n in range(1, 81, 2) if c[n] == 0]
    R.check("sign-change bound attained (beta = 1, -6, 15)", "Thm 3.1(b)", "A",
            zeros_even == [2, 4] and sign_changes([1, -6, 15]) == 2 and zeros_odd == [],
            f"even zeros {zeros_even}, odd zeros {zeros_odd}")
    # location bound (c), exact: a zero at n = 2m forces (9/4)^m <= (6 + 15)/1
    mstar = -1
    while Fr(9, 4) ** (mstar + 1) <= 21:
        mstar += 1
    R.check("location bound (c) for the same instance, evaluated exactly", "Thm 3.1(c)", "A",
            all(n // 2 <= mstar for n in zeros_even), f"(9/4)^m <= 21 forces m <= {mstar}; zeros at m = 1, 2")

    # Complex weights: Re sequence (1,-6,15) two changes, Im sequence (1,1,1) none -> no zero
    # a complex: w = conj(a) b; take b = (1+i, -6+i, 15+i), a = (1,1,1)
    re = [1, -6, 15]; im = [1, 1, 1]
    vals = [(sum(r * Fr(rho) ** (2 * m) for r, rho in zip(re, [3, 2, 1])),
             sum(s * Fr(rho) ** (2 * m) for s, rho in zip(im, [3, 2, 1]))) for m in range(1, 41)]
    zc = sum(1 for x, y in vals if x == 0 and y == 0)
    R.check("complex weights: bound uses the smaller sign-change count", "Thm 3.1(b)", "A",
            zc == 0 and zc <= min(sign_changes(re), sign_changes(im)), "Re has 2 changes, Im has 0; no zero")

    # a = b: even coefficients nonzero unless V R0 a = 0
    rng = random.Random(7)
    okall = True
    for _ in range(15):
        H0, V, z, a, _ = random_definite(rng, rng.randint(2, 5), rng.random() < 0.5)
        c = single_coeffs(H0, V, z, a, a, 40)
        R0a = [x / (z - e) for x, e in zip(a, H0)]
        kill = all(v == 0 for v in mv(V, R0a))
        if kill:
            okall &= all(c[n] == 0 for n in range(1, 41))
        else:
            okall &= all(c[n] != 0 for n in range(2, 41, 2))
    R.check("a = b: c_2m != 0 for all m >= 1 unless V R0 a = 0 (15 pencils)", "Thm 3.1(e)", "A", okall)

    # Random definite pencils: parity structure, zero counts, eventual vanishing criterion
    rng = random.Random(2026)
    n_ok = 0; n_tot = 0; maxz = 0
    for it in range(20):
        D = rng.randint(2, 5)
        H0, V, z, a, b = random_definite(rng, D, it % 2 == 1)
        if it % 5 == 0:                       # force a vanishing class: make b orthogonal to odd part
            b = list(a)
        N = 120
        c = single_coeffs(H0, V, z, a, b, N)
        good = True
        for r in (0, 1):
            sub = [c[n] for n in range(2 - r if r == 0 else 1, N + 1, 2)]
            C, L = berlekamp_massey(sub[: 4 * D + 4])
            if L == 0:
                good &= all(x == 0 for x in sub)
                continue
            p = charpoly_from_bm(C, L)
            t = p.gens[0]
            sqfree = sp.degree(sp.gcd(p.as_expr(), sp.diff(p.as_expr(), t)), t) == 0
            nreal = sp.Poly(p.as_expr(), t).count_roots(0, None) if L else 0
            npos = sp.Poly(p.as_expr(), t).count_roots(sp.Rational(1, 10 ** 30), None)
            zc = sum(1 for x in sub if x == 0)
            maxz = max(maxz, zc)
            good &= sqfree and npos == L and zc <= L - 1
        # eventual vanishing criterion: c_1..c_D all zero  <=>  c_n = 0 for all n >= 1 (checked to N)
        head = all(x == 0 for x in c[1:D + 1])
        tail = all(x == 0 for x in c[1:])
        windows = all(any(c[k + i] != 0 for i in range(D)) for k in range(1, N - D + 2))
        good &= (head == tail) and (tail or windows)
        n_tot += 1; n_ok += good
    R.check("20 random definite pencils: classes have squarefree positive real minimal polynomials, "
            "zeros <= K_r - 1, eventual vanishing <=> c_1..c_D = 0", "Thm 3.1", "A", n_ok == n_tot,
            f"{n_ok}/{n_tot} pencils, N = 120, largest zero count in a class = {maxz}")

    # Proposition 3.2: random rays of two-coupling definite pencils
    rng = random.Random(33)
    good = 0; tot = 0
    for it in range(10):
        D = rng.randint(2, 4)
        H0, V1, z, a, b = random_definite(rng, D, False)
        _, V2, _, _, _ = random_definite(rng, D, False)
        th = (Fr(rng.randint(-5, 5), rng.randint(1, 4)), Fr(rng.randint(-5, 5), rng.randint(1, 4)))
        Vt = [[th[0] * x + th[1] * y for x, y in zip(r1, r2)] for r1, r2 in zip(V1, V2)]
        r = single_coeffs(H0, Vt, z, a, b, 4 * D + 6)
        # ray sum equals sum_{|n|=k} F(n) theta^n
        F = multi_coeffs(H0, [V1, V2], z, a, b, (6, 6))
        same = all(r[k] == sum(F[(i, k - i)] * th[0] ** i * th[1] ** (k - i) for i in range(k + 1)) for k in range(6))
        C, L = berlekamp_massey(r)
        p = charpoly_from_bm(C, L); t = p.gens[0]
        ok = same and (L == 0 or (sp.degree(sp.gcd(p.as_expr(), sp.diff(p.as_expr(), t)), t) == 0
                                  and p.count_roots() == L))
        good += ok; tot += 1
    R.check("10 rays of two-coupling definite pencils: ray recurrence squarefree with real roots", "Prop 3.2", "A",
            good == tot, f"{good}/{tot}")

    # Theorem 3.3 boundary cases
    c = single_coeffs([-1], [[Fr(1)]], 0, [3], [1], 20)
    R.check("d = 1: constant array realised (H0=-1, z=0, V=1)", "Thm 3.3(a)", "A", all(x == 3 for x in c))
    c = single_coeffs([-1], [[Fr(-2)]], 0, [1], [1], 20)
    R.check("d = 1: constant times real exponential realised", "Thm 3.3(b)", "A", all(x == (-2) ** n for n, x in enumerate(c)))
    F = multi_coeffs([-1], [[[Fr(2)]], [[Fr(-3)]]], 0, [1], [5], (8, 8))
    ok = all(F[(i, j)] == comb(i + j, i) * 5 * 2 ** i * (-3) ** j for i in range(8) for j in range(8))
    R.check("multinomial x constant x exponential realised for d = 2 (no contradiction with Prop 3.4)", "Thm 3.3(c)", "A", ok)
    x1, x2, k = sp.symbols("x1 x2 k")
    okid = True
    for kk in range(1, 9):
        lhs = sum(comb(kk, i) * i * x1 ** i * x2 ** (kk - i) for i in range(kk + 1))
        okid &= sp.expand(lhs - kk * x1 * (x1 + x2) ** (kk - 1)) == 0
    R.check("falling-factorial identity: sum multinom * n1 * x^n = k x1 (x1+x2)^(k-1)", "Thm 3.3(c) proof", "A", okid)
    t = sp.Symbol("t")
    # pole order of the generating function of Q(n)=n1 on a generic ray is two (excluded by Prop 3.2)
    th1, th2 = sp.Rational(1), sp.Rational(1, 3)
    gen = th1 * t / (1 - th1 * t) ** 2 * 1 / (1 - th2 * t)
    order = sp.degree(sp.denom(sp.together(gen)).as_poly(t)) and sp.roots(sp.denom(sp.together(gen)).as_poly(t))[1]
    R.check("Q(n) = n1, d = 2: generic ray generating function has a double pole", "Thm 3.3(a) proof", "A", order == 2)

    # Proposition 3.5: 2^a + 3^b - 5^c
    lam = [[2, 1, 1], [1, 3, 1], [1, 1, 5]]
    Vs = [diag([lam[i][j] for i in range(3)]) for j in range(3)]
    F = multi_coeffs([-1, -1, -1], Vs, 0, [1, 1, 1], [1, 1, -1], (13, 13, 13))
    zs = sorted(n for n, v in F.items() if v == 0)
    R.check("2^a + 3^b = 5^c on 13^3 points", "Prop 3.4", "A", zs == [(1, 1, 1), (2, 0, 1), (4, 2, 2)], f"zeros {zs}")

    # Example 3.5: Pell-Lucas
    V = [[Fr(2), Fr(1), Fr(0)], [Fr(1), Fr(0), Fr(0)], [Fr(0), Fr(0), Fr(1)]]
    c = single_coeffs([-1, -1, -1], V, 0, [14, 6, -6], [1, 0, 1], 400)
    L = [2, 2]
    while len(L) < 410:
        L.append(2 * L[-1] + L[-2])
    ok = all(c[n] == L[n + 3] - 6 for n in range(401)) and all(x != 0 for x in c)
    R.check("c_n = L_(n+3) - 6, no zero for n <= 400", "Example 3.5", "A", ok)
    okmod = True
    for M in range(2, 501):
        a0, a1, k, hit = 2 % M, 2 % M, 1, False
        seen = 0
        while seen < 6 * M + 10:
            a0, a1 = a1, (2 * a1 + a0) % M; k += 1
            if k >= 3 and a1 == 6 % M:
                hit = True; break
            seen += 1
        okmod &= hit
    R.check("c_n = 0 mod M solvable for every 2 <= M <= 500", "Example 3.5", "A", okmod)
    return R.rows
