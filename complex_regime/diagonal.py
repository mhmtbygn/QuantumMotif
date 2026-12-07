"""Proposition 5.15 and Example 5.16: rational diagonal H0 in the framework of Lemma 5.4.

Given a real rational common accretive symmetriser W of real matrices M_j, the pencil Omega = iW gives
Pi = (W + W^T)/(2 eta) and A = i (W - W^T)/2. A rational diagonal H0 with Gaussian-rational S exists
(after doubling) iff every eigenvalue of Pi^(-1) A = i eta (W + W^T)^(-1) (W - W^T) is rational; without
doubling it suffices that the Pi-norms of a Pi-orthogonal Gaussian-rational eigenbasis are sums of two
rational squares. Everything is exact over Q(i)."""
from fractions import Fraction as Fr
from math import isqrt
import sympy as sp
from exact_arithmetic.core import mm, tr, add, inv
from exact_arithmetic.gauss import G, gm, gH, gmm, gmv, ginv, hermitian_psd, is_hermitian


def eigen_criterion(W, eta):
    """Rational eigenvalues of Pi^(-1) A, or None if some eigenvalue is irrational."""
    Wm = sp.Matrix([[sp.Rational(x.numerator, x.denominator) for x in r] for r in W])
    B = (Wm + Wm.T).inv() * (Wm - Wm.T)
    lam = sp.Symbol("l")
    roots = sp.roots(sp.Poly(B.charpoly(lam).as_expr(), lam))
    if sum(roots.values()) != Wm.shape[0]:
        return None
    eta_s = sp.Rational(eta.numerator, eta.denominator)
    out = []
    for r, mult in roots.items():
        v = sp.nsimplify(sp.I * eta_s * r)
        if not v.is_rational:
            return None
        out += [Fr(int(sp.fraction(v)[0]), int(sp.fraction(v)[1]))] * mult
    return sorted(out)


def _gnull(A):
    """Null space over Q(i) (list of column vectors)."""
    m = len(A); n = len(A[0])
    R = [list(r) for r in A]
    piv, row = [], 0
    for col in range(n):
        pr = next((i for i in range(row, m) if R[i][col] != G()), None)
        if pr is None:
            continue
        R[row], R[pr] = R[pr], R[row]
        inv_p = G(1) / R[row][col]
        R[row] = [x * inv_p for x in R[row]]
        for i in range(m):
            if i != row and R[i][col] != G():
                f = R[i][col]
                R[i] = [a - f * b for a, b in zip(R[i], R[row])]
        piv.append(col)
        row += 1
        if row == m:
            break
    out = []
    for f in [c for c in range(n) if c not in piv]:
        v = [G()] * n
        v[f] = G(1)
        for i, pc in enumerate(piv):
            v[pc] = -R[i][f]
        out.append(v)
    return out


def _form(u, P, v):
    return sum((u[i].conj() * P[i][j] * v[j] for i in range(len(u)) for j in range(len(v)) if not P[i][j] == G()), G())


def two_squares(q):
    """alpha in Q(i) with |alpha|^2 = q (q > 0 rational), or None if q is not a sum of two rational squares."""
    N = q.numerator * q.denominator
    a = 0
    while a * a <= N:
        b2 = N - a * a
        b = isqrt(b2)
        if b * b == b2:
            return G(Fr(a, q.denominator), Fr(b, q.denominator))
        a += 1
    return None


def realise_diagonal(Ms, W, x, y, eta=Fr(1), xi=Fr(0)):
    """Rational diagonal H0, Gaussian-rational V_j >= 0, a, b without doubling (Proposition 5.15(a)).
    Returns None if the criterion fails or a Pi-norm is not a sum of two squares."""
    lams = eigen_criterion(W, eta)
    if lams is None:
        return None
    n = len(W)
    Pi = [[G((u + v) / (2 * eta)) for u, v in zip(r, s)] for r, s in zip(W, tr(W))]
    A = [[G(0, (u - v) / 2) for u, v in zip(r, s)] for r, s in zip(W, tr(W))]
    cols, levels = [], []
    for lam in sorted(set(lams)):
        Mx = [[A[i][j] - G(lam) * Pi[i][j] for j in range(n)] for i in range(n)]
        basis = _gnull(Mx)
        ortho = []
        for v in basis:                               # Gram-Schmidt in the Pi inner product
            for u in ortho:
                c = _form(u, Pi, v) / _form(u, Pi, u)
                v = [vi - c * ui for vi, ui in zip(v, u)]
            ortho.append(v)
        for v in ortho:
            dlt = _form(v, Pi, v)
            al = two_squares(dlt.re)
            if al is None:
                return None
            cols.append([vi / al for vi in v])
            levels.append(xi - lam)
    Y = [[cols[k][i] for k in range(n)] for i in range(n)]
    S = gH(Y)                                          # S = Y^H
    H0 = [[G(levels[i]) if i == j else G() for j in range(n)] for i in range(n)]
    Vs = []
    for M in Ms:
        MW = mm(M, W)
        Vs.append(gmm(gmm(S, gm(MW)), Y))
    z = G(xi, eta)
    b = gmv(S, [G(v) for v in y])
    Yinv = ginv(Y)
    a = gmv([[(z.conj() - H0[i][j]) if i == j else -H0[i][j] for j in range(n)] for i in range(n)], gmv(Yinv, [G(v) for v in x]))
    checks = dict(YPY=gmm(gmm(gH(Y), Pi), Y), YAY=gmm(gmm(gH(Y), A), Y))
    return dict(H0=H0, Vs=Vs, z=z, a=a, b=b, levels=levels, S=S, checks=checks)


def verify_diag(out):
    n = len(out["H0"])
    I_ok = all(out["checks"]["YPY"][i][j] == G(int(i == j)) for i in range(n) for j in range(n))
    L_ok = all(out["checks"]["YAY"][i][j] == (G(out["z"].re - out["levels"][i]) if i == j else G()) for i in range(n) for j in range(n))
    psd = all(is_hermitian(V) and hermitian_psd(V) for V in out["Vs"])
    diag_rational = all(out["H0"][i][j] == G() for i in range(n) for j in range(n) if i != j) and \
        all(out["H0"][i][i].im == 0 for i in range(n))
    return I_ok and L_ok and psd and diag_rational
