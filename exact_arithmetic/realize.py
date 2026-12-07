"""Exact realisations of recurrences and polynomial arrays by real symmetric pencils.

realize_tz      : dimension-preserving realisation (Theorem 4.1), Taussky-Zassenhaus + congruence.
realize_dilated : explicit realisation of dimension 2K at levels z -/+ 1/2 (Theorem 4.2 / Lemma 4.6),
                  using only the fixed congruence  Omega = P^T Gamma P ; polynomial time.
"""
from fractions import Fraction as Fr
from .core import mm, mv, tr, inv, eye, zeros, is_symmetric, diag
from .legacy_linalg import congruence_diagonalize, symmetric_transposer


def realize_tz(X, x, y, z=Fr(0), seed=0):
    Tm = symmetric_transposer(X, seed=seed)
    B = mm(Tm, X)
    assert is_symmetric(B)
    L, d = congruence_diagonalize(inv(Tm))
    S = mm(mm(tr(L), B), L)
    assert is_symmetric(S)
    b = mv(tr(L), x)
    aR = mv(inv(L), y)
    a = [ai / di for ai, di in zip(aR, d)]
    H0 = [Fr(z) - 1 / di for di in d]
    return H0, S, Fr(z), a, b


def _blockdiag(A, B):
    n, m = len(A), len(B)
    C = zeros(n + m)
    for i in range(n):
        for j in range(n):
            C[i][j] = A[i][j]
    for i in range(m):
        for j in range(m):
            C[n + i][n + j] = B[i][j]
    return C


def realize_dilated(Xs, x, y, z=Fr(0)):
    """Common real symmetric realisation of x^T X_{w1}...X_{wk} y for every word w.

    Returns H0 (diagonal levels), symmetric V_j, a, b with
    a^T R0 V_{w1} R0 ... V_{wk} R0 b = x^T X_{w1} ... X_{wk} y,  R0 = diag(2 I, -2 I).
    """
    K = len(x)
    I, O = eye(K), zeros(K)
    P = [ri + rj for ri, rj in zip(I, I)] + [ri + [-v for v in rj] for ri, rj in zip(I, I)]
    Pinv = [[v / 2 for v in r] for r in P]                      # P^2 = 2 I
    Omega = [ro + ri for ro, ri in zip(O, I)] + [ri + ro for ri, ro in zip(I, O)]
    Vs = []
    for X in Xs:
        Xt = _blockdiag(X, tr(X))
        OX = mm(Omega, Xt)
        assert is_symmetric(OX)
        S = mm(mm(tr(Pinv), OX), Pinv)
        assert is_symmetric(S)
        Vs.append(S)
    xt = list(x) + [Fr(0)] * K
    yt = list(y) + [Fr(0)] * K
    a = mv(tr(Pinv), xt)                                        # a = P^{-T} x~
    Gam = [Fr(1, 2)] * K + [Fr(-1, 2)] * K
    Py = mv(P, yt)
    b = [g * v for g, v in zip(Gam, Py)]                        # b = Gamma P y~
    H0 = [Fr(z) - Fr(1, 2)] * K + [Fr(z) + Fr(1, 2)] * K        # R0 = Gamma^{-1} = diag(2I, -2I)
    return H0, Vs, Fr(z), a, b
