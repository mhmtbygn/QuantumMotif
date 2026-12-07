"""Exact rational linear algebra and coefficient generation used by every check.

All quantities are Python Fractions (or Gaussian rationals as pairs handled by sympy where noted);
nothing in this module uses floating-point arithmetic.
"""
from fractions import Fraction as Fr
from itertools import product
from math import comb, factorial


def zeros(n, m=None):
    m = n if m is None else m
    return [[Fr(0)] * m for _ in range(n)]


def eye(n):
    A = zeros(n)
    for i in range(n):
        A[i][i] = Fr(1)
    return A


def tr(A):
    return [list(r) for r in zip(*A)]


def mm(A, B):
    Bt = tr(B)
    return [[sum((x * y for x, y in zip(r, c)), Fr(0)) for c in Bt] for r in A]


def mv(A, v):
    return [sum((x * y for x, y in zip(r, v)), Fr(0)) for r in A]


def dot(u, v):
    return sum((x * y for x, y in zip(u, v)), Fr(0))


def add(A, B, s=1):
    return [[x + s * y for x, y in zip(r, q)] for r, q in zip(A, B)]


def scal(c, A):
    return [[c * x for x in r] for r in A]


def diag(d):
    A = zeros(len(d))
    for i, x in enumerate(d):
        A[i][i] = Fr(x)
    return A


def kron(A, B):
    n, m, p, q = len(A), len(A[0]), len(B), len(B[0])
    C = zeros(n * p, m * q)
    for i in range(n):
        for j in range(m):
            if A[i][j]:
                for k in range(p):
                    for l in range(q):
                        C[i * p + k][j * q + l] = A[i][j] * B[k][l]
    return C


def kron_list(mats):
    out = [[Fr(1)]]
    for M in mats:
        out = kron(out, M)
    return out


def is_symmetric(A):
    n = len(A)
    return all(A[i][j] == A[j][i] for i in range(n) for j in range(n))


def inv(A):
    n = len(A)
    M = [list(map(Fr, r)) + [Fr(int(i == j)) for j in range(n)] for i, r in enumerate(A)]
    for c in range(n):
        p = next(r for r in range(c, n) if M[r][c] != 0)
        M[c], M[p] = M[p], M[c]
        pv = M[c][c]
        M[c] = [x / pv for x in M[c]]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return [r[n:] for r in M]


def rank(A):
    M = [list(r) for r in A]
    n, m = len(M), len(M[0]) if M else 0
    rk = 0
    for c in range(m):
        p = next((r for r in range(rk, n) if M[r][c] != 0), None)
        if p is None:
            continue
        M[rk], M[p] = M[p], M[rk]
        for r in range(n):
            if r != rk and M[r][c] != 0:
                f = M[r][c] / M[rk][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[rk])]
        rk += 1
    return rk


def ldl_pivots(A):
    """Symmetric Gaussian elimination without pivoting. Returns the list of pivots, or None if a
    zero pivot occurs. A symmetric matrix is positive definite iff all pivots exist and are > 0."""
    n = len(A)
    M = [list(r) for r in A]
    piv = []
    for k in range(n):
        p = M[k][k]
        if p == 0:
            return None
        piv.append(p)
        for i in range(k + 1, n):
            if M[i][k] != 0:
                f = M[i][k] / p
                for j in range(k + 1, n):
                    M[i][j] -= f * M[k][j]
    return piv


def is_pos_def(A):
    if not is_symmetric(A):
        return False
    piv = ldl_pivots(A)
    return piv is not None and all(p > 0 for p in piv)


def is_pos_semidef(A):
    """Exact PSD test: a symmetric rational matrix is PSD iff every principal minor is >= 0; here the
    equivalent test 'A + t I is PD for all t > 0' is replaced by an exact LDL with symmetric
    pivoting that removes zero rows/columns."""
    if not is_symmetric(A):
        return False
    M = [list(r) for r in A]
    idx = list(range(len(M)))
    while idx:
        k = next((i for i in idx if M[i][i] != 0), None)
        if k is None:
            # all remaining diagonal entries are zero: PSD iff the remaining block is zero
            return all(M[i][j] == 0 for i in idx for j in idx)
        p = M[k][k]
        if p < 0:
            return False
        idx.remove(k)
        for i in idx:
            if M[i][k] != 0:
                f = M[i][k] / p
                for j in idx:
                    M[i][j] -= f * M[k][j]
    return True


def norm1(A):
    return max(sum(abs(A[i][j]) for i in range(len(A))) for j in range(len(A[0])))


def norminf(A):
    return max(sum(abs(x) for x in r) for r in A)


# ---------------------------------------------------------------- coefficients

def resolvent_diag(H0, z):
    return [Fr(1) / (Fr(z) - Fr(e)) for e in H0]


