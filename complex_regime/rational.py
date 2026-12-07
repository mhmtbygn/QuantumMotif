"""Theorem 5.10: Gaussian-rational realisation at complex energy with positive semidefinite couplings.

The diagonal-H0 construction of Theorem 5.6 needs algebraic numbers. Here H0 is a Gaussian-rational
Hermitian (non-diagonal) matrix, and every entry of H0, V_j, a, b lies in Q(i). The doubling
W -> W (+) W makes the positive definite form Pi^{-1} (+) Pi^{-1} a Gram matrix S^H S over Q(i):
after a rational LDL^T factorisation, each pair diag(delta, delta) is written as Q^H Q with the
quaternion-type matrix Q = [[alpha, beta], [-conj(beta), conj(alpha)]], |alpha|^2 + |beta|^2 = delta,
obtained from a four-square decomposition of delta (Lagrange).
All computations are exact."""
from fractions import Fraction as Fr
from math import isqrt
from exact_arithmetic.core import staircase_vectors, tr, add, inv, zeros
from exact_arithmetic.gauss import G, I, gm, gzeros, geye, gH, gmm, gmv, ginv, gdot_h, is_hermitian, hermitian_psd
from accretive_symmetrizer.construct import symmetriser, staircase_Us


def _two_squares_prime(p):
    """p prime, p = 2 or p = 1 mod 4: integers (s, t) with s^2 + t^2 = p (Cornacchia)."""
    if p == 2:
        return 1, 1
    c = 2
    while pow(c, (p - 1) // 2, p) != p - 1:
        c += 1
    x = pow(c, (p - 1) // 4, p)
    r0, r1 = p, x
    while r1 * r1 > p:
        r0, r1 = r1, r0 % r1
    t = isqrt(p - r1 * r1)
    assert r1 * r1 + t * t == p
    return r1, t


def four_squares(N, seed=0):
    """Integers (a,b,c,d) with a^2+b^2+c^2+d^2 = N, by the randomised method of Rabin and Shallit:
    choose a, b so that N - a^2 - b^2 is a prime congruent to 1 mod 4 (or 0, 1, 2), then split that
    prime as a sum of two squares. The random choices use a fixed seed, so the output is reproducible;
    the result is verified exactly by the caller."""
    import random
    from sympy import isprime
    if N == 0:
        return 0, 0, 0, 0
    k = 0
    while N % 4 == 0:
        N //= 4; k += 1
    if N < 10 ** 6:
        r = isqrt(N)
        for a in range(r, -1, -1):
            for b in range(isqrt(N - a * a), -1, -1):
                rem = N - a * a - b * b
                for c in range(isqrt(rem), -1, -1):
                    d = isqrt(rem - c * c)
                    if c * c + d * d == rem:
                        return tuple(2 ** k * v for v in (a, b, c, d))
    rng = random.Random(seed)
    r = isqrt(N)
    while True:
        a = rng.randrange(0, r + 1); b = rng.randrange(0, isqrt(N - a * a) + 1)
        p = N - a * a - b * b
        if p in (0, 1, 2) or (p % 4 == 1 and isprime(p)):
            if p == 0:
                c = d = 0
            elif p == 1:
                c, d = 1, 0
            else:
                c, d = _two_squares_prime(p)
            assert a * a + b * b + c * c + d * d == N
            return tuple(2 ** k * v for v in (a, b, c, d))


def ldl(Y):
    n = len(Y)
    L = [[Fr(int(i == j)) for j in range(n)] for i in range(n)]
    A = [list(r) for r in Y]
    D = []
    for k in range(n):
        p = A[k][k]
        assert p > 0
        D.append(p)
        for i in range(k + 1, n):
            L[i][k] = A[i][k] / p
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] -= L[i][k] * A[k][j]
    return L, D


def gram_factor(Y):
    """S over Q(i) of size 2n with S^H S = Y (+) Y, for rational symmetric positive definite Y."""
    n = len(Y)
    L, D = ldl(Y)
    Gm = gzeros(2 * n)
    for i, dl in enumerate(D):
        N = dl.numerator * dl.denominator
        a, b, c, d = four_squares(N)
        q = dl.denominator
        al = G(Fr(a, q), Fr(b, q)); be = G(Fr(c, q), Fr(d, q))
        assert al.norm() + be.norm() == dl
        Gm[i][i] = al; Gm[i][n + i] = be
        Gm[n + i][i] = -be.conj(); Gm[n + i][n + i] = al.conj()
    LL = gzeros(2 * n)
    for i in range(n):
        for j in range(n):
            LL[i][j] = G(L[i][j]); LL[n + i][n + j] = G(L[i][j])
    S = gmm(Gm, [list(r) for r in zip(*LL)])        # S = G (L (+) L)^T
    return S


def blockdiag2(A):
    n = len(A)
    B = [[Fr(0)] * (2 * n) for _ in range(2 * n)]
    for i in range(n):
        for j in range(n):
            B[i][j] = A[i][j]; B[n + i][n + j] = A[i][j]
    return B


def build_general(Ms, W, x, y, x0=Fr(0), eta=Fr(1)):
    """Theorem 5.10 for any real family M_j with a rational common accretive symmetriser W and real
    probes x, y: Gaussian-rational Hermitian H0, V_j >= 0, a, b of dimension 2 dim(W) with
    a^H R0 V_w1 R0 ... V_wk R0 b = (-i)^k x^T M_w1 ... M_wk y."""
    n = len(W)
    Wh = blockdiag2(W)
    Wt = tr(Wh)
    Pi = [[(u + v) / (2 * eta) for u, v in zip(r, s)] for r, s in zip(Wh, Wt)]
    Y = inv([r[:n] for r in Pi[:n]])                 # Pi^{-1} on one copy
    S = gram_factor(Y)                                # S^H S = Pi^{-1} (+) Pi^{-1}
    A = [[G(0, (u - v) / 2) for u, v in zip(r, s)] for r, s in zip(Wh, Wt)]   # i (W - W^T)/2
    SAS = gmm(gmm(S, A), gH(S))
    H0 = [[(G(x0) if i == j else G()) - SAS[i][j] for j in range(2 * n)] for i in range(2 * n)]
    Vs = []
    for M in Ms:
        MW = [[sum((M[i][k] * W[k][j] for k in range(n) if M[i][k]), Fr(0)) for j in range(n)] for i in range(n)]
        Vs.append(gmm(gmm(S, gm(blockdiag2(MW))), gH(S)))
    xh = [G(v) for v in x] + [G()] * n
    yh = [G(v) for v in y] + [G()] * n
    b = gmv(S, yh)
    z = G(x0, eta)
    zbH = [[(z.conj() if i == j else G()) - H0[i][j] for j in range(2 * n)] for i in range(2 * n)]
    SinvH = gH(ginv(S))
    a = gmv(zbH, gmv(SinvH, xh))
    return dict(H0=H0, Vs=Vs, z=z, a=a, b=b, S=S, W=W)


def build(Q, degs, x0=Fr(0), eta=Fr(1), Sy=None):
    Us, Cs = staircase_Us(degs)
    Sy = Sy or symmetriser(Us, Cs=Cs)
    x, y = staircase_vectors(Q, degs)
    out = build_general(Sy["Ms"], Sy["W"], x, y, x0, eta)
    out["q"] = Sy["q"]
    return out


def coeffs(H0, Vs, z, a, b, shape):
    from itertools import product
    D = len(H0)
    zm = [[(z if i == j else G()) - H0[i][j] for j in range(D)] for i in range(D)]
    R0 = ginv(zm)
    K = [gmm(R0, V) for V in Vs]
    u, F = {}, {}
    for idx in sorted(product(*[range(s) for s in shape]), key=sum):
        if sum(idx) == 0:
            w = gmv(R0, b)
        else:
            w = [G()] * D
            for j in range(len(Vs)):
                if idx[j]:
                    m = list(idx); m[j] -= 1
                    t = gmv(K[j], u[tuple(m)])
                    w = [p + q for p, q in zip(w, t)]
        u[idx] = w
        F[idx] = gdot_h(a, w)
    return F
