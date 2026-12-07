"""Exact rational linear algebra on lists of fractions.Fraction (no floating point)."""
from fractions import Fraction
import random

F = Fraction


def mat(rows):
    return [[F(x) for x in r] for r in rows]


def zeros(n, m=None):
    m = n if m is None else m
    return [[F(0)] * m for _ in range(n)]


def eye(n):
    A = zeros(n)
    for i in range(n):
        A[i][i] = F(1)
    return A


def T(A):
    return [list(r) for r in zip(*A)]


def mm(A, B):
    Bt = T(B)
    return [[sum((a * b for a, b in zip(r, c)), F(0)) for c in Bt] for r in A]


def mv(A, v):
    return [sum((a * x for a, x in zip(r, v)), F(0)) for r in A]


def vm(v, A):
    return mv(T(A), v)


def dot(u, v):
    return sum((a * b for a, b in zip(u, v)), F(0))


def diag(d):
    A = zeros(len(d))
    for i, x in enumerate(d):
        A[i][i] = F(x)
    return A


def is_symmetric(A):
    n = len(A)
    return all(A[i][j] == A[j][i] for i in range(n) for j in range(n))


def inv(A):
    n = len(A)
    M = [list(r) + e for r, e in zip(A, eye(n))]
    for c in range(n):
        p = next((r for r in range(c, n) if M[r][c] != 0), None)
        if p is None:
            raise ZeroDivisionError("singular matrix")
        M[c], M[p] = M[p], M[c]
        pv = M[c][c]
        M[c] = [x / pv for x in M[c]]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return [r[n:] for r in M]


def det(A):
    n = len(A)
    M = [list(r) for r in A]
    d = F(1)
    for c in range(n):
        p = next((r for r in range(c, n) if M[r][c] != 0), None)
        if p is None:
            return F(0)
        if p != c:
            M[c], M[p] = M[p], M[c]
            d = -d
        d *= M[c][c]
        for r in range(c + 1, n):
            if M[r][c] != 0:
                f = M[r][c] / M[c][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return d


def nullspace(A):
    """Basis of the right nullspace of A (exact)."""
    rows, cols = len(A), len(A[0])
    M = [list(r) for r in A]
    piv = []
    r = 0
    for c in range(cols):
        p = next((i for i in range(r, rows) if M[i][c] != 0), None)
        if p is None:
            continue
        M[r], M[p] = M[p], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(rows):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [x - f * y for x, y in zip(M[i], M[r])]
        piv.append(c)
        r += 1
        if r == rows:
            break
    free = [c for c in range(cols) if c not in piv]
    basis = []
    for f in free:
        v = [F(0)] * cols
        v[f] = F(1)
        for i, pc in enumerate(piv):
            v[pc] = -M[i][f]
        basis.append(v)
    return basis


def congruence_diagonalize(A):
    """For symmetric nonsingular A over Q return (L, d) with A = L diag(d) L^T, L invertible.

    Symmetric Gaussian elimination: E A E^T = diag(d), L = E^{-1}.
    """
    n = len(A)
    S = [list(r) for r in A]
    E = eye(n)

    def add(i, j, f):  # row_i += f row_j and col_i += f col_j
        S[i] = [x + f * y for x, y in zip(S[i], S[j])]
        for r in S:
            r[i] += f * r[j]
        E[i] = [x + f * y for x, y in zip(E[i], E[j])]

    def swap(i, j):
        S[i], S[j] = S[j], S[i]
        for r in S:
            r[i], r[j] = r[j], r[i]
        E[i], E[j] = E[j], E[i]

    for k in range(n):
        if S[k][k] == 0:
            j = next((j for j in range(k + 1, n) if S[j][j] != 0), None)
            if j is not None:
                swap(k, j)
            else:
                j = next((j for j in range(k + 1, n) if S[k][j] != 0), None)
                if j is None:
                    raise ValueError("matrix is singular")
                add(k, j, F(1))
        for j in range(k + 1, n):
            if S[j][k] != 0:
                add(j, k, -S[j][k] / S[k][k])
    d = [S[i][i] for i in range(n)]
    assert all(S[i][j] == 0 for i in range(n) for j in range(n) if i != j)
    return inv(E), d


def symmetric_transposer(M, seed=0):
    """Nonsingular symmetric T with T M = M^T T (Taussky-Zassenhaus 1959), exact over Q."""
    n = len(M)
    idx = [(i, j) for i in range(n) for j in range(i, n)]
    pos = {p: k for k, p in enumerate(idx)}

    def var(i, j):
        return pos[(min(i, j), max(i, j))]

    rows = []
    for i in range(n):
        for j in range(n):
            row = [F(0)] * len(idx)
            # (T M)_{ij} - (M^T T)_{ij} = sum_k T_ik M_kj - M_ki T_kj
            for k in range(n):
                row[var(i, k)] += M[k][j]
                row[var(k, j)] -= M[k][i]
            rows.append(row)
    basis = nullspace(rows)
    rng = random.Random(seed)
    for _ in range(200):
        coeff = [F(rng.randint(-5, 5)) for _ in basis]
        t = [sum((c * b[k] for c, b in zip(coeff, basis)), F(0)) for k in range(len(idx))]
        Tm = zeros(n)
        for (i, j), k in pos.items():
            Tm[i][j] = Tm[j][i] = t[k]
        if det(Tm) != 0:
            return Tm
    raise RuntimeError("no nonsingular symmetric transposer found")
