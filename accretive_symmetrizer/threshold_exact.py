"""Theorem 5.11: monotonicity of the admissible scaling and the exact critical parameter.

For a graded block lower-triangular family W(q) with blocks W_jp = q^(j-1) H_jp (p <= j), the matrix
S(q) = W(q) + W(q)^T is congruent to T(r), r = sqrt(q), whose (j,p) block is r^|j-p| times a fixed block.
Hence T(r) = T(1) o (K(r) (x) J_m), with K(r) the Kac-Murdock-Szego matrix [r^|j-p|], and the Schur
product theorem makes the admissible set {q > 0 : S(q) > 0} an interval (0, q*). The critical value q* is
the smallest positive root of tau(q) = det T(sqrt q), a polynomial with rational coefficients.

Everything here is exact (integers and fractions); sympy is used only to factor tau over Q."""
from fractions import Fraction as Fr
from math import lcm
from exact_arithmetic.core import zeros, is_pos_def, add, tr

# ------------------------------------------------------------------ graded matrices


def blocks_from_staircase(Gs):
    """H_jp = G_j for p <= j (Theorem 5.5)."""
    d = len(Gs)
    return {(j, p): Gs[j] for j in range(d) for p in range(j + 1)}


def sizes_of(H, d):
    return [len(H[(j, j)]) for j in range(d)]


def offsets(sz):
    o = [0]
    for s in sz:
        o.append(o[-1] + s)
    return o


def W_of_q(H, d, q):
    sz = sizes_of(H, d); off = offsets(sz)
    W = zeros(off[-1])
    for (j, p), B in H.items():
        s = q ** j
        for i in range(sz[j]):
            for k in range(sz[p]):
                W[off[j] + i][off[p] + k] = s * B[i][k]
    return W


def S_of_q(H, d, q):
    W = W_of_q(H, d, q)
    return add(W, tr(W))


def T_of_r(H, d, r):
    """Normalised matrix: (j,p) block r^(j-p) H_jp for p < j, its transpose above, H_jj + H_jj^T on the diagonal."""
    sz = sizes_of(H, d); off = offsets(sz)
    T = zeros(off[-1])
    for (j, p), B in H.items():
        f = r ** (j - p)
        for i in range(sz[j]):
            for k in range(sz[p]):
                T[off[j] + i][off[p] + k] += f * B[i][k]
                T[off[p] + k][off[j] + i] += f * B[i][k]
    return T


def kms(r, d):
    return [[r ** abs(i - k) for k in range(d)] for i in range(d)]


def schur_identity_holds(H, d, r1, r2):
    """T(r1) = T(r2) o (K(r1/r2) (x) J): exact check of the identity used in the proof."""
    sz = sizes_of(H, d); off = offsets(sz)
    T1, T2 = T_of_r(H, d, r1), T_of_r(H, d, r2)
    K = kms(r1 / r2, d)
    blk = [j for j in range(d) for _ in range(sz[j])]
    n = off[-1]
    return all(T1[a][b] == T2[a][b] * K[blk[a]][blk[b]] for a in range(n) for b in range(n))


def congruence_holds(H, d, r):
    """diag(q^(-(j-1)/2)) S(q) diag(q^(-(j-1)/2)) = T(r) with q = r^2, checked exactly."""
    sz = sizes_of(H, d)
    blk = [j for j in range(d) for _ in range(sz[j])]
    S = S_of_q(H, d, r * r)
    T = T_of_r(H, d, r)
    n = len(S)
    return all(S[a][b] == T[a][b] * r ** (blk[a] + blk[b]) for a in range(n) for b in range(n))

# ------------------------------------------------------------------ exact determinants and tau


def det_bareiss(A):
    """Exact determinant of a rational matrix by fraction-free elimination on an integer scaling."""
    n = len(A)
    L = 1
    for r in A:
        for x in r:
            L = lcm(L, x.denominator)
    M = [[int(x * L) for x in r] for r in A]
    sign, prev = 1, 1
    for k in range(n - 1):
        if M[k][k] == 0:
            piv = next((i for i in range(k + 1, n) if M[i][k] != 0), None)
            if piv is None:
                return Fr(0)
            M[k], M[piv] = M[piv], M[k]
            sign = -sign
        akk = M[k][k]
        for i in range(k + 1, n):
            aik = M[i][k]
            row_i, row_k = M[i], M[k]
            for j in range(k + 1, n):
                row_i[j] = (row_i[j] * akk - aik * row_k[j]) // prev
            row_i[k] = 0
        prev = akk
    return Fr(sign * M[n - 1][n - 1], L ** n)


def interpolate(xs, ys):
    """Coefficients (low to high) of the interpolating polynomial, exact (Newton form)."""
    n = len(xs)
    c = list(ys)
    for j in range(1, n):
        for i in range(n - 1, j - 1, -1):
            c[i] = (c[i] - c[i - 1]) / (xs[i] - xs[i - j])
    poly = [Fr(0)] * n
    for i in range(n - 1, -1, -1):
        # poly = poly * (x - xs[i]) + c[i]
        new = [Fr(0)] * n
        for k in range(n - 1):
            new[k + 1] += poly[k]
            new[k] -= xs[i] * poly[k]
        new[0] += c[i]
        poly = new
    while len(poly) > 1 and poly[-1] == 0:
        poly.pop()
    return poly


def tau_polynomial(H, d):
    """tau(q) = det T(sqrt q); degree <= N(d-1)/2. Interpolated at q = 1, 4, 9, ... and validated at
    one extra node."""
    N = sum(sizes_of(H, d))
    deg = (N * (d - 1)) // 2
    rs = [Fr(k) for k in range(1, deg + 2)]
    qs = [r * r for r in rs]
    vals = [det_bareiss(T_of_r(H, d, r)) for r in rs]
    poly = interpolate(qs, vals)
    r = Fr(deg + 2)
    check = det_bareiss(T_of_r(H, d, r)) == peval_low(poly, r * r)
    return poly, check


