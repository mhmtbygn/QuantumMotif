"""Theorem 4.8 (one semidefinite coupling at real energy, any regime), Proposition 7.1 (dimension lower
bound), nontrivial Jordan structures and d = 9 couplings. Exact arithmetic (category A)."""
import random
from fractions import Fraction as Fr
from itertools import product
import sympy as sp
from exact_arithmetic.core import (single_coeffs, staircase, staircase_vectors, evalQ, mv, dot, kron)
from exact_arithmetic.realize import realize_dilated, realize_tz
from exact_arithmetic.gauss import G, gm, gH, gmm, gmv, gdot_h, hermitian_psd
from exact_arithmetic.harness import Recorder
from definite_regime.checks import berlekamp_massey, charpoly_from_bm


def gcoeffs(H0, V, z, a, b, N):
    R = [Fr(1) / (Fr(z) - Fr(e)) for e in H0]
    v = [G.of(x) * r for x, r in zip(b, R)]
    out = []
    for _ in range(N + 1):
        out.append(gdot_h([G.of(x) for x in a], v))
        v = [x * r for x, r in zip(gmv(V, v), R)]
    return out


def mpow_vec(M, v, k):
    for _ in range(k):
        v = gmv(M, v)
    return v


def random_psd_instance(rng, D, r):
    k = rng.randint(1, D - 1)
    H0 = [Fr(rng.randint(-6, -1)) for _ in range(k)] + [Fr(rng.randint(1, 6)) for _ in range(D - k)]
    B = [[G(rng.randint(-3, 3), rng.randint(-2, 2)) for _ in range(r)] for _ in range(D)]
    V = gmm(B, gH(B))
    a = [G(rng.randint(-3, 3), rng.randint(-2, 2)) for _ in range(D)]
    b = [G(rng.randint(-3, 3), rng.randint(-2, 2)) for _ in range(D)]
    return H0, B, V, a, b


def inertia_bound_ok(M, H0, z):
    """n_+(M) <= #{E_i < z} and n_-(M) <= #{E_i > z}, with the inertia of the Hermitian M computed
    exactly as the signs of the real roots of its characteristic polynomial (Sturm counts)."""
    n = len(M)
    Ms = sp.Matrix(n, n, lambda i, j: sp.Rational(M[i][j].re.numerator, M[i][j].re.denominator)
                   + sp.I * sp.Rational(M[i][j].im.numerator, M[i][j].im.denominator))
    t = sp.Symbol("t")
    p = sp.Poly(sp.expand((Ms - t * sp.eye(n)).det()), t)
    p = sp.Poly(sp.nsimplify(p.as_expr()), t)
    npos = p.count_roots(sp.Rational(1, 10 ** 60), None) if p.degree() > 0 else 0
    nneg = p.count_roots(None, -sp.Rational(1, 10 ** 60)) if p.degree() > 0 else 0
    # exclude a root exactly zero from both counts (Sturm counts are exact on these intervals)
    return npos <= sum(1 for e in H0 if e < z) and nneg <= sum(1 for e in H0 if e > z), (npos, nneg)


