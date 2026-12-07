"""Certified zero-set computation for one coupling at real energy (Theorem 3.1(f) and Theorem 4.8(d)).

Implementation domain: rational z and rational levels; couplings V and probes a, b with entries in Q or
Q(i) (V Hermitian). The theorems themselves hold for algebraic data; general algebraic input is not
implemented. Applicable instances: definite regime (any Hermitian V), or semidefinite V (any real z).

No floating-point number is used: roots are isolated by Sturm sequences on rational intervals, refined
adaptively by exact bisection; weights are enclosed by exact rational interval arithmetic; the location
bound is an exact integer obtained by comparing rational powers. The output is a JSON-serialisable
certificate that is checked by verify_certificate.py, which shares no code with this module."""
import sys as _sys
from fractions import Fraction as Fr
_sys.set_int_max_str_digits(0)
from exact_arithmetic.gauss import G, gm, hermitian_psd, is_hermitian

# ------------------------------------------------------------ polynomials over Q (lists, high degree first)


def pstrip(p):
    i = 0
    while i < len(p) - 1 and p[i] == 0:
        i += 1
    return p[i:]


def pdiv(a, b):
    a = pstrip(list(a)); b = pstrip(list(b))
    if len(a) < len(b):
        return [Fr(0)], a
    q = [Fr(0)] * (len(a) - len(b) + 1)
    r = list(a)
    for i in range(len(q)):
        c = r[i] / b[0]
        q[i] = c
        for j in range(len(b)):
            r[i + j] -= c * b[j]
    return q, pstrip(r[len(q):]) if len(r) > len(q) else [Fr(0)]


def pgcd(a, b):
    a, b = pstrip(a), pstrip(b)
    while not (len(b) == 1 and b[0] == 0):
        _, r = pdiv(a, b)
        a, b = b, r
    return [x / a[0] for x in a]


def pder(p):
    n = len(p) - 1
    return pstrip([c * (n - i) for i, c in enumerate(p[:-1])]) if n > 0 else [Fr(0)]


def peval(p, x):
    s = Fr(0)
    for c in p:
        s = s * x + c
    return s


def sturm_chain(p):
    ch = [p, pder(p)]
    while not (len(ch[-1]) == 1 and ch[-1][0] == 0):
        _, r = pdiv(ch[-2], ch[-1])
        if len(r) == 1 and r[0] == 0:
            break
        ch.append([-x for x in r])
    return ch


def var_at(ch, x):
    vals = [peval(q, x) for q in ch]
    vals = [v for v in vals if v != 0]
    return sum(1 for u, v in zip(vals, vals[1:]) if (u > 0) != (v > 0))


def count_roots(ch, l, u):
    """number of distinct real roots in (l, u]"""
    return var_at(ch, l) - var_at(ch, u)


# ------------------------------------------------------------ interval arithmetic with rational endpoints

def imul(a, b):
    ps = [a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1]]
    return (min(ps), max(ps))


def iadd(a, b):
    return (a[0] + b[0], a[1] + b[1])


def ipeval(p, X):
    s = (Fr(0), Fr(0))
    for c in p:
        s = iadd(imul(s, X), (c, c))
    return s


def idiv(a, b):
    assert b[0] > 0 or b[1] < 0
    return imul(a, (1 / b[1], 1 / b[0]) if b[0] > 0 else (1 / b[1], 1 / b[0]))


def iabs_sup(a):
    return max(abs(a[0]), abs(a[1]))


def iabs_inf(a):
    if a[0] > 0:
        return a[0]
    if a[1] < 0:
        return -a[1]
    return Fr(0)


# ------------------------------------------------------------ sequences

def berlekamp_massey(s):
    C, B = [Fr(1)], [Fr(1)]
    L, m, b = 0, 1, Fr(1)
    for n in range(len(s)):
        d = s[n] + sum(C[i] * s[n - i] for i in range(1, L + 1))
        if d == 0:
            m += 1; continue
        coef = d / b
        T = list(C)
        C = C + [Fr(0)] * max(0, len(B) + m - len(C))
        for i, bi in enumerate(B):
            C[i + m] -= coef * bi
        if 2 * L <= n:
            L, B, b, m = n + 1 - L, T, d, 1
        else:
            m += 1
    C = (C + [Fr(0)] * (L + 1))[: L + 1]
    return C, L                      # char poly t^L + C1 t^(L-1) + ... + C_L


