"""Independent verifier for certificates produced by certificate.py and algebraic.py.

Usage:  python verify_certificate.py certificate.json [instance.json]
It uses only the Python standard library and shares no code with the generator. It parses the file
strictly (duplicate keys, floating-point numbers, NaN and malformed rationals are rejected), checks the
format, version, dimensions and the SHA-256 digest of the instance, optionally compares the instance with
an independently supplied one, recomputes the coefficients with its own exact arithmetic (complex
rationals, or a totally real number field), and re-checks every claim: recurrence, squarefreeness, Sturm
counts in each interval, weight enclosures, sign changes, location bound, the finite list of exact terms
and the final zero set. Exit codes: 0 VALID, 1 REJECTED, 2 RESOURCE_LIMIT (inconclusive)."""
import hashlib
import json
import re
import sys
from contextvars import ContextVar
from math import isqrt, lcm
from itertools import product
from fractions import Fraction as F

RAT = re.compile(r"^-?[0-9]+(/[1-9][0-9]*)?$")
FORMAT = "QuantumMotif zero-set certificate"


class Reject(Exception):
    pass


class ResourceLimit(Exception):
    """Inconclusive verification, not a mathematical rejection."""


_budget = ContextVar("verification_budget", default=1000000)
_factor_work = ContextVar("factor_work", default=0)


def _charge(n=1):
    used = _factor_work.get() + n
    _factor_work.set(used)
    limit = _budget.get()
    if limit is not None and used > limit:
        raise ResourceLimit("irreducibility search budget exceeded")


def _decimal(s):
    # Parse arbitrarily long decimal strings without changing interpreter settings.
    negative = s.startswith("-")
    s = s.lstrip("-")
    value = 0
    for i in range(0, len(s), 9):
        chunk = s[i:i+9]
        value = value * 10 ** len(chunk) + int(chunk)
    return -value if negative else value


def rat(x):
    if not isinstance(x, str) or not RAT.fullmatch(x):
        raise Reject(f"invalid rational {x!r}")
    a, sep, b = x.partition("/")
    return F(_decimal(a), _decimal(b) if sep else 1)


def nat(x, lo=0):
    if not isinstance(x, int) or isinstance(x, bool) or x < lo:
        raise Reject(f"invalid integer {x!r}")
    return x


def _no_dupes(pairs):
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise Reject("duplicate key")
    return dict(pairs)


def _no_const(c):
    raise Reject(f"non-finite constant {c}")


def _no_float(x):
    raise Reject(f"floating-point number {x}")


def loads(text):
    return json.loads(text, object_pairs_hook=_no_dupes, parse_constant=_no_const, parse_float=_no_float, parse_int=_decimal)


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def cx(p):
    if not isinstance(p, list) or len(p) != 2:
        raise Reject("complex entry must be [re, im]")
    return (rat(p[0]), rat(p[1]))


def cmul(a, b):
    return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])


def cadd(a, b):
    return (a[0] + b[0], a[1] + b[1])


def seq(inst, N):
    H0 = [rat(e) for e in inst["H0"]]; z = rat(inst["z"])
    V = [[cx(x) for x in r] for r in inst["V"]]
    a = [cx(x) for x in inst["a"]]; b = [cx(x) for x in inst["b"]]
    R = [1 / (z - e) for e in H0]
    v = [(x[0] * r, x[1] * r) for x, r in zip(b, R)]
    out = []
    for _ in range(N + 1):
        s = (F(0), F(0))
        for x, y in zip(a, v):
            s = cadd(s, cmul((x[0], -x[1]), y))
        out.append(s)
        w = []
        for i in range(len(v)):
            t = (F(0), F(0))
            for j in range(len(v)):
                t = cadd(t, cmul(V[i][j], v[j]))
            w.append(t)
        v = [(t[0] * r, t[1] * r) for t, r in zip(w, R)]
    return out


def ev(p, x):
    s = F(0)
    for c in p:
        s = s * x + c
    return s


def strip(p):
    while len(p) > 1 and p[0] == 0:
        p = p[1:]
    return p


def rem(a, b):
    a = list(a)
    while len(a) >= len(b) and any(a):
        c = a[0] / b[0]
        for j in range(len(b)):
            a[j] -= c * b[j]
        a = a[1:]
    return strip(a) if a else [F(0)]


def gcd_deg(a, b):
    a, b = strip(a), strip(b)
    while any(b):
        a, b = b, rem(a, b)
    return len(a) - 1