def run():
    R = Recorder("semidefinite coupling and dimension")
    rng = random.Random(48)
    ok_id = ok_in = ok_ev = ok_cls = True
    nz_max = 0
    for t in range(16):
        D = rng.randint(3, 5)
        r = rng.randint(1, D)
        H0, B, V, a, b = random_psd_instance(rng, D, r)
        z = Fr(0)
        if t % 4 == 3:                                   # force an eventually vanishing example
            b = [G(0)] * D
            b[0] = G(1)
            H0[0] = Fr(-1)
        N = 40
        c = gcoeffs(H0, V, z, a, b, N)
        R0 = [Fr(1) / (z - e) for e in H0]
        Bh = gH(B)
        M = gmm(gmm(Bh, gm([[R0[i] if i == j else 0 for j in range(D)] for i in range(D)])), B)
        u = gmv(Bh, [G.of(x) * rr for x, rr in zip(a, R0)])
        v = gmv(Bh, [G.of(x) * rr for x, rr in zip(b, R0)])
        ok_id &= all(c[n] == gdot_h(u, mpow_vec(M, v, n - 1)) for n in range(1, N + 1))
        ok_id &= c[0] == gdot_h([G.of(x) for x in a], [G.of(x) * rr for x, rr in zip(b, R0)])
        okb, _ = inertia_bound_ok(M, H0, z)
        ok_in &= okb
        head = all(not c[n] for n in range(2, r + 2))
        tail = all(not c[n] for n in range(2, N + 1))
        ok_ev &= head == tail
        for par in (0, 1):
            for comp in ("re", "im"):
                sub = [getattr(c[n], comp) for n in range(2 + par, N + 1, 2)]
                C, L = berlekamp_massey(sub[: 4 * D])
                zc = sum(1 for x in sub if x == 0)
                if L:
                    p = charpoly_from_bm(C, L); tt = p.gens[0]
                    ok_cls &= sp.degree(sp.gcd(p.as_expr(), sp.diff(p.as_expr(), tt)), tt) == 0
                    ok_cls &= p.count_roots(sp.Rational(1, 10 ** 60), None) == L and L <= r
                    ok_cls &= zc <= L - 1
                    nz_max = max(nz_max, zc)
    R.check("16 random Gaussian-rational PSD couplings of rank 1 to 5, indefinite resolvent: c_n = u^H M^(n-1) v for 1 <= n <= 40",
            "Thm 4.8(a)", "A", ok_id)
    R.check("inertia of M = B^H R0 B bounded by the numbers of levels below and above z (exact Sturm counts)", "Thm 4.8(b)", "A", ok_in)
    R.check("eventual vanishing: c_n = 0 for 2 <= n <= r + 1 iff c_n = 0 for all 2 <= n <= 40", "Thm 4.8(c)", "A", ok_ev)
    R.check("parity classes (n >= 2): squarefree minimal polynomials with positive real roots, order <= rank, zeros <= order - 1",
            "Thm 4.8(c)", "A", ok_cls, f"largest zero count in a class = {nz_max}")
    # positive definite coupling: M congruent to R0, eigenvalue zero absent
    H0 = [Fr(-1), Fr(1), Fr(2)]
    B = gm([[1, 0, 0], [1, 1, 0], [0, 1, 1]])
    R0 = [Fr(1) / (0 - e) for e in H0]
    M = gmm(gmm(gH(B), gm([[R0[i] if i == j else 0 for j in range(3)] for i in range(3)])), B)
    okb, inert = inertia_bound_ok(M, H0, Fr(0))
    R.check("positive definite coupling: inertia of M equals inertia of R0 (Sylvester)", "Thm 4.8(b)", "A", okb and inert == (1, 2),
            f"inertia of M = {inert}")
    # Theorem 4.2 realisations always use an indefinite coupling (consistency with Corollary 4.9)
    X = [[Fr(2), Fr(-4), Fr(4)], [Fr(1), Fr(0), Fr(0)], [Fr(0), Fr(1), Fr(0)]]
    Hd, Vd, zd, ad, bd = realize_dilated([X], [Fr(0), Fr(0), Fr(1)], [Fr(1), Fr(0), Fr(0)], Fr(0))
    Vg = gm(Vd[0])
    indefinite = (not hermitian_psd(Vg)) and (not hermitian_psd([[-x for x in r_] for r_ in Vg]))
    R.check("Berstel realisation of Theorem 4.2: the coupling is indefinite, as Corollary 4.9 requires", "Cor 4.9", "A", indefinite)

    # Nontrivial Jordan structure: u_n = (n^2 + 1) 2^n from a 3x3 Jordan block, Theorems 4.1 and 4.2
    J = [[Fr(2), Fr(1), Fr(0)], [Fr(0), Fr(2), Fr(1)], [Fr(0), Fr(0), Fr(2)]]
    x = [Fr(1), Fr(0), Fr(0)]; y = [Fr(1), Fr(1), Fr(2)]
    seq = []; w = list(y)
    for n in range(60):
        seq.append(dot(x, w)); w = mv(J, w)
    H1, V1, z1, a1, b1 = realize_tz(J, x, y, Fr(0), seed=2)
    H2, V2, z2, a2, b2 = realize_dilated([J], x, y, Fr(1, 7))
    ok = single_coeffs(H1, V1, z1, a1, b1, 59) == seq and single_coeffs(H2, V2[0], z2, a2, b2, 59) == seq
    ok &= all(seq[n] == Fr(n * n + n + 4, 4) * 2 ** n for n in range(60))
    R.check("Jordan block of size 3 (eigenvalue 2): Theorems 4.1 and 4.2 reproduce (n^2+n+4) 2^(n-2) exactly", "Thm 4.1, 4.2", "A", ok)

    # d = 9 couplings, exact: Q(n1, n2) padded with seven dummy variables of degree 0
    Q2 = {(2, 0): 1, (0, 2): -2, (0, 0): -1}
    degs = [2, 2] + [0] * 7
    Q9 = {e + (0,) * 7: c for e, c in Q2.items()}
    Ms, _, m, _ = staircase(degs)
    xq, yq = staircase_vectors(Q9, degs)
    H9, V9, z9, a9, b9 = realize_dilated(Ms, xq, yq, Fr(0))
    Rz = [Fr(1) / (z9 - e) for e in H9]
    sp_V = [[[(j, val) for j, val in enumerate(row) if val] for row in V] for V in V9]
    shape = (12, 9, 2, 2, 2, 1, 1, 1, 1)
    u, okF, zeros = {}, True, []
    for idx in sorted(product(*[range(s) for s in shape]), key=sum):
        if sum(idx) == 0:
            vec = [r_ * x_ for r_, x_ in zip(Rz, b9)]
        else:
            vec = [Fr(0)] * len(H9)
            for j in range(9):
                if idx[j]:
                    mm_ = list(idx); mm_[j] -= 1
                    prev = u[tuple(mm_)]
                    for i, row in enumerate(sp_V[j]):
                        s_ = Fr(0)
                        for k, val in row:
                            if prev[k]:
                                s_ += val * prev[k]
                        if s_:
                            vec[i] += s_
            vec = [r_ * x_ for r_, x_ in zip(Rz, vec)]
        u[idx] = vec
        F = sum((x_ * y_ for x_, y_ in zip(a9, vec) if x_ and y_), Fr(0))
        okF &= F == evalQ(Q9, idx)
        if F == 0:
            zeros.append(idx[:2])
    R.check("d = 9 couplings: 162-level real symmetric pencil, F(n) = n1^2 - 2 n2^2 - 1 on 864 multi-indices, no padding zeros",
            "Thm 4.6(b)", "A", okF and len(H9) == 162 and sorted(set(zeros)) == [(1, 0), (3, 2)], f"dimension {len(H9)}")

    # Proposition 7.1: ray-recurrence order of polynomial arrays
    t = sp.Symbol("t")
    okL = True; rep = []
    for Q, degs_ in ((Q2, [2, 2]), ({(1, 1, 1): 1, (0, 0, 0): -5}, [1, 1, 1]), ({(0, 0): 3}, [0, 0]), ({(3,): 1, (0,): -8}, [3])):
        d = len(degs_)
        th = [Fr(k + 2, k + 5) for k in range(d)]
        r_ = []
        for kk in range(4 * (sum(g + 1 for g in degs_)) + 6):
            r_.append(sum(evalQ(Q, n) * prod_(th, n) for n in compositions(kk, d)))
        C, L = berlekamp_massey(r_)
        okL &= L >= sum(g + 1 for g in degs_)
        rep.append(f"degrees {degs_}: ray order {L}, lower bound {sum(g + 1 for g in degs_)}, real construction {2 * d * prod_int(degs_)}")
    R.check("Proposition 7.1: generic ray recurrences of polynomial arrays have order sum(deg_j + 1)", "Prop 7.1", "A", okL, "; ".join(rep))
    # d = 1 lower bound attained: Q(n) = n^3 - 8 by Theorem 4.1 in dimension 4
    X = [[Fr(1), Fr(1), Fr(0), Fr(0)], [Fr(0), Fr(1), Fr(1), Fr(0)], [Fr(0), Fr(0), Fr(1), Fr(1)], [Fr(0), Fr(0), Fr(0), Fr(1)]]
    Qd = {(3,): 1, (0,): -8}
    from exact_arithmetic.core import binomial_basis
    qs = binomial_basis(Qd, [3])
    yv = [qs.get((s,), Fr(0)) for s in range(4)]
    H1, V1, z1, a1, b1 = realize_tz(X, [Fr(1), Fr(0), Fr(0), Fr(0)], yv, Fr(0), seed=4)
    c = single_coeffs(H1, V1, z1, a1, b1, 30)
    R.check("d = 1: Q(n) = n^3 - 8 realised in dimension 4 = deg Q + 1, so the bound of Proposition 7.1 is attained", "Prop 7.1", "A",
            all(c[n] == n ** 3 - 8 for n in range(31)) and len(H1) == 4)
    return R.rows


def prod_(th, n):
    out = Fr(1)
    for a, k in zip(th, n):
        out *= a ** k
    return out


def prod_int(degs):
    out = 1
    for g in degs:
        out *= g + 1
    return out


def compositions(k, d):
    if d == 1:
        yield (k,); return
    for i in range(k + 1):
        for rest in compositions(k - i, d - 1):
            yield (i,) + rest
