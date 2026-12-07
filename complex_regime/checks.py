"""Complex energy: Theorem 5.1 (spectral constraint), Theorem 5.2 (realisation), Theorem 5.6
(positive semidefinite couplings) and the fixed pencil of Theorem 5.7.

Exactness: the semisimplicity test is exact (Gaussian rationals, category A). The constructions of
Theorems 5.2 and 5.6 require algebraic numbers (Cholesky factors and Hermitian eigenvectors); they are
evaluated with 60-digit floating-point arithmetic (mpmath) and reported as numerical (category C).
The positive semidefiniteness of the couplings is certified exactly one level up: M_j W is checked to be
s_j J_j (x) C_j with C_j positive definite (exact), and V_j = S (M_j W) S^dagger is a congruence."""
import random
from fractions import Fraction as Fr
import mpmath as mp
import sympy as sp
from exact_arithmetic.core import staircase, staircase_vectors, evalQ
from exact_arithmetic.harness import Recorder
from accretive_symmetrizer.construct import symmetriser, staircase_Us

mp.mp.dps = 60


def fr2mp(x):
    return mp.mpf(x.numerator) / x.denominator


def M2mp(A):
    return mp.matrix([[mp.mpf(x.numerator) / x.denominator for x in r] for r in A])


def lemma54(W, z):
    """Hermitian realisation data from Omega = i W (Lemma 5.4): returns S, Sinv, H0 diagonal."""
    eta, x = mp.im(z), mp.re(z)
    n = W.rows
    Wt = W.T
    Pi = (W + Wt) / (2 * eta)
    A = mp.mpc(0, 1) * (W - Wt) / 2
    L = mp.cholesky(Pi)
    Li = mp.inverse(L)
    Hm = Li * A * Li.H
    Hm = (Hm + Hm.H) / 2
    lam, U = mp.eighe(Hm)
    Sinv = L * U
    S = U.H * Li
    H0 = [x - lam[i] for i in range(n)]
    return S, Sinv, H0


def coeff_grid(H0, Vs, z, a, b, shape):
    n = len(H0)
    R0 = [1 / (z - h) for h in H0]
    u, F = {}, {}
    from itertools import product
    for idx in sorted(product(*[range(s) for s in shape]), key=sum):
        if sum(idx) == 0:
            w = mp.matrix([R0[i] * b[i] for i in range(n)])
        else:
            w = mp.matrix(n, 1)
            for j in range(len(Vs)):
                if idx[j]:
                    m = list(idx); m[j] -= 1
                    w += Vs[j] * u[tuple(m)]
            w = mp.matrix([R0[i] * w[i] for i in range(n)])
        u[idx] = w
        F[idx] = sum(mp.conj(a[i]) * w[i] for i in range(n))
    return F


def build_psd_pencil(Q, degs, z):
    Us, Cs = staircase_Us(degs)
    Sy = symmetriser(Us, Cs=Cs)
    W = M2mp(Sy["W"])
    S, Sinv, H0 = lemma54(W, z)
    Vs = []
    for M in Sy["Ms"]:
        MW = M2mp(M) * W
        V = S * MW * S.H
        Vs.append((V + V.H) / 2)
    x, y = staircase_vectors(Q, degs)
    xm = mp.matrix([mp.mpf(v.numerator) / v.denominator for v in x])
    ym = mp.matrix([mp.mpf(v.numerator) / v.denominator for v in y])
    b = S * ym
    # a^dagger = x^T S^{-1} R0^{-1}  ->  a = (z - H0)^* (S^{-1})^dagger x
    t = Sinv.H * xm
    a = [mp.conj(z - H0[i]) * t[i] for i in range(len(H0))]
    return dict(H0=H0, Vs=Vs, a=a, b=b, S=S, Sy=Sy, W=W)