def der(p):
    n = len(p) - 1
    return strip([c * (n - i) for i, c in enumerate(p[:-1])]) if n else [F(0)]


def sturm(p):
    ch = [p, der(p)]
    while len(ch[-1]) > 1 or ch[-1][0] != 0:
        r = rem(ch[-2], ch[-1])
        if not any(r):
            break
        ch.append([-x for x in r])
    return ch


def changes(ch, x):
    v = [ev(q, x) for q in ch]
    v = [t for t in v if t != 0]
    return sum(1 for s, t in zip(v, v[1:]) if (s > 0) != (t > 0))


def imul(a, b):
    ps = [a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1]]
    return (min(ps), max(ps))


def ieval(p, X):
    s = (F(0), F(0))
    for c in p:
        s = imul(s, X); s = (s[0] + c, s[1] + c)
    return s


def check_component(cp, s, Dord):
    if cp["kind"] == "zero":
        return all(x == 0 for x in s[: Dord])
    if cp["kind"] != "exp":
        raise Reject("unknown component kind")
    p = [rat(x) for x in cp["p"]]; h = [rat(x) for x in cp["h"]]; L = len(p) - 1
    nat(cp["L"]); nat(cp["sigma"])
    ok = p[0] == 1 and L == cp["L"]
    # recurrence on the first L + Dord terms implies it for all terms
    if L < 1 or L > Dord or len(s) < L + Dord:
        return False
    for m in range(Dord):
        ok &= sum(p[i] * s[m + L - i] for i in range(L + 1)) == 0
    ok &= gcd_deg(p, der(p)) == 0 and ev(p, F(0)) != 0
    plow = list(reversed(p))
    hlow = [sum((plow[l] * s[l - k - 1] for l in range(k + 1, L + 1)), F(0)) for k in range(L)]
    ok &= strip(list(reversed(hlow))) == strip(h)
    ok &= gcd_deg(p, h) == 0
    ch = sturm(p)
    iv = [(rat(a), rat(b)) for a, b in cp["intervals"]]
    if any(sg not in (1, -1) or isinstance(sg, bool) for sg in cp["signs"]):
        return False
    if not (len(iv) == L and len(cp["signs"]) == L and len(cp["weights"]) == L):
        return False
    ok &= all(l > 0 for l, _ in iv)
    ok &= all(changes(ch, l) - changes(ch, u) == 1 for l, u in iv)
    ok &= all(iv[i][0] > iv[i + 1][1] for i in range(L - 1))
    ws = []
    for (l, u), sg in zip(iv, cp["signs"]):
        hv, dv = ieval(h, (l, u)), ieval(der(p), (l, u))
        if not ((hv[0] > 0 or hv[1] < 0) and (dv[0] > 0 or dv[1] < 0)):
            return False
        w = imul(hv, (1 / dv[1], 1 / dv[0]))
        ok &= (w[0] > 0 and sg == 1) or (w[1] < 0 and sg == -1)
        ws.append(w)
    claimed = [(rat(a), rat(b)) for a, b in cp["weights"]]
    # the claimed weight enclosures must contain the recomputed ones and have the claimed signs
    ok &= all(cl[0] <= w[0] and w[1] <= cl[1] and ((cl[0] > 0) if sg == 1 else (cl[1] < 0))
              for cl, w, sg in zip(claimed, ws, cp["signs"]))
    sigma = sum(1 for x, y in zip(cp["signs"], cp["signs"][1:]) if x != y)
    ok &= sigma == cp["sigma"]
    if not ok:
        return False
    if sigma == 0:
        return ok and cp["zeros"] == []
    rho = iv[0][0] / iv[1][1]
    inf0 = ws[0][0] if ws[0][0] > 0 else -ws[0][1]
    A = sum(max(abs(w[0]), abs(w[1])) for w in ws[1:]) / inf0
    ok &= rho > 1 and rat(cp["A_up"]) >= A and rat(cp["rho_lo"]) <= rho
    ms = nat(cp["mstar"], -1)
    # every zero m satisfies rho^m <= A, hence m ln(rho) <= ln(A); with ln(A) <= min(A - 1, (7/10) k) for
    # A <= 2^k and ln(rho) >= (rho - 1)/rho, the claimed bound must be at least floor(l(A)/l'(rho))
    if A >= 1:
        k = (A.numerator // A.denominator + 1).bit_length()
        lnA = min(A - 1, F(7, 10) * k)
        q = lnA / ((rho - 1) / rho)
        ok &= ms >= q.numerator // q.denominator
    up = nat(cp["checked_upto"], -1)
    if not isinstance(cp["zeros"], list) or any(nat(m) is None for m in cp["zeros"]):
        return False
    zs = [m for m in range(up + 1) if s[m] == 0]
    ok &= zs == cp["zeros"] and (up >= ms or len(zs) == sigma)
    return ok


def _verify_claims(cert, expected_instance=None):
    """Check mathematical claims; ResourceLimit propagates to the status API."""
    try:
        if not isinstance(cert, dict):
            return False
        if cert.get("format") != FORMAT or cert.get("version") != 2:
            return False
        if cert.get("instance_sha256") != digest(cert["instance"]):
            return False
        if expected_instance is not None and digest(expected_instance) != digest(cert["instance"]):
            return False
        if cert.get("kind") == "rational":
            return _verify(cert)
        if cert.get("kind") == "algebraic":
            return _verify_alg(cert)
        return False
    except (Reject, KeyError, ValueError, ZeroDivisionError, AssertionError, TypeError, IndexError, AttributeError,
            StopIteration):
        return False


def verify_status(cert, expected_instance=None, *, budget=1000000):
    """VALID, REJECTED or RESOURCE_LIMIT; budget=None removes the explicit work limit."""
    if budget is not None and (type(budget) is not int or budget < 0):
        raise ValueError("budget must be a nonnegative integer or None")
    token = _budget.set(budget)
    work = _factor_work.set(0)
    try:
        return "VALID" if _verify_claims(cert, expected_instance) else "REJECTED"
    except (ResourceLimit, MemoryError, RecursionError, OverflowError):
        return "RESOURCE_LIMIT"
    finally:
        _factor_work.reset(work)
        _budget.reset(token)


def verify(cert, expected_instance=None, *, budget=1000000):
    """Compatibility API: only VALID returns True; use verify_status to distinguish limits."""
    return verify_status(cert, expected_instance, budget=budget) == "VALID"


def verify_text_status(text, expected_instance=None, *, budget=1000000):
    try:
        cert = loads(text)
    except (Reject, ValueError):
        return "REJECTED"
    except (MemoryError, RecursionError, OverflowError):
        return "RESOURCE_LIMIT"
    return verify_status(cert, expected_instance, budget=budget)


def verify_text(text, expected_instance=None, *, budget=1000000):
    return verify_text_status(text, expected_instance, budget=budget) == "VALID"


def _check_dims(inst):
    D = len(inst["H0"])
    if D < 1 or len(inst["V"]) != D or any(not isinstance(r, list) or len(r) != D for r in inst["V"]):
        raise Reject("V must be D x D")
    if len(inst["a"]) != D or len(inst["b"]) != D:
        raise Reject("probe length differs from D")
    return D


def _verify(cert):
    inst = cert["instance"]
    if set(inst.keys()) != {"H0", "z", "V", "a", "b"}:
        return False
    D = _check_dims(inst)
    Dord = 2 * D
    exc = cert["exceptional_orders"]
    if not isinstance(exc, list):
        return False
    n0 = len(exc)
    if exc != list(range(n0)) or len(cert["exceptional_values"]) != n0 or n0 > 2:
        return False
    if not isinstance(cert["classes"], dict) or sorted(cert["classes"].keys()) != ["0", "1"]:
        return False
    need = 12 + 4 * Dord
    for r, cl in cert["classes"].items():
        if nat(cl["start"]) != n0 + ((int(r) - n0) % 2):
            return False
        if not isinstance(cl["components"], dict) or sorted(cl["components"].keys()) != ["im", "re"]:
            return False
        for cp in cl["components"].values():
            if not isinstance(cp, dict):
                return False
            up = cp.get("checked_upto", 0)
            nat(up, -1)
            if _budget.get() is not None and up > _budget.get():
                raise ResourceLimit("coefficient scan budget exceeded")
            need = max(need, cl["start"] + 2 * (max(up, 0) + 2 * Dord + 4))
    # the regime must be one in which Theorem 3.1 or Theorem 4.8 applies; n0 is then forced
    H0 = [rat(e) for e in inst["H0"]]; z = rat(inst["z"])
    definite = all(e < z for e in H0) or all(e > z for e in H0)
    V = [[cx(x) for x in r] for r in inst["V"]]
    if not _hermitian(V) or z in H0:
        return False
    if not definite and not _semidefinite(V):
        return False
    if n0 != (1 if definite else 2):
        return False
    if cert.get("regime") != ("definite" if definite else "semidefinite coupling"):
        return False
    c = seq(inst, need)
    ok = all(cx(v) == c[n] for n, v in zip(exc, cert["exceptional_values"]))
    zero_set = [n for n in exc if c[n] == (0, 0)]
    for r in ("0", "1"):
        cl = cert["classes"][r]
        st = cl["start"]
        comp_zeros = {}
        for part, cp in cl["components"].items():
            k = 0 if part == "re" else 1
            s_ = [c[n][k] for n in range(st, need + 1, 2)]
            if not check_component(cp, s_, Dord):
                return False
            comp_zeros[part] = "all" if cp["kind"] == "zero" else set(cp["zeros"])
        zr, zi = comp_zeros["re"], comp_zeros["im"]
        if zr == "all" and zi == "all":
            cls = "all"
        elif zr == "all":
            cls = sorted(zi)
        elif zi == "all":
            cls = sorted(zr)
        else:
            cls = sorted(zr & zi)
        if cl["zeros_m"] != cls:
            return False
        if cls == "all":
            zero_set.append(f"all n >= {st} with n = {r} mod 2")
        else:
            zero_set += [st + 2 * m for m in cls]
    return ok and zero_set == cert["zero_set"]


def _hermitian(V):
    return all(V[i][j] == (V[j][i][0], -V[j][i][1])
               for i in range(len(V)) for j in range(len(V)))


def _semidefinite(V):
    """Positive or negative semidefinite, by exact Hermitian elimination."""
    return _hermitian(V) and (_psd(V) or _psd([[(-a, -b) for a, b in r] for r in V]))


def _psd(V):
    A = [list(r) for r in V]
    n = len(A)
    alive = list(range(n))
    while alive:
        k = alive[0]
        p = A[k][k][0]
        if p < 0:
            return False
        if p == 0:
            if any(A[k][j] != (0, 0) for j in alive):
                return False
            alive = alive[1:]
            continue
        for i in alive[1:]:
            f = (A[i][k][0] / p, A[i][k][1] / p)
            for j in alive[1:]:
                t = cmul(f, A[k][j])
                A[i][j] = (A[i][j][0] - t[0], A[i][j][1] - t[1])
        alive = alive[1:]
    return True

# ------------------------------------------------------------------ totally real number fields


def _fred(mu_low, e, p):
    p = list(p) + [F(0)] * max(0, e - len(p))
    for k in range(len(p) - 1, e - 1, -1):
        c = p[k]
        if c:
            for i in range(e + 1):
                p[k - e + i] -= c * mu_low[i]
    return p[:e]


def _fmul(mu_low, e, a, b):
    out = [F(0)] * (2 * e - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                out[i + j] += x * y
    return _fred(mu_low, e, out)


def _fmat(mu_low, e, a):
    cols = []
    for k in range(e):
        bk = [F(0)] * e
        bk[k] = F(1)
        cols.append(_fmul(mu_low, e, a, bk))
    return [[cols[c][r] for c in range(e)] for r in range(e)]


def _det(M):
    M = [list(r) for r in M]
    n = len(M)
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
            f = M[r][c] / M[c][c]
            if f:
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return d


def _finv(mu_low, e, a):
    M = _fmat(mu_low, e, a)
    A = [M[i] + [F(int(i == 0))] for i in range(e)]
    for c in range(e):
        p = next(r for r in range(c, e) if A[r][c] != 0)
        A[c], A[p] = A[p], A[c]
        pv = A[c][c]
        A[c] = [x / pv for x in A[c]]
        for r in range(e):
            if r != c and A[r][c] != 0:
                f = A[r][c]
                A[r] = [x - f * y for x, y in zip(A[r], A[c])]
    return [A[i][e] for i in range(e)]


def _alg_seq(inst, N):
    mu = [rat(c) for c in inst["minpoly"]]
    if mu[0] != 1:
        raise Reject("minimal polynomial must be monic")
    e = len(mu) - 1
    mu_low = list(reversed(mu))

    def el(v):
        if not isinstance(v, list) or len(v) != e:
            raise Reject("field element must have e coordinates")
        return [rat(c) for c in v]
    E = [el(v) for v in inst["H0"]]; z = el(inst["z"])
    V = [[el(x) for x in r] for r in inst["V"]]
    a = [el(v) for v in inst["a"]]; b = [el(v) for v in inst["b"]]
    R = [_finv(mu_low, e, [x - y for x, y in zip(z, Ei)]) for Ei in E]
    v = [_fmul(mu_low, e, x, r) for x, r in zip(b, R)]
    out = []
    for _ in range(N + 1):
        s = [F(0)] * e
        for x, y in zip(a, v):
            s = [p + q for p, q in zip(s, _fmul(mu_low, e, x, y))]
        out.append(s)
        w = []
        for i in range(len(v)):
            t = [F(0)] * e
            for j in range(len(v)):
                t = [p + q for p, q in zip(t, _fmul(mu_low, e, V[i][j], v[j]))]
            w.append(t)
        v = [_fmul(mu_low, e, x, r) for x, r in zip(w, R)]
    return mu, e, mu_low, out


def _divisors(value):
    """All signed divisors; finite trial division, charged to the explicit work budget."""
    value = abs(value)
    out = []
    for d in range(1, isqrt(value) + 1):
        _charge()
        if value % d == 0:
            out.extend((d, -d))
            if d*d != value:
                out.extend((value//d, -value//d))
    return out


def _interpolate(xs, ys):
    """Newton interpolation, converted to descending monomial coefficients."""
    dd = [F(y) for y in ys]
    for j in range(1, len(xs)):
        for i in range(len(xs)-1, j-1, -1):
            dd[i] = (dd[i] - dd[i-1]) / (xs[i]-xs[i-j])
    p = [dd[-1]]
    for i in range(len(xs)-2, -1, -1):
        q = [F(0)]*(len(p)+1)
        for j, c in enumerate(p):
            q[j] += c
            q[j+1] -= xs[i]*c
        q[-1] += dd[i]
        p = q
    return strip(p)


def _irreducible(mu):
    """Exact over Q: scale to a monic Z polynomial, then Kronecker's finite factor search.

    For degree 2 use the discriminant. For degree >=3 every reducible monic
    integer polynomial has a monic integer factor of degree <= n//2 (Gauss's lemma).
    Its values at k+1 distinct integer points divide the corresponding nonzero
    values of the polynomial. Exhaustive interpolation therefore finds every factor.
    This fallback is not claimed to be polynomial time.
    """
    n = len(mu)-1
    if n < 1 or mu[0] != 1:
        return False
    if n == 1:
        return True
    if n == 2:
        d = mu[1]**2 - 4*mu[2]
        return d < 0 or not (isqrt(d.numerator)**2 == d.numerator and isqrt(d.denominator)**2 == d.denominator)
    scale = lcm(*(c.denominator for c in mu))
    f = [F(c * scale**i) for i,c in enumerate(mu)]  # scale^n mu(x/scale)
    if f[-1] == 0:
        return False
    # Select small evaluations to reduce divisor enumeration cost.
    candidates = []
    for x in range(-n, n+1):
        y = ev(f, x)
        if y == 0:
            return False
        candidates.append((abs(y), x, int(y)))
    candidates.sort()
    for k in range(1, n//2+1):
        pts = candidates[:k+1]
        xs = [x for _,x,_ in pts]
        choices = [_divisors(y) for _,_,y in pts]
        for ys in product(*choices):
            _charge()
            g = _interpolate(xs, ys)
            if len(g) == k+1 and g[0] == 1 and all(c.denominator == 1 for c in g) and not any(rem(f,g)):
                return False
    return True


def _totally_definite(inst, mu, e):
    """every root of mu is real and simple, and for each root all conjugates of z - E_i share a sign"""
    if mu[0] != 1 or gcd_deg(mu, der(mu)) != 0:
        return False
    ch = sturm(mu)
    B = 1 + max(abs(c) for c in mu[1:])
    if changes(ch, -B) - changes(ch, B) != e or not _irreducible(mu):
        return False
    todo, iv = [(-B, B)], []
    while todo:
        l, u = todo.pop()
        k = changes(ch, l) - changes(ch, u)
        if k == 1:
            iv.append((l, u))
        elif k > 1:
            m = (l + u) / 2
            todo += [(l, m), (m, u)]
    z = [rat(c) for c in inst["z"]]
    for l, u in iv:
        signs = set()
        for Ei in inst["H0"]:
            g = strip(list(reversed([x - rat(y) for x, y in zip(z, Ei)])))
            if all(c == 0 for c in g):
                return False
            lo, hi = l, u
            while True:
                val = ieval(g, (lo, hi))
                if val[0] > 0 or val[1] < 0:
                    signs.add(1 if val[0] > 0 else -1)
                    break
                m = (lo + hi) / 2
                if changes(ch, lo) - changes(ch, m) == 1:
                    hi = m
                else:
                    lo = m
        if len(signs) != 1:
            return False
    return True


def _embeddings_ok(emb, mu, e):
    """the claimed intervals isolate the e real roots of mu: one root each, pairwise disjoint"""
    if not isinstance(emb, list) or len(emb) != e:
        return False
    ch = sturm(mu)
    iv = sorted((rat(l), rat(u)) for l, u in emb)
    return all(changes(ch, l) - changes(ch, u) == 1 for l, u in iv) and all(iv[i][1] <= iv[i + 1][0] for i in range(e - 1))


def _verify_alg(cert):
    inst = cert["instance"]
    if set(inst.keys()) != {"minpoly", "H0", "z", "V", "a", "b"}:
        return False
    D = _check_dims(inst)
    for i in range(D):
        for j in range(D):
            if [rat(x) for x in inst["V"][i][j]] != [rat(x) for x in inst["V"][j][i]]:
                return False
    mu = [rat(c) for c in inst["minpoly"]]
    e = len(mu) - 1
    if e < 1 or any(not isinstance(x, list) or len(x) != e for x in [inst["z"], *inst["H0"], *inst["a"], *inst["b"], *(x for r in inst["V"] for x in r)]):
        return False
    if not _totally_definite(inst, mu, e):
        return False
    Dord = D ** e
    if cert.get("regime") != "totally definite" or not _embeddings_ok(cert.get("embeddings"), mu, e):
        return False
    if cert["exceptional_orders"] != [0] or len(cert["exceptional_values"]) != 1:
        return False
    if not isinstance(cert["classes"], dict) or sorted(cert["classes"].keys()) != ["0", "1"]:
        return False
    need = 12 + 4 * Dord
    for r, cl in cert["classes"].items():
        if nat(cl["start"]) != 1 + ((int(r) - 1) % 2):
            return False
        if not isinstance(cl["components"], dict) or sorted(cl["components"].keys()) != ["norm"]:
            return False
        up = cl["components"]["norm"].get("checked_upto", 0)
        nat(up, -1)
        if _budget.get() is not None and up > _budget.get():
            raise ResourceLimit("coefficient scan budget exceeded")
        need = max(need, cl["start"] + 2 * (max(up, 0) + 2 * Dord + 4))
    mu, e, mu_low, c = _alg_seq(inst, need)
    ok = [rat(x) for x in cert["exceptional_values"][0]] == c[0]
    zero_set = [0] if all(x == 0 for x in c[0]) else []
    for r in ("0", "1"):
        cl = cert["classes"][r]
        st = cl["start"]
        cp = cl["components"]["norm"]
        s_ = [_det(_fmat(mu_low, e, c[n])) for n in range(st, need + 1, 2)]
        if not check_component(cp, s_, Dord):
            return False
        cls = "all" if cp["kind"] == "zero" else sorted(set(cp["zeros"]))
        if cl["zeros_m"] != cls:
            return False
        if cls == "all":
            zero_set.append(f"all n >= {st} with n = {r} mod 2")
        else:
            zero_set += [st + 2 * m for m in cls]
    return ok and zero_set == cert["zero_set"]


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate")
    parser.add_argument("instance", nargs="?")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--budget", type=int, default=1000000)
    group.add_argument("--unlimited", action="store_true")
    args = parser.parse_args()
    if args.budget < 0:
        parser.error("--budget must be nonnegative")
    try:
        with open(args.certificate, encoding="utf-8") as f:
            text = f.read()
        expected = None
        if args.instance:
            with open(args.instance, encoding="utf-8") as f:
                expected = loads(f.read())
        status = verify_text_status(text, expected, budget=None if args.unlimited else args.budget)
    except (OSError, ValueError, Reject):
        status = "REJECTED"
    except (MemoryError, RecursionError, OverflowError):
        status = "RESOURCE_LIMIT"
    print("CERTIFICATE " + status)
    sys.exit({"VALID": 0, "REJECTED": 1, "RESOURCE_LIMIT": 2}[status])
