"""Certificates for real algebraic data in a totally real number field (Proposition 8.1).

Input: K = Q(alpha) given by a monic irreducible minimal polynomial mu of degree e with e real roots; levels
E_i, energy z, symmetric V and probes a, b with entries in K, written as coordinate vectors in the basis
1, alpha, ..., alpha^(e-1). Applicability: every real embedding tau gives a definite resolvent, that is,
for each tau the numbers tau(z - E_i) have one common sign ("totally definite" data).

Then each tau(c_n) is a sum of real exponentials, the norm N(c_n) = prod_tau tau(c_n) is a rational recurrence
of order at most D^e with real characteristic roots, and N(c_n) = 0 exactly when c_n = 0. The certificate
of Theorem 3.1(f) is produced for the parity classes of N(c_n) with the routine component() of
certificate.py. No floating-point number is used."""
import hashlib
import json
from fractions import Fraction as Fr
from .certificate import component, sturm_chain, count_roots, ipeval, pgcd, pder, pstrip

# ------------------------------------------------------------------ field arithmetic (coordinates low to high)


class Field:
    def __init__(self, mu_high):
        self.mu = [Fr(c) for c in mu_high]          # monic, high degree first
        if len(self.mu) < 2 or self.mu[0] != 1:
            raise ValueError("minimal polynomial must be monic and nonconstant")
        # Independent of the standalone verifier: exact factorisation over QQ.
        import sympy as sp
        t = sp.Symbol("t")
        if not sp.Poly.from_list(self.mu, t, domain=sp.QQ).is_irreducible:
            raise ValueError("minimal polynomial must be irreducible over Q")
        self.e = len(self.mu) - 1

    def red(self, p):                                # p low-to-high, reduce modulo mu
        p = list(p) + [Fr(0)] * max(0, self.e - len(p))
        mu_low = list(reversed(self.mu))
        for k in range(len(p) - 1, self.e - 1, -1):
            c = p[k]
            if c:
                for i in range(self.e + 1):
                    p[k - self.e + i] -= c * mu_low[i]
        return p[: self.e]

    def mul(self, a, b):
        out = [Fr(0)] * (len(a) + len(b) - 1)
        for i, x in enumerate(a):
            if x:
                for j, y in enumerate(b):
                    out[i + j] += x * y
        return self.red(out)

    def add(self, a, b):
        return [x + y for x, y in zip(a, b)]

    def sub(self, a, b):
        return [x - y for x, y in zip(a, b)]

    def mulmat(self, a):
        """matrix of multiplication by a in the basis 1, alpha, ..., (columns = images of basis vectors)"""
        cols = []
        for k in range(self.e):
            bk = [Fr(0)] * self.e
            bk[k] = Fr(1)
            cols.append(self.mul(a, bk))
        return [[cols[c][r] for c in range(self.e)] for r in range(self.e)]

    def inv(self, a):
        M = self.mulmat(a)
        n = self.e
        A = [M[i] + [Fr(int(i == 0))] for i in range(n)]
        for c in range(n):
            p = next(r for r in range(c, n) if A[r][c] != 0)
            A[c], A[p] = A[p], A[c]
            pv = A[c][c]
            A[c] = [x / pv for x in A[c]]
            for r in range(n):
                if r != c and A[r][c] != 0:
                    f = A[r][c]
                    A[r] = [x - f * y for x, y in zip(A[r], A[c])]
        return [A[i][n] for i in range(n)]

    def norm(self, a):
        M = [list(r) for r in self.mulmat(a)]
        n = self.e
        det = Fr(1)
        for c in range(n):
            p = next((r for r in range(c, n) if M[r][c] != 0), None)
            if p is None:
                return Fr(0)
            if p != c:
                M[c], M[p] = M[p], M[c]
                det = -det
            det *= M[c][c]
            for r in range(c + 1, n):
                f = M[r][c] / M[c][c]
                if f:
                    M[r] = [x - f * y for x, y in zip(M[r], M[c])]
        return det

    def is_zero(self, a):
        return all(x == 0 for x in a)

    def real_roots(self):
        """isolating intervals of the e real roots of mu (asserts total reality and squarefreeness)"""
        ch = sturm_chain(self.mu)
        assert len(pgcd(self.mu, pder(self.mu))) == 1, "minimal polynomial not squarefree"
        B = 1 + max(abs(c) for c in self.mu[1:])
        assert count_roots(ch, -B, B) == self.e, "field is not totally real"
        todo, iv = [(-B, B)], []
        while todo:
            l, u = todo.pop()
            k = count_roots(ch, l, u)
            if k == 0:
                continue
            if k == 1:
                iv.append((l, u))
                continue
            m = (l + u) / 2
            todo += [(l, m), (m, u)]
        return sorted(iv), ch

    def sign_at(self, a, I, ch):
        """sign of the conjugate of a at the root of mu isolated in (l, u] (a nonzero)"""
        if self.is_zero(a):
            raise ValueError("energy equals a level")
        l, u = I
        poly_high = pstrip(list(reversed(a)))
        while True:
            v = ipeval(poly_high, (l, u))
            if v[0] > 0:
                return 1
            if v[1] < 0:
                return -1
            m = (l + u) / 2
            if count_roots(ch, l, m) == 1:
                u = m
            else:
                l = m


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def sha(obj):
    return hashlib.sha256(canonical(obj).encode()).hexdigest()