def run():
    R = Recorder("complex energy")
    rng = random.Random(51)
    # Theorem 5.1: random pencils
    okpsd = okind = True
    for t in range(40):
        n = rng.randint(2, 6)
        H0 = [mp.mpf(rng.randint(-5, 5)) for _ in range(n)]
        z = mp.mpc(rng.randint(-3, 3), rng.choice([mp.mpf(1) / 4, mp.mpf(1), mp.mpf(3)]))
        B = mp.matrix([[mp.mpc(rng.randint(-3, 3), rng.randint(-3, 3)) for _ in range(n)] for _ in range(n)])
        Vpsd = B * B.H
        Vind = (B + B.H) / 2
        R0 = mp.diag([1 / (z - h) for h in H0])
        for V, kind in ((Vpsd, "psd"), (Vind, "ind")):
            ev = mp.eig(V * R0, left=False, right=False)
            for mu in ev:
                if abs(mu) < mp.mpf(10) ** -40:
                    continue
                if kind == "psd":
                    okpsd &= mp.im(mu) < 0
                else:
                    okind &= abs(mp.im(mu)) > mp.mpf(10) ** -40
    R.check("40 random pencils, Im z > 0: nonzero eigenvalues of V R0 in the open lower half-plane for V PSD, "
            "non-real for V indefinite", "Thm 5.1", "C", okpsd and okind)

    # Theorem 5.1: zero eigenvalue semisimple (exact, Gaussian rationals): rank(K) = rank(K^2)
    okr = True
    for t in range(12):
        n = rng.randint(3, 5)
        r = rng.randint(1, n - 1)
        B = sp.Matrix(n, r, lambda i, j: rng.randint(-3, 3) + rng.randint(-3, 3) * sp.I)
        V = B * B.H if t % 2 == 0 else B * sp.diag(*[rng.choice([-1, 1]) for _ in range(r)]) * B.H
        z = sp.Rational(rng.randint(-3, 3), 2) + sp.I * sp.Rational(rng.randint(1, 4), 3)
        R0 = sp.diag(*[1 / (z - rng.randint(-4, 4)) for _ in range(n)])
        K = (V * R0).applyfunc(sp.nsimplify)
        okr &= K.rank(simplify=True) == (K * K).rank(simplify=True)
    R.check("12 singular Hermitian couplings: rank(V R0) = rank((V R0)^2), so the eigenvalue zero is semisimple",
            "Thm 5.1", "A", okr)

    # Theorem 5.2: Berstel rotated by -i at z = i/2
    z = mp.mpc(0, 0.5)
    C = mp.matrix([[2, -4, 4], [1, 0, 0], [0, 1, 0]])
    X = mp.mpc(0, -1) * C
    A = mp.mpc(0, -1) * X
    n = 3
    # Lyapunov  A^dagger P + P A = -I  by vectorisation
    big = mp.matrix(n * n, n * n)
    rhs = mp.matrix(n * n, 1)
    AH = A.H
    for i in range(n):
        for j in range(n):
            rhs[i * n + j] = -1 if i == j else 0
            for k in range(n):
                big[i * n + j, k * n + j] += AH[i, k]
                big[i * n + j, i * n + k] += A[k, j]
    p = mp.lu_solve(big, rhs)
    P = mp.matrix([[p[i * n + j] for j in range(n)] for i in range(n)])
    P = (P + P.H) / 2
    Hh = (P * X + X.H * P) / 2
    Hh = (Hh + Hh.H) / 2
    ev, U = mp.eighe(Hh)
    lam = [2 * ev[i] for i in range(n)]
    eta = mp.im(z)
    H0 = [mp.re(z) - eta * l for l in lam]
    dvec = [1 / mp.sqrt(eta * (l ** 2 + 1)) for l in lam]
    Vp = U.H * mp.inverse(P) * U / 2
    Dm = mp.diag(dvec); Di = mp.diag([1 / d for d in dvec])
    V = Di * Vp * Di
    V = (V + V.H) / 2
    T = U * Dm
    R0 = mp.diag([1 / (z - h) for h in H0])
    x = mp.matrix([0, 0, 1]); y = mp.matrix([1, 0, 0])
    b = mp.inverse(T) * y
    a = mp.diag([mp.conj(z - h) for h in H0]) * (T.H * x)
    u = [0, 0, 1]
    while len(u) < 81:
        u.append(2 * u[-1] - 4 * u[-2] + 4 * u[-3])
    v = R0 * b
    err = mp.mpf(0)
    for k in range(81):
        ck = (a.H * v)[0]
        err = max(err, abs(ck - (mp.mpc(0, -1) ** k) * u[k]) / max(1, abs(u[k])))
        v = R0 * (V * v)
    Vev = mp.eighe(V, eigvals_only=True)
    R.check("Berstel sequence rotated by -i realised at z = i/2 with a positive definite coupling",
            "Thm 5.2, Cor 5.3", "C", err < mp.mpf(10) ** -45 and min(Vev) > 0,
            f"levels {[mp.nstr(h, 8) for h in H0]}; eigenvalues of V {[mp.nstr(e, 6) for e in Vev]}; "
            f"max relative error {mp.nstr(err, 3)} for n <= 80")

    # Theorem 5.6: PSD couplings at z = i and z = 0.3 + 0.25 i
    for Q, degs, z, box in (({(2, 0): 1, (0, 2): -2, (0, 0): -1}, [2, 2], mp.mpc(0, 1), (9, 7)),
                            ({(1, 0, 0): 1, (0, 2, 0): -1, (0, 0, 1): 2, (1, 1, 1): 1, (0, 0, 0): -3}, [1, 2, 1],
                             mp.mpc(0.3, 0.25), (4, 4, 4))):
        P = build_psd_pencil(Q, degs, z)
        F = coeff_grid(P["H0"], P["Vs"], z, P["a"], P["b"], box)
        err = max(abs(F[k] - (mp.mpc(0, -1) ** sum(k)) * fr2mp(evalQ(Q, k))) / max(1, abs(fr2mp(evalQ(Q, k)))) for k in F)
        mineig = min(min(mp.eighe(V, eigvals_only=True)) for V in P["Vs"])
        herm = max(mp.mnorm(V - V.H, 1) for V in P["Vs"])
        R.check(f"PSD pencil for Q in {len(degs)} variables at z = {mp.nstr(z, 3)}: F(n) = (-i)^|n| Q(n)",
                "Thm 5.6", "C", err < mp.mpf(10) ** -40 and mineig > -mp.mpf(10) ** -40,
                f"dimension {len(P['H0'])}, {len(F)} coefficients, max relative error {mp.nstr(err, 3)}, "
                f"smallest eigenvalue of the V_j {mp.nstr(mineig, 3)} (exactly PSD by congruence), "
                f"q = {P['Sy']['q']}")

    # Theorem 5.7: fixed pencil, only b changes; exchange of probes by transposition
    z = mp.mpc(0, 1)
    pens = []
    for k in (2, 3, 5):
        Q = {(2, 0): 1, (0, 2): -k, (0, 0): -1}
        pens.append((k, Q, build_psd_pencil(Q, [2, 2], z)))
    base = pens[0][2]
    same = all(max(mp.mnorm(V1 - V2, 1) for V1, V2 in zip(base["Vs"], p["Vs"])) == 0
               and p["H0"] == base["H0"] and all(x1 == x2 for x1, x2 in zip(p["a"], base["a"])) for _, _, p in pens)
    okF = True; okswap = True
    for k, Q, p in pens:
        F = coeff_grid(p["H0"], p["Vs"], z, p["a"], p["b"], (6, 5))
        okF &= all(abs(F[n] - (mp.mpc(0, -1) ** sum(n)) * fr2mp(evalQ(Q, n))) < mp.mpf(10) ** -40 * max(1, abs(fr2mp(evalQ(Q, n)))) for n in F)
        VsT = [V.T for V in p["Vs"]]
        Fs = coeff_grid(p["H0"], VsT, z, [mp.conj(x) for x in p["b"]], [mp.conj(x) for x in p["a"]], (6, 5))
        okswap &= all(abs(Fs[n] - F[n]) < mp.mpf(10) ** -40 * max(1, abs(F[n])) for n in F)
    R.check("Fixed PSD pencil at z = i: H0, V1, V2, a identical for k = 2, 3, 5; only b changes", "Thm 5.7", "C",
            same and okF)
    R.check("Exchange of probes at fixed z: (H0, V_j^T, z, conj b, conj a) gives the same array; V_j^T is PSD",
            "Thm 5.7", "C", okswap)
    # Theorem 5.2 with genuinely complex probes and blocks in both half-planes; probe formula
    # a = (R0^{-1})^H T^H conj(x) checked including n = 0
    okp = True; worst = mp.mpf(0)
    for trial in range(3):
        zc = [mp.mpc(0.25, 0.5), mp.mpc(-1, 2), mp.mpc(0.5, -0.75)][trial]   # negative Im z handled by conjugation
        conj_case = mp.im(zc) < 0
        zz = mp.conj(zc) if conj_case else zc
        mus_lo = [mp.mpc(1, -2), mp.mpc(-0.5, -1)]
        mus_up = [mp.mpc(2, 1)]
        T0 = mp.matrix([[1, mp.mpc(0, 1), 0], [mp.mpc(1, 1), 2, 1], [0, mp.mpc(0, -1), 3]])
        X = T0 * mp.diag(mus_lo + mus_up) * mp.inverse(T0)
        xv = mp.matrix([mp.mpc(1, 2), mp.mpc(-1, 1), mp.mpc(0, 3)]); yv = mp.matrix([mp.mpc(2, -1), 1, mp.mpc(0, 1)])
        if conj_case:
            H0r, Vr, ar, br = realize_thm52(X.conjugate(), xv.conjugate(), yv.conjugate(), zz)
            Vr = Vr.conjugate(); ar = ar.conjugate(); br = br.conjugate()
        else:
            H0r, Vr, ar, br = realize_thm52(X, xv, yv, zz)
        Xc = X
        R0 = mp.diag([1 / (zc - h) for h in H0r])
        v = R0 * br; w = yv
        for n in range(25):
            lhs = (ar.H * v)[0]; rhs = (xv.T * w)[0]
            worst = max(worst, abs(lhs - rhs) / max(1, abs(rhs)))
            v = R0 * (Vr * v); w = Xc * w
    okp = worst < mp.mpf(10) ** -40
    R.check("Theorem 5.2 with Gaussian-rational complex probes x, y, eigenvalues in both half-planes, Im z > 0 and Im z < 0",
            "Thm 5.2", "C", okp, f"max relative residual {mp.nstr(worst, 3)} for 0 <= n <= 24 (n = 0 included)")
    return R.rows


