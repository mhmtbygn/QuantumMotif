"""Exact Gaussian-rational arithmetic (elements of Q(i)) and dense/sparse linear algebra over Q(i).

No floating-point arithmetic is used anywhere in this module."""
from fractions import Fraction as Fr


class G:
    __slots__ = ("re", "im")

    def __init__(self, re=0, im=0):
        self.re = re if isinstance(re, Fr) else Fr(re)
        self.im = im if isinstance(im, Fr) else Fr(im)

    @staticmethod
    def of(x):
        return x if isinstance(x, G) else G(x, 0)

    def __add__(self, o):
        o = G.of(o); return G(self.re + o.re, self.im + o.im)
    __radd__ = __add__

    def __sub__(self, o):
        o = G.of(o); return G(self.re - o.re, self.im - o.im)

    def __rsub__(self, o):
        return G.of(o) - self

    def __neg__(self):
        return G(-self.re, -self.im)

    def __mul__(self, o):
        o = G.of(o)
        return G(self.re * o.re - self.im * o.im, self.re * o.im + self.im * o.re)
    __rmul__ = __mul__

    def conj(self):
        return G(self.re, -self.im)

    def norm(self):
        return self.re * self.re + self.im * self.im

    def inv(self):
        n = self.norm()
        return G(self.re / n, -self.im / n)

    def __truediv__(self, o):
        return self * G.of(o).inv()

    def __rtruediv__(self, o):
        return G.of(o) * self.inv()

    def __eq__(self, o):
        o = G.of(o); return self.re == o.re and self.im == o.im

    def __hash__(self):
        return hash((self.re, self.im))

    def __bool__(self):
        return self.re != 0 or self.im != 0

    def __repr__(self):
        return f"({self.re}{'+' if self.im >= 0 else '-'}{abs(self.im)}i)"

    def tostr(self):
        return [str(self.re), str(self.im)]


I = G(0, 1)


def gm(A):
    return [[G.of(x) for x in r] for r in A]


def gzeros(n, m=None):
    m = n if m is None else m
    return [[G() for _ in range(m)] for _ in range(n)]


def geye(n):
    A = gzeros(n)
    for i in range(n):
        A[i][i] = G(1)
    return A


def gH(A):
    return [[A[j][i].conj() for j in range(len(A))] for i in range(len(A[0]))]


def gT(A):
    return [[A[j][i] for j in range(len(A))] for i in range(len(A[0]))]


def gmm(A, B):
    n, k, m = len(A), len(B), len(B[0])
    C = gzeros(n, m)
    for i in range(n):
        Ai = A[i]; Ci = C[i]
        for l in range(k):
            a = Ai[l]
            if a:
                Bl = B[l]
                for j in range(m):
                    b = Bl[j]
                    if b:
                        Ci[j] = Ci[j] + a * b
    return C


def gmv(A, v):
    out = []
    for r in A:
        s = G()
        for x, y in zip(r, v):
            if x and y:
                s = s + x * y
        out.append(s)
    return out


def gdot_h(a, v):
    """a^H v"""
    s = G()
    for x, y in zip(a, v):
        if x and y:
            s = s + x.conj() * y
    return s


def ginv(A):
    n = len(A)
    M = [list(r) + [G(int(i == j)) for j in range(n)] for i, r in enumerate(A)]
    for c in range(n):
        p = next(r for r in range(c, n) if M[r][c])
        M[c], M[p] = M[p], M[c]
        pv = M[c][c].inv()
        M[c] = [x * pv for x in M[c]]
        for r in range(n):
            if r != c and M[r][c]:
                f = M[r][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return [r[n:] for r in M]


def is_hermitian(A):
    n = len(A)
    return all(A[i][j] == A[j][i].conj() for i in range(n) for j in range(n))


def hermitian_psd(A, strict=False):
    """Exact test of positive (semi)definiteness of a Hermitian matrix over Q(i) by Hermitian
    Gaussian elimination with diagonal pivoting; pivots are real rationals."""
    if not is_hermitian(A):
        return False
    M = [list(r) for r in A]
    idx = list(range(len(M)))
    while idx:
        k = next((i for i in idx if M[i][i]), None)
        if k is None:
            if strict:
                return False
            return all(not M[i][j] for i in idx for j in idx)
        p = M[k][k].re
        if p < 0 or (strict and p == 0):
            return False
        idx.remove(k)
        for i in idx:
            if M[i][k]:
                f = M[i][k] / p
                for j in idx:
                    if M[k][j]:
                        M[i][j] = M[i][j] - f * M[k][j]
    return True


def grank(A):
    M = [list(r) for r in A]
    n, m = len(M), len(M[0])
    rk = 0
    for c in range(m):
        p = next((r for r in range(rk, n) if M[r][c]), None)
        if p is None:
            continue
        M[rk], M[p] = M[p], M[rk]
        for r in range(n):
            if r != rk and M[r][c]:
                f = M[r][c] / M[rk][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[rk])]
        rk += 1
    return rk


def sparse(A):
    return [[(j, x) for j, x in enumerate(r) if x] for r in A]


def smv(S, v):
    out = []
    for row in S:
        s = G()
        for j, x in row:
            y = v[j]
            if y:
                s = s + x * y
        out.append(s)
    return out