def coefficients(inst, N):
    """c_0..c_N for c_n = a^H R0 (V R0)^n b, exact over Q(i)."""
    H0, V, z, a, b = inst["H0"], gm(inst["V"]), Fr(inst["z"]), [G.of(x) for x in inst["a"]], [G.of(x) for x in inst["b"]]
    R = [Fr(1) / (z - Fr(e)) for e in H0]
    v = [G.of(x) * r for x, r in zip(b, R)]
    out = []
    for _ in range(N + 1):
        out.append(sum((x.conj() * y for x, y in zip(a, v)), G()))
        w = [sum((V[i][j] * v[j] for j in range(len(v)) if V[i][j] and v[j]), G()) for i in range(len(v))]
        v = [x * r for x, r in zip(w, R)]
    return out


def classify(inst):
    H0, z = [Fr(e) for e in inst["H0"]], Fr(inst["z"])
    V = gm(inst["V"])
    D = len(H0)
    if D < 1 or len(V) != D or any(len(r) != D for r in V) or len(inst["a"]) != D or len(inst["b"]) != D or z in H0:
        raise ValueError("invalid dimensions or energy equals a level")
    if not is_hermitian(V):
        raise ValueError("V is not Hermitian")
    if all(e < z for e in H0) or all(e > z for e in H0):
        return "definite", 1
    if hermitian_psd(V) or hermitian_psd([[-x for x in r] for r in V]):
        return "semidefinite coupling", 2
    raise ValueError("not covered: indefinite resolvent and indefinite coupling (Skolem-equivalent case)")


# ------------------------------------------------------------ component certificate