def realize_thm52(X, x, y, z):
    """Theorem 5.2 for diagonalisable X with non-real eigenvalues, Im z > 0 (numerical, 60 digits)."""
    n = X.rows
    ev, Tm = mp.eig(X)
    lower = [i for i in range(n) if mp.im(ev[i]) < 0]
    upper = [i for i in range(n) if mp.im(ev[i]) > 0]
    eta, x0 = mp.im(z), mp.re(z)
    blocks, Ts = [], []
    for idx, sgn in ((lower, 1), (upper, -1)):
        if not idx:
            continue
        Tb = mp.matrix(n, len(idx))
        for k, i in enumerate(idx):
            for r in range(n):
                Tb[r, k] = Tm[r, i]
        Xb = mp.diag([sgn * ev[i] for i in idx])          # block similar to sgn * X restricted
        A = mp.mpc(0, -1) * Xb
        m = len(idx)
        big = mp.matrix(m * m, m * m); rhs = mp.matrix(m * m, 1)
        AH = A.H
        for i in range(m):
            for j in range(m):
                rhs[i * m + j] = -1 if i == j else 0
                for k in range(m):
                    big[i * m + j, k * m + j] += AH[i, k]
                    big[i * m + j, i * m + k] += A[k, j]
        pv = mp.lu_solve(big, rhs)
        P = mp.matrix([[pv[i * m + j] for j in range(m)] for i in range(m)]); P = (P + P.H) / 2
        Hh = (P * Xb + Xb.H * P) / 2; Hh = (Hh + Hh.H) / 2
        e2, U = mp.eighe(Hh)
        lam = [2 * e2[i] for i in range(m)]
        H0b = [x0 - eta * l for l in lam]
        dv = [1 / mp.sqrt(eta * (l ** 2 + 1)) for l in lam]
        Vp = U.H * mp.inverse(P) * U / 2
        Vb = mp.diag([1 / d for d in dv]) * Vp * mp.diag([1 / d for d in dv])
        Vb = sgn * (Vb + Vb.H) / 2
        blocks.append((H0b, Vb)); Ts.append(Tb * U * mp.diag(dv))
    H0 = sum((b[0] for b in blocks), [])
    D = len(H0)
    V = mp.matrix(D, D); T = mp.matrix(n, D)
    off = 0
    for (H0b, Vb), Tb in zip(blocks, Ts):
        m = len(H0b)
        for i in range(m):
            for j in range(m):
                V[off + i, off + j] = Vb[i, j]
            for r in range(n):
                T[r, off + i] = Tb[r, i]
        off += m
    b = mp.inverse(T) * y
    R0inv_H = mp.diag([mp.conj(z - h) for h in H0])
    a = R0inv_H * (T.H * x.conjugate())
    return H0, V, a, b

