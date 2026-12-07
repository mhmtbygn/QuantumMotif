"""Theorems 5.11-5.14: exact (A) and numerical (C) checks of the symmetriser theory."""
import random
from fractions import Fraction as Fr
import mpmath as mp
import sympy as sp
from exact_arithmetic.core import mm, add, tr, inv, is_pos_def, is_pos_semidef, is_symmetric, rank, zeros, eye, scal
from exact_arithmetic.harness import Recorder
from .construct import staircase_Us, symmetriser, build_W, q_improved
from .threshold_exact import (blocks_from_staircase, exact_threshold, schur_identity_holds, congruence_holds,
                              S_of_q, kms, bisect_threshold, T_of_r)
from .theory import (is_cas, symmetry_subspace, functional_vanishes_on, all_unit_matrices, d1_symmetriser,
                     staircase_parametrisation_dim)

mp.mp.dps = 40
FAMILIES = ([1, 1], [2, 2], [3, 3], [1, 1, 1], [1, 2, 1], [1, 1, 1, 1], [2, 2, 2])
THRESHOLDS = {}


def _M(A):
    return mp.matrix([[mp.mpf(x.numerator) / x.denominator for x in r] for r in A])


def _right_half_plane(M):
    """Every nonzero eigenvalue of the rational matrix M has positive real part (exact Routh-Hurwitz test on
    p(-x), where p is the characteristic polynomial with its zero roots removed)."""
    lam = sp.Symbol("x")
    Mm = sp.Matrix([[sp.Rational(v.numerator, v.denominator) for v in r] for r in M])
    p = sp.Poly(Mm.charpoly(lam).as_expr(), lam)
    while p.degree() > 0 and p.eval(0) == 0:
        p = sp.Poly(sp.quo(p.as_expr(), lam), lam)
    if p.degree() == 0:
        return True
    q = sp.Poly(p.as_expr().subs(lam, -lam), lam)
    a = q.all_coeffs()
    if a[0] < 0:
        a = [-c for c in a]
    n = len(a) - 1
    H = sp.zeros(n, n)
    for i in range(n):
        for j in range(n):
            k = 2 * (j + 1) - (i + 1)
            if 0 <= k <= n:
                H[i, j] = a[k]
    return all(c > 0 for c in a) and all(H[:k, :k].det() > 0 for k in range(1, n + 1))