def coefficients(inst, N):
    K = Field(inst["minpoly"])
    E = [[Fr(c) for c in v] for v in inst["H0"]]
    z = [Fr(c) for c in inst["z"]]
    V = [[[Fr(c) for c in x] for x in r] for r in inst["V"]]
    a = [[Fr(c) for c in v] for v in inst["a"]]
    b = [[Fr(c) for c in v] for v in inst["b"]]
    R = [K.inv(K.sub(z, e)) for e in E]
    v = [K.mul(x, r) for x, r in zip(b, R)]
    out = []
    zero = [Fr(0)] * K.e
    for _ in range(N + 1):
        s = list(zero)
        for x, y in zip(a, v):
            s = K.add(s, K.mul(x, y))
        out.append(s)
        w = []
        for i in range(len(v)):
            t = list(zero)
            for j in range(len(v)):
                if any(V[i][j]) and any(v[j]):
                    t = K.add(t, K.mul(V[i][j], v[j]))
            w.append(t)
        v = [K.mul(x, r) for x, r in zip(w, R)]
    return K, out


def totally_definite(inst):
    K = Field(inst["minpoly"])
    D = len(inst["H0"])
    if D < 1 or len(inst["V"]) != D or any(len(r) != D for r in inst["V"]) or len(inst["a"]) != D or len(inst["b"]) != D:
        raise ValueError("inconsistent dimensions")
    if any(len(x) != K.e for x in [inst["z"], *inst["H0"], *inst["a"], *inst["b"], *(x for r in inst["V"] for x in r)]):
        raise ValueError("wrong field-coordinate length")
    roots, ch = K.real_roots()
    z = [Fr(c) for c in inst["z"]]
    signs = []
    for I in roots:
        ss = {K.sign_at(K.sub(z, [Fr(c) for c in e]), I, ch) for e in inst["H0"]}
        if len(ss) != 1:
            return False, roots
        signs.append(ss.pop())
    return True, roots


def certify_algebraic(inst):
    ok, roots = totally_definite(inst)
    if not ok:
        raise ValueError("not covered: some real embedding gives an indefinite resolvent")
    sym = all([Fr(x) for x in inst["V"][i][j]] == [Fr(x) for x in inst["V"][j][i]] for i in range(len(inst["V"])) for j in range(len(inst["V"])))
    if not sym:
        raise ValueError("V is not symmetric")
    D = len(inst["H0"])
    e = len(inst["minpoly"]) - 1
    Dord = D ** e
    cache = {}
    K = Field(inst["minpoly"])

    def c(n):
        if n not in cache:
            _, vals = coefficients(inst, max(n, max(cache) if cache else 0) + 8)
            for i, v in enumerate(vals):
                cache[i] = v
        return cache[n]
    out = dict(format="QuantumMotif zero-set certificate", version=2, kind="algebraic",
               instance=inst, instance_sha256=sha(inst), regime="totally definite",
               embeddings=[[str(l), str(u)] for l, u in roots],
               exceptional_orders=[0], exceptional_values=[[str(x) for x in c(0)]], classes={})
    zero_set = [0] if K.is_zero(c(0)) else []
    for r in (0, 1):
        start = 1 + ((r - 1) % 2)
        f = (lambda m, start=start: K.norm(c(start + 2 * m)))
        cp = component(f, Dord)
        out["classes"][str(r)] = dict(start=start, components=dict(norm=cp),
                                      zeros_m=("all" if cp["kind"] == "zero" else list(cp["zeros"])))
        if cp["kind"] == "zero":
            zero_set.append(f"all n >= {start} with n = {r} mod 2")
        else:
            zero_set += [start + 2 * m for m in cp["zeros"]]
    out["zero_set"] = zero_set
    return out