def single_coeffs(H0, V, z, a, b, N):
    """c_n = a^T R0 (V R0)^n b for real rational data, n = 0..N (exact)."""
    R = resolvent_diag(H0, z)
    v = [r * x for r, x in zip(R, b)]
    out = []
    for _ in range(N + 1):
        out.append(dot(a, v))
        v = [r * x for r, x in zip(R, mv(V, v))]
    return out


def multi_coeffs(H0, Vs, z, a, b, shape):
    """F(n) on the box prod range(shape) by u(0)=R0 b, u(n)=sum_j R0 V_j u(n-e_j), F=a^T u (exact)."""
    R = resolvent_diag(H0, z)
    d = len(Vs)
    u = {}
    F = {}
    for n in sorted(product(*[range(s) for s in shape]), key=sum):
        if sum(n) == 0:
            w = [r * x for r, x in zip(R, b)]
        else:
            w = [Fr(0)] * len(H0)
            for j in range(d):
                if n[j] > 0:
                    m = list(n); m[j] -= 1
                    t = mv(Vs[j], u[tuple(m)])
                    w = [x + y for x, y in zip(w, t)]
            w = [r * x for r, x in zip(R, w)]
        u[n] = w
        F[n] = dot(a, w)
    return F


# ---------------------------------------------------------------- polynomial encoding (Lemma 4.4)

def binomial_basis(Q, degs):
    """Q given as dict {exponent tuple: integer coefficient}; returns q_s with
    Q(n) = sum_s q_s prod_j binom(n_j, s_j) (exact, via finite differences)."""
    d = len(degs)
    vals = {}
    for n in product(*[range(g + 1) for g in degs]):
        vals[n] = sum(Fr(c) * prod_pow(n, e) for e, c in Q.items())
    q = {}
    for s in product(*[range(g + 1) for g in degs]):
        tot = Fr(0)
        for t in product(*[range(x + 1) for x in s]):
            sign = (-1) ** (sum(s) - sum(t))
            tot += sign * prod_int(comb(si, ti) for si, ti in zip(s, t)) * vals[t]
        if tot != 0:
            q[s] = tot
    return q


def prod_pow(n, e):
    out = 1
    for x, k in zip(n, e):
        out *= x ** k
    return out


def prod_int(it):
    out = 1
    for x in it:
        out *= x
    return out


def evalQ(Q, n):
    return sum(Fr(c) * prod_pow(n, e) for e, c in Q.items())


def jordan_unipotent(m):
    U = eye(m)
    for i in range(m - 1):
        U[i][i + 1] = Fr(1)
    return U


def staircase(degs):
    """Matrices M_j = P_j (x) U^(j) of Lemma 4.4, together with the block data."""
    d = len(degs)
    sizes = [g + 1 for g in degs]
    m = prod_int(sizes)
    Ujs = []
    for j in range(d):
        Ujs.append(kron_list([jordan_unipotent(sizes[k]) if k == j else eye(sizes[k]) for k in range(d)]))
    Ms = []
    for j in range(d):
        P = zeros(d)
        for p in range(j + 1):
            P[p][j] = Fr(1)
        Ms.append(kron(P, Ujs[j]))
    return Ms, Ujs, m, sizes


def staircase_vectors(Q, degs):
    d = len(degs)
    sizes = [g + 1 for g in degs]
    m = prod_int(sizes)
    q = binomial_basis(Q, degs)
    v = [Fr(0)] * m
    for s, c in q.items():
        idx = 0
        for sj, nj in zip(s, sizes):
            idx = idx * nj + sj
        v[idx] = c
    x = [Fr(0)] * (d * m)
    x[0] = Fr(1)
    y = []
    for _ in range(d):
        y += v
    return x, y


def word_sum_check(Ms, x, y, Q, box):
    """sum over W(n) of x^T M_w y computed by dynamic programming, compared with Q(n)."""
    D = len(x)
    u = {}
    bad = []
    for n in sorted(product(*[range(s) for s in box]), key=sum):
        if sum(n) == 0:
            w = list(y)
        else:
            w = [Fr(0)] * D
            for j in range(len(Ms)):
                if n[j]:
                    m = list(n); m[j] -= 1
                    w = [a + b for a, b in zip(w, mv(Ms[j], u[tuple(m)]))]
        u[n] = w
        if dot(x, w) != evalQ(Q, n):
            bad.append(n)
    return bad


def bits(fr):
    fr = Fr(fr)
    return max(abs(fr.numerator).bit_length(), fr.denominator.bit_length())


def max_bits(obj):
    if isinstance(obj, (list, tuple)):
        return max((max_bits(o) for o in obj), default=0)
    return bits(obj)