def peval_low(p, x):
    s = Fr(0)
    for c in reversed(p):
        s = s * x + c
    return s

# ------------------------------------------------------------------ Sturm isolation (low-to-high coefficients)


def _strip(p):
    p = list(p)
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p if p else [Fr(0)]


def _rem(a, b):
    """remainder of a by b (coefficients low to high, b nonzero)"""
    a = _strip(a); b = _strip(b)
    db = len(b) - 1
    while len(a) - 1 >= db and not (len(a) == 1 and a[0] == 0):
        c = a[-1] / b[-1]
        sh = len(a) - 1 - db
        for i, bi in enumerate(b):
            a[sh + i] -= c * bi
        a.pop()
        a = _strip(a)
        if db == 0:
            return [Fr(0)]
    return a


def _der(p):
    return _strip([i * c for i, c in enumerate(p)][1:])


def sturm(p):
    ch = [_strip(p), _der(p)]
    while not (len(ch[-1]) == 1 and ch[-1][0] == 0):
        r = _rem(ch[-2], ch[-1])
        if len(r) == 1 and r[0] == 0:
            break
        ch.append([-x for x in r])
    return ch


def _var(ch, x):
    v = [peval_low(q, x) for q in ch]
    v = [t for t in v if t != 0]
    return sum(1 for a, b in zip(v, v[1:]) if (a > 0) != (b > 0))


def count(ch, l, u):
    return _var(ch, l) - _var(ch, u)


def smallest_positive_root(p, width=Fr(1, 2 ** 40)):
    """Isolating interval (l, u] of the smallest positive root of p, of width <= width, by Sturm bisection."""
    ch = sturm(p)
    cauchy = 1 + max(abs(c / p[-1]) for c in p[:-1])
    if count(ch, Fr(0), cauchy) == 0:
        return None
    l, u = Fr(0), cauchy
    while True:                                   # shrink u until exactly one root in (0, u]
        k = count(ch, Fr(0), u)
        if k == 1:
            break
        mid = u / 2
        if count(ch, Fr(0), mid) >= 1:
            u = mid
        else:
            l = mid
            break
    while count(ch, l, u) != 1:                   # root in (l, u], unique there
        mid = (l + u) / 2
        if count(ch, Fr(0), mid) >= 1:
            u = mid
        else:
            l = mid
    while u - l > width:
        mid = (l + u) / 2
        if count(ch, l, mid) == 1:
            u = mid
        else:
            l = mid
    return l, u, ch


def minimal_polynomial_factor(p, l, u):
    """The irreducible factor of p over Q that has the root in (l, u] (sympy factorisation)."""
    import sympy as sp
    x = sp.Symbol("x")
    P = sp.Poly(list(reversed([sp.Rational(c.numerator, c.denominator) for c in p])), x, domain="QQ")
    _, facs = sp.factor_list(P)
    for f, _m in facs:
        coeffs = [Fr(int(c.p), int(c.q)) for c in reversed(f.all_coeffs())]
        if count(sturm(coeffs), l, u) == 1:
            lc = coeffs[-1]
            return [c / lc for c in coeffs]
    return None


def exact_threshold(H, d, width=Fr(1, 2 ** 40)):
    """q* with an isolating interval, its minimal polynomial and an independent LDL^T certificate:
    S(l) positive definite and S(u) not positive definite."""
    tau, interp_ok = tau_polynomial(H, d)
    if len(tau) == 1:                                  # constant tau = det T(0) > 0: no positive root
        return dict(tau=tau, finite=False, interp_ok=interp_ok, tau0_positive=tau[0] > 0)
    res = smallest_positive_root(tau, width)
    if res is None:
        return dict(tau=tau, finite=False, interp_ok=interp_ok, tau0_positive=tau[0] > 0)
    l, u, _ = res
    mp = minimal_polynomial_factor(tau, l, u)
    ldl_ok = is_pos_def(S_of_q(H, d, l)) and not is_pos_def(S_of_q(H, d, u))
    return dict(tau=tau, finite=True, lo=l, hi=u, minpoly=mp, interp_ok=interp_ok, ldl_ok=ldl_ok,
                tau0_positive=tau[0] > 0)


def bisect_threshold(H, d, steps=30, hi=Fr(1)):
    """Algorithm of Theorem 5.11(d): by monotonicity, exact LDL^T tests at rational q decide q < q*.
    Returns None when tau has no positive root (q* infinite: every q > 0 is admissible)."""
    tau, _ = tau_polynomial(H, d)
    if len(tau) == 1 or smallest_positive_root(tau, Fr(1)) is None:
        return None
    while is_pos_def(S_of_q(H, d, hi)):
        hi *= 2
    lo = Fr(0)
    for _ in range(steps):
        mid = (lo + hi) / 2
        if is_pos_def(S_of_q(H, d, mid)):
            lo = mid
        else:
            hi = mid
    return lo, hi


def simplest_between(a, b):
    """The rational with the smallest denominator in the open interval (a, b), 0 <= a < b (Stern-Brocot)."""
    assert 0 <= a < b
    lo_n, lo_d, hi_n, hi_d = 0, 1, 1, 0
    while True:
        m_n, m_d = lo_n + hi_n, lo_d + hi_d
        m = Fr(m_n, m_d)
        if m <= a:
            lo_n, lo_d = m_n, m_d
        elif m >= b:
            hi_n, hi_d = m_n, m_d
        else:
            return m