def run():
    R = Recorder("symmetriser theory")
    # ---------------------------------------------------------------- Theorem 5.11
    for degs in FAMILIES:
        Us, Cs = staircase_Us(degs)
        S = symmetriser(Us, Cs=Cs)
        H = blocks_from_staircase(S["Gs"])
        d = len(degs)
        ok_id = schur_identity_holds(H, d, Fr(1, 3), Fr(3, 4)) and congruence_holds(H, d, Fr(2, 7))
        ok_kms = all(is_pos_def(kms(Fr(k, 10), d)) for k in range(1, 10))
        th = exact_threshold(H, d)
        lo, hi = th["lo"], th["hi"]
        THRESHOLDS[tuple(degs)] = th
        # interval structure on a rational grid: PD below, not PD above
        grid_ok = all(is_pos_def(S_of_q(H, d, lo * Fr(k, 8))) for k in range(1, 8)) and \
            all(not is_pos_def(S_of_q(H, d, hi * Fr(k, 4))) for k in range(5, 12))
        ok = ok_id and ok_kms and th["interp_ok"] and th["ldl_ok"] and th["tau0_positive"] and grid_ok
        ok &= S["q"] < lo and q_improved(Us, Cs)[0] < lo
        detail = (f"q* in ({float(lo):.12f}, {float(hi):.12f}], width 2^-40; minimal polynomial of degree {len(th['minpoly']) - 1}; "
                  f"tau of degree {len(th['tau']) - 1}; KMS/Schur identity and congruence exact; S(q) positive definite at 7 grid points "
                  f"below and not at 7 grid points above")
        if d == 2:                      # agreement with Theorem 5.8(iii): q* = 1/||U_1 C_2||^2
            X = sp.Matrix([[sp.Rational(v.numerator, v.denominator) for v in r] for r in mm(Us[0], Cs[1])])
            t = sp.Symbol("t")
            chi = (X.T * X).charpoly(t).as_expr()
            n = X.shape[0]
            rev = sp.Poly(sp.expand(t ** n * chi.subs(t, 1 / t)), t)
            mpoly = sp.Poly(list(reversed([sp.Rational(c.numerator, c.denominator) for c in th["minpoly"]])), t)
            ok_d2 = sp.rem(rev, mpoly).is_zero
            ok &= ok_d2
            detail += "; the minimal polynomial divides the reversed characteristic polynomial of (U_1 C_2)^T U_1 C_2"
        R.check(f"staircase {degs}: admissible set is (0, q*), q* exact algebraic", "Thm 5.11", "A", ok, detail)
    # bisection by monotonicity agrees with the algebraic value
    Us, Cs = staircase_Us([1, 2, 1])
    H = blocks_from_staircase(symmetriser(Us, Cs=Cs)["Gs"])
    lo_b, hi_b = bisect_threshold(H, 3, steps=24)
    th = THRESHOLDS[(1, 2, 1)]
    R.check("exact bisection (Theorem 5.11(d)) encloses the algebraic threshold", "Thm 5.11", "A",
            lo_b <= th["lo"] and th["hi"] <= hi_b + Fr(1, 2 ** 40) and hi_b - lo_b <= Fr(1, 2 ** 23),
            f"[{float(lo_b):.9f}, {float(hi_b):.9f}] contains q* = {float(th['lo']):.12f}")
    # ---------------------------------------------------------------- Theorem 5.12
    M1 = [[Fr(1), Fr(3)], [Fr(0), Fr(1)]]
    M2 = [[Fr(1), Fr(0)], [Fr(3), Fr(1)]]
    Msum = add(M1, M2)
    v = [[Fr(1)], [Fr(-1)]]
    vv = mm(v, tr(v))
    ok = mm(Msum, [[Fr(1)], [Fr(-1)]]) == [[Fr(-1)], [Fr(1)]]
    ok &= functional_vanishes_on(all_unit_matrices(2), [vv, vv], [M1, M2], scal(Fr(1, 2), vv))
    # each M_j alone has a symmetriser (d = 1, Theorem 5.12(b))
    from .construct import lyapunov
    ok &= all(is_cas([M], mm(inv(M), lyapunov(M))) for M in (M1, M2))
    R.check("counterexample: each M_j symmetrisable, M_1 + M_2 has eigenvalue -1, dual certificate exact", "Thm 5.12(c)", "A", ok,
            "M_1 = [[1,3],[0,1]], M_2 = [[1,0],[3,1]]; certificate Y_1 = Y_2 = vv^T, Z = vv^T/2, v = (1,-1)")
    J2 = [[Fr(1), Fr(1)], [Fr(0), Fr(1)]]
    L = symmetry_subspace([eye(2), J2])
    Z = [[Fr(0), Fr(0)], [Fr(0), Fr(1)]]
    ok = len(L) == 2 and functional_vanishes_on(L, [zeros(2), zeros(2)], [eye(2), J2], Z)
    ok &= all(W[1][1] == 0 for W in L)
    R.check("counterexample: cone condition holds for (I, J_2) but no symmetriser exists; certificate Z = e_2 e_2^T", "Thm 5.12(d)", "A", ok,
            "L = {[[a,b],[b,0]]}; every element of the cone sI + tJ_2 has the single eigenvalue s + t >= 0, with s + t = 0 only for the zero matrix")
    # d = 1 sufficiency, random instances; semisimplicity of 0 via rank(M) = rank(M^2)
    rnd = random.Random(2026)
    good = 0
    for trial in range(12):
        n, k0 = rnd.randint(1, 4), rnd.randint(0, 2)
        Nm = zeros(n)
        for i in range(n):
            Nm[i][i] = Fr(rnd.randint(1, 5), rnd.randint(1, 3))
            for j in range(i + 1, n):
                Nm[i][j] = Fr(rnd.randint(-4, 4))
        while True:
            T = [[Fr(rnd.randint(-3, 3)) for _ in range(n + k0)] for _ in range(n + k0)]
            if rank(T) == n + k0:
                break
        M, W = d1_symmetriser(T, Nm, k0)
        good += is_cas([M], W) and rank(M) == rank(mm(M, M))
    R.check("single matrix: spectrum in Re > 0 plus semisimple 0 gives an explicit symmetriser (12 random cases)", "Thm 5.12(b)", "A", good == 12,
            f"{good}/12 exact")
    # necessary condition on random cone elements of staircase families: semisimple 0 and Re > 0 (both exact:
    # rank(M) = rank(M^2), and the Routh-Hurwitz test applied to the characteristic polynomial without its zero roots)
    okA = True
    for degs in ([1, 1], [1, 1, 1]):
        Us, Cs = staircase_Us(degs)
        S = symmetriser(Us, Cs=Cs)
        for t in range(4):
            coef = [Fr(rnd.randint(0, 3)) for _ in S["Ms"]]
            if not any(coef):
                coef[0] = Fr(1)
            M = zeros(len(S["W"]))
            for c, Mj in zip(coef, S["Ms"]):
                M = add(M, scal(c, Mj))
            P = mm(M, S["W"])
            okA &= is_symmetric(P) and is_pos_semidef(P) and rank(M) == rank(mm(M, M))
            okA &= _right_half_plane(M)
    R.check("cone elements of staircase families: M W symmetric PSD, zero eigenvalue semisimple, other eigenvalues in Re > 0",
            "Thm 5.12(a)", "A", okA, "8 random nonnegative combinations; Routh-Hurwitz criterion in exact arithmetic")
    # ---------------------------------------------------------------- Theorem 5.13
    for degs in ([1, 1], [1, 1, 1]):
        Us, Cs = staircase_Us(degs)
        S = symmetriser(Us, Cs=Cs)
        L = symmetry_subspace(S["Ms"])
        ok = len(L) == staircase_parametrisation_dim(degs)
        W = S["W"]
        # every basis element has the block form U_j^{-1} Y_j with Y_j symmetric, constant along block rows
        d, m = len(degs), len(Us[0])
        form_ok = True
        for B in L:
            for j in range(d):
                Y = mm(Us[j], [r[0:m] for r in B[j * m:(j + 1) * m]])
                form_ok &= is_symmetric(Y)
                for p in range(d):
                    blk = [r[p * m:(p + 1) * m] for r in B[j * m:(j + 1) * m]]
                    form_ok &= blk == (mm(inv(Us[j]), Y) if p <= j else zeros(m))
        ok &= form_ok
        # convexity, openness (small perturbation inside L), similarity invariance
        W2 = build_W(S["Gs"], S["q"] / 2)
        ok &= is_cas(S["Ms"], add(W, W2))
        rnd2 = random.Random(7)
        dW = zeros(len(W))
        for B in L[:5]:
            dW = add(dW, scal(Fr(rnd2.randint(-3, 3), 10 ** 6), B))
        ok &= is_cas(S["Ms"], add(W, dW))
        while True:
            T = [[Fr(rnd2.randint(-2, 2)) for _ in range(len(W))] for _ in range(len(W))]
            if rank(T) == len(W):
                break
        Ti = inv(T)
        ok &= is_cas([mm(mm(T, M), Ti) for M in S["Ms"]], mm(mm(T, W), tr(T)))
        R.check(f"staircase {degs}: L has dimension d m(m+1)/2 with the predicted block form; cone convex, open in L, similarity invariant",
                "Thm 5.13", "A", ok, f"dim L = {len(L)}")
    # ---------------------------------------------------------------- Theorem 5.14
    from .theory import kappa_enclosure, rayleigh_bounds
    from fractions import Fraction as _F
    from math import isqrt

    def sqrt_lo(x, den=10 ** 9):          # rational s <= sqrt(x)
        return _F(isqrt(int(x * den * den)), den)

    def sqrt_hi(x, den=10 ** 9):          # rational s >= sqrt(x)
        s_ = _F(isqrt(int(x * den * den)) + 1, den)
        return s_
    ok = True
    rows = []
    for degs in ([1, 1], [2, 2], [1, 2, 1]):
        Us, Cs = staircase_Us(degs)
        S = symmetriser(Us, Cs=Cs)
        d = len(degs)
        for q in (S["q"], q_improved(Us, Cs)[0]):
            W = build_W(S["Gs"], q)
            enc = kappa_enclosure(add(W, tr(W)))
            rq = sqrt_lo(q)
            rq_hi = sqrt_hi(q)
            Nlo = [[_F(0)] * d for _ in range(d)]
            Nup = [[_F(0)] * d for _ in range(d)]
            for j in range(d):
                for p_ in range(j):
                    X = mm(Us[p_], Cs[j])
                    b_lo = sqrt_lo(rayleigh_bounds(X, True))
                    b_up = sqrt_hi(sum(v * v for r in X for v in r))      # Frobenius bound
                    Nlo[j][p_] = Nlo[p_][j] = rq ** (j - p_) * b_lo
                    Nup[j][p_] = Nup[p_][j] = rq_hi ** (j - p_) * b_up
            rho_up = max(sum(r) for r in Nup)
            v = [_F(1)] * d
            rho_lo = sum(Nlo[i][k] for i in range(d) for k in range(d)) / d
            kU = max(rayleigh_bounds(U, True) for U in Us) / min(rayleigh_bounds(U, False) for U in Us)
            bound_lo = (1 / q) ** (d - 1) * kU * (1 + rho_lo) / (1 - rho_lo)
            good = enc is not None and rho_up < 1 and enc[1] <= bound_lo
            ok &= good
            rows.append(f"{degs}, q = {q}: kappa <= {float(enc[1]):.4g} <= {float(bound_lo):.4g}; rho < {float(rho_up):.3f}")
    R.check("condition number bound q^-(d-1) kappa_U^2 (1+rho)/(1-rho)", "Thm 5.14(a)", "B", ok,
            "certified: exact LDL^T enclosure of kappa, rational lower bound of the right-hand side, rho < 1 by row sums; " + "; ".join(rows))
    # level bound |E - xi| <= eta ||W - W^T|| / lambda_min(W + W^T), certified for the Gaussian-rational pencils of Theorem 5.10:
    # R^2 I - (H0 - xi)^2 is positive semidefinite (exact) for a rational R^2 below the right-hand side
    from complex_regime.rational import build
    from exact_arithmetic.gauss import G, gmm, hermitian_psd
    ok = True
    for degs, Q in (([2, 2], {(2, 0): 1, (0, 2): -2, (0, 0): -1}), ([1, 1, 1], {(1, 1, 1): 1, (0, 0, 0): -6})):
        eta, x0 = Fr(1), Fr(1, 3)
        out = build(Q, degs, x0=x0, eta=eta)
        W = out["W"]
        a_lo = rayleigh_bounds(add(W, tr(W), -1), True)                 # <= ||W - W^T||^2
        Ssym = add(W, tr(W))
        b_up = kappa_enclosure(Ssym)[4]                                   # >= lambda_min(W + W^T)
        R2 = eta ** 2 * a_lo / b_up ** 2
        n = len(out["H0"])
        Hs = [[out["H0"][i][j] - (G(x0) if i == j else G()) for j in range(n)] for i in range(n)]
        H2 = gmm(Hs, Hs)
        M = [[(G(R2) if i == j else G()) - H2[i][j] for j in range(n)] for i in range(n)]
        ok &= hermitian_psd(M)
    R.check("levels of the realised H0 lie within eta ||W - W^T|| / lambda_min(W + W^T) of Re z", "Thm 5.14(c)", "B", ok,
            "certified: R^2 I - (H0 - xi)^2 positive semidefinite in exact Gaussian-rational arithmetic for a rational R^2 below the bound; "
            "Pell pencil and n1 n2 n3 - 6")
    return R.rows