def ln_upper(A):
    """rational upper bound for ln A, A >= 1: min(A - 1, (7/10) * k) with A <= 2^k (ln 2 < 7/10)"""
    k = (A.numerator // A.denominator + 1).bit_length()
    return min(A - 1, Fr(7, 10) * k)


def ln_lower(rho):
    """rational lower bound for ln rho, rho > 1: ln(1 + x) >= x / (1 + x)"""
    x = rho - 1
    return x / (1 + x)


def location_bound(rho, A):
    """largest m that can satisfy rho^m <= A (rigorous, no floating point); -1 if none"""
    if A < 1:
        return -1
    q = ln_upper(A) / ln_lower(rho)
    return q.numerator // q.denominator


def component(seq_fn, D2):
    """Certificate for one rational sequence s_m = seq_fn(m) known to satisfy a linear recurrence of
    order <= D2 with real positive simple roots (guaranteed by the theorem, checked here)."""
    s = [seq_fn(m) for m in range(2 * D2)]
    C, L = berlekamp_massey(s)
    if L == 0:
        return dict(kind="zero", L=0, zeros="all")
    p = [Fr(c) for c in C]
    dp = pder(p)
    assert len(pgcd(p, dp)) == 1, "not squarefree"
    ch = sturm_chain(p)
    cauchy = 1 + max(abs(c) for c in p[1:])
    assert count_roots(ch, Fr(0), cauchy) == L and peval(p, Fr(0)) != 0, "roots not all positive"
    # h(t) = sum_k t^k sum_{l=k+1}^{L} p_l s_{l-k-1} with p written low-to-high p_0..p_L (p_L = 1)
    plow = list(reversed(p))
    hlow = [sum((plow[l] * s[l - k - 1] for l in range(k + 1, L + 1)), Fr(0)) for k in range(L)]
    h = pstrip(list(reversed(hlow)))
    assert len(pgcd(p, h)) == 1, "a weight vanishes"
    # isolate
    todo, iv = [(Fr(0), cauchy)], []
    while todo:
        l, u = todo.pop()
        k = count_roots(ch, l, u)
        if k == 0:
            continue
        if k == 1:
            iv.append([l, u]); continue
        mid = (l + u) / 2
        todo += [(l, mid), (mid, u)]
    iv.sort(key=lambda t: -t[0])

    def refine(I):
        mid = (I[0] + I[1]) / 2
        return [mid, I[1]] if count_roots(ch, mid, I[1]) == 1 else [I[0], mid]

    def weights_ok(iv):
        ws = []
        for I in iv:
            X = (I[0], I[1])
            hv, dv = ipeval(h, X), ipeval(dp, X)
            if not (hv[0] > 0 or hv[1] < 0) or not (dv[0] > 0 or dv[1] < 0):
                return None
            ws.append(idiv(hv, dv))
        return ws
    while True:
        ws = weights_ok(iv)
        sep = all(iv[i][0] > iv[i + 1][1] for i in range(len(iv) - 1))
        if ws is not None and sep and iv[-1][0] > 0:
            break
        iv = [refine(I) for I in iv]
    signs = [1 if w[0] > 0 else -1 for w in ws]
    sigma = sum(1 for x, y in zip(signs, signs[1:]) if x != y)
    cert = dict(kind="exp", L=L, p=[str(c) for c in p], h=[str(c) for c in h],
                intervals=[[str(I[0]), str(I[1])] for I in iv],
                weights=[[str(w[0]), str(w[1])] for w in ws], signs=signs, sigma=sigma)
    if sigma == 0:
        cert.update(zeros=[], mstar=-1, method="Laguerre: all weights of one sign")
        return cert
    def mstar_of(iv, ws):
        rho = iv[0][0] / iv[1][1]
        A = sum(iabs_sup(w) for w in ws[1:]) / iabs_inf(ws[0])
        return rho, A, location_bound(rho, A)
    rho, A, mstar = mstar_of(iv, ws)
    for _ in range(80):                       # adaptive refinement while the bound keeps improving
        iv2 = [refine(I) for I in iv]; ws2 = weights_ok(iv2)
        rho2, A2, m2 = mstar_of(iv2, ws2)
        if m2 >= mstar:
            if mstar <= 64:
                break
        # Preserve a matching enclosure and bound; never combine unrelated iterations.
        if m2 <= mstar:
            iv, ws, rho, A, mstar = iv2, ws2, rho2, A2, m2
        if mstar <= 0:
            break
    zeros = []
    m = 0
    while m <= mstar and len(zeros) < sigma:
        if seq_fn(m) == 0:
            zeros.append(m)
        m += 1
    cert.update(intervals=[[str(I[0]), str(I[1])] for I in iv], weights=[[str(w[0]), str(w[1])] for w in ws],
                rho_lo=str(rho), A_up=str(A), mstar=mstar, zeros=zeros, checked_upto=m - 1,
                method="location bound with early stop after sigma zeros")
    return cert


def certify(inst):
    regime, n0 = classify(inst)
    D = len(inst["H0"])
    D2 = 2 * D
    cache = {}

    def c(n):
        if n not in cache:
            vals = coefficients(inst, max(n, max(cache) if cache else 0) + 8)
            for i, v in enumerate(vals):
                cache[i] = v
        return cache[n]
    exceptional = list(range(n0))
    import hashlib, json
    ser = _ser(inst)
    digest = hashlib.sha256(json.dumps(ser, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    out = dict(format="QuantumMotif zero-set certificate", version=2, kind="rational", instance=ser,
               instance_sha256=digest, regime=regime, exceptional_orders=exceptional,
               exceptional_values=[c(n).tostr() for n in exceptional], classes={})
    zero_set = [n for n in exceptional if c(n) == 0]
    for r in (0, 1):
        start = n0 + ((r - n0) % 2)
        comps = {}
        for part in ("re", "im"):
            f = (lambda m, part=part: getattr(c(start + 2 * m), part))
            comps[part] = component(f, D2)
        # combine
        def zs(cp):
            return "all" if cp["kind"] == "zero" else set(cp["zeros"])
        zr, zi = zs(comps["re"]), zs(comps["im"])
        if zr == "all" and zi == "all":
            cls = "all"
        elif zr == "all":
            cls = sorted(zi)
        elif zi == "all":
            cls = sorted(zr)
        else:
            cls = sorted(zr & zi)
        out["classes"][str(r)] = dict(start=start, components=comps, zeros_m=cls)
        if cls == "all":
            zero_set.append(f"all n >= {start} with n = {r} mod 2")
        else:
            zero_set += [start + 2 * m for m in cls]
    out["zero_set"] = zero_set
    return out


def _ser(inst):
    def s(x):
        return G.of(x).tostr() if isinstance(x, G) else [str(Fr(x)), "0"]
    return dict(H0=[str(Fr(e)) for e in inst["H0"]], z=str(Fr(inst["z"])),
                V=[[s(x) for x in r] for r in inst["V"]], a=[s(x) for x in inst["a"]], b=[s(x) for x in inst["b"]])
