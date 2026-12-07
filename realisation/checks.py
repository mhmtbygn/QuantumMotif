"""Theorem 7.2 and Corollary 7.3: phase-chain realisations. Exact (A)."""
import random
from fractions import Fraction as Fr
from exact_arithmetic.core import (evalQ, mm, add, tr, is_symmetric, is_pos_semidef, is_pos_def, rank, multi_coeffs,
                                   staircase)
from exact_arithmetic.realize import realize_dilated
from exact_arithmetic.harness import Recorder
from exact_arithmetic.gauss import G
from accretive_symmetrizer.threshold_exact import exact_threshold, W_of_q, simplest_between
from complex_regime.rational import build_general, coeffs
from .chain import (realise, array, product_factorisation, separable_factorisation, tt_factorisation,
                    monomial_to_binomial_1d, symmetriser_blocks, dimension_chain, prefix_factorisation)
from exact_arithmetic.core import binomial_basis

MI = [G(1), G(0, -1), G(-1), G(0, 1)]
TABLE = []


def _pf(c, n):
    return sum(Fr(a) * n ** k for k, a in enumerate(c))


def symmetriser_ok(R):
    """Exact checks: X_j W = s_j T_j C_j T_j^T (symmetric PSD of rank k_j) and W + W^T > 0 at q < q*."""
    Hb, Cs = symmetriser_blocks(R)
    d = len(R["Xs"])
    th = exact_threshold(Hb, d)
    q = simplest_between(th["lo"] / 2, th["lo"])
    W = W_of_q(Hb, d, q)
    ok = th["ldl_ok"] and is_pos_def(add(W, tr(W)))
    for j, X in enumerate(R["Xs"]):
        P = mm(X, W)
        ok &= is_symmetric(P) and is_pos_semidef(P) and rank(P) == R["sizes"][j]
    return ok, W, q


def run():
    Rr = Recorder("realisation dimension")
    # ---------------------------------------------------------------- products: optimal dimension
    prods = [([[1, 2, 3], [-5, 1]],), ([[1, 2, 3], [-5, 1], [2, 0, 0, 1]],), ([[0, 1], [0, 1], [0, 1], [-1, 1]],),
             ([[7], [1, 0, 1], [0, 0, 0, 0, 1]],)]
    for (fs_mono,) in prods:
        fs = [monomial_to_binomial_1d(f) for f in fs_mono]
        R = realise(product_factorisation(fs))
        box = tuple(len(f) + 2 for f in fs_mono)
        F = array(R["Xs"], R["x"], R["y"], box)
        ok = all(F[n] == _pf_prod(fs_mono, n) for n in F)
        lower = sum(_deg(f) + 1 for f in fs_mono)
        ok &= R["D"] == lower
        sok, W, q = symmetriser_ok(R)
        ok &= sok
        Rr.check(f"product of {len(fs_mono)} one-variable polynomials: chain dimension equals the lower bound", "Thm 7.2(a,c)", "A", ok,
                 f"D = {R['D']} = sum (deg + 1); staircase dimension would be {len(fs_mono) * _prod(_deg(f) + 1 for f in fs_mono)}; "
                 f"phase-triangular symmetriser exact at q = {q}")
    # ---------------------------------------------------------------- separable sums and the Pell pencil
    f1, f2 = monomial_to_binomial_1d([-1, 0, 1]), monomial_to_binomial_1d([0, 0, -2])
    Rp = realise(separable_factorisation([f1, f2]))
    F = array(Rp["Xs"], Rp["x"], Rp["y"], (40, 30))
    ok = Rp["D"] == 7 and all(F[n] == n[0] ** 2 - 2 * n[1] ** 2 - 1 for n in F)
    zs = sorted(n for n in F if F[n] == 0)
    ok &= zs == [(1, 0), (3, 2), (17, 12)]
    sok, W, q = symmetriser_ok(Rp)
    Rr.check("Pell array n1^2 - 2 n2^2 - 1: chain of dimension 7 (lower bound 6; staircase 18)", "Thm 7.2(b)", "A", ok and sok,
             f"zeros on 40 x 30 orders {zs}; symmetriser exact at q = {q}")
    # real symmetric indefinite pencil of dimension 14 (Theorem 4.2 applied to the chain)
    H0, Vs, z, a, b = realize_dilated(Rp["Xs"], Rp["x"], Rp["y"], Fr(0))
    Fr_ = multi_coeffs(H0, Vs, z, a, b, (25, 20))
    ok = len(H0) == 14 and all(is_symmetric(V) for V in Vs) and all(Fr_[n] == n[0] ** 2 - 2 * n[1] ** 2 - 1 for n in Fr_)
    Rp_rows = len(H0)
    Rr.check("Pell array: real symmetric pencil of dimension 14 at real energy (previously 36)", "Thm 7.2(b)", "A", ok, "exact on 25 x 20 orders")
    # Gaussian-rational Hermitian pencil with V_j >= 0, dimension 14
    out = build_general(Rp["Xs"], W, Rp["x"], Rp["y"], Fr(1, 3), Fr(1))
    from exact_arithmetic.gauss import hermitian_psd, is_hermitian
    Fc = coeffs(out["H0"], out["Vs"], out["z"], out["a"], out["b"], (10, 8))
    ok = len(out["H0"]) == 14 and is_hermitian(out["H0"]) and all(is_hermitian(V) and hermitian_psd(V) for V in out["Vs"])
    ok &= all(Fc[n] == MI[sum(n) % 4] * G(n[0] ** 2 - 2 * n[1] ** 2 - 1) for n in Fc)
    Rr.check("Pell array: Gaussian-rational Hermitian pencil with positive semidefinite couplings, dimension 14 (previously 36)",
             "Thm 7.2(b)", "A", ok, "F(n) = (-i)^|n| Q(n) exactly on 10 x 8 orders")
    # separable sums in three and four variables
    for fs_mono in ([[0, 1, 1], [3, -1], [0, 0, 2]], [[1, 1], [0, 0, 1], [2], [0, 1, 0, -1]]):
        fs = [monomial_to_binomial_1d(f) for f in fs_mono]
        R = realise(separable_factorisation(fs))
        box = tuple(5 for _ in fs)
        F = array(R["Xs"], R["x"], R["y"], box)
        ok = all(F[n] == sum(_pf(f, n[j]) for j, f in enumerate(fs_mono)) for n in F)
        lower = sum(_deg(f) + 1 for f in fs_mono)
        ok &= R["D"] <= lower + len(fs_mono) - 1
        sok, W, q = symmetriser_ok(R)
        Rr.check(f"additively separable array in {len(fs_mono)} variables: dimension at most the lower bound plus d - 1", "Thm 7.2(b)", "A",
                 ok and sok, f"D = {R['D']}, lower bound {lower}")
    # ---------------------------------------------------------------- tensor-train factorisations of general polynomials
    rnd = random.Random(41)
    tests = [({(2, 0): 1, (0, 2): -2, (0, 0): -1}, [2, 2], "Pell"),
             ({(3, 0, 0): 1, (0, 3, 0): 1, (0, 0, 3): -1}, [3, 3, 3], "x^3 + y^3 - z^3"),
             ({(2, 0, 0): 1, (0, 2, 0): 1, (0, 0, 2): 1, (1, 1, 1): -3}, [2, 2, 2], "Markov x^2 + y^2 + z^2 - 3xyz")]
    for trial in range(5):
        degs = [rnd.randint(1, 3) for _ in range(rnd.randint(2, 4))]
        Q = {}
        for _ in range(rnd.randint(2, 5)):
            e = tuple(rnd.randint(0, g) for g in degs)
            Q[e] = Q.get(e, 0) + rnd.randint(-6, 6)
        for i, g in enumerate(degs):
            e = [0] * len(degs); e[i] = g
            Q[tuple(e)] = Q.get(tuple(e), 0) + rnd.choice([-2, -1, 1, 2])
        Q = {e: c for e, c in Q.items() if c}
        tests.append((Q, degs, f"random sparse, degrees {degs}"))
    for Q, degs, name in tests:
        Hs, ranks = tt_factorisation(Q, degs)
        R = realise(Hs)
        box = tuple(g + 3 for g in degs)
        F = array(R["Xs"], R["x"], R["y"], box)
        ok = all(F[n] == evalQ(Q, n) for n in F)
        stair = len(degs) * _prod(g + 1 for g in degs)
        bound_tt = sum(ranks[j] * (degs[j] + 1) for j in range(len(degs)))
        ok &= R["D"] <= bound_tt and R["D"] <= stair
        sok, W, q = symmetriser_ok(R)
        lower = sum(g + 1 for g in degs)
        TABLE.append(dict(name=name, degs=degs, ranks=ranks, lower=lower, chain=R["D"], staircase=stair))
        Rr.check(f"{name}: tensor-train chain realisation", "Thm 7.2(d)", "A", ok and sok,
                 f"unfolding ranks {ranks}; D = {R['D']} (lower bound {lower}, staircase {stair}); symmetriser exact")
    # ---------------------------------------------------------------- fixed pencils (Corollary 7.3(b))
    for degs, fam in (([2, 2], lambda k: {(2, 0): 1, (0, 2): -k, (0, 0): -1}),
                      ([1, 2, 1], lambda k: {(1, 2, 1): 1, (0, 0, 0): -k, (1, 0, 0): k - 2})):
        Rs = []
        ok = True
        for k in range(0, 6):
            Q = fam(k)
            R = realise(prefix_factorisation(binomial_basis(Q, degs), degs), pad=True)
            F = array(R["Xs"], R["x"], R["y"], tuple(g + 4 for g in degs))
            ok &= all(F[n] == evalQ(Q, n) for n in F)
            Rs.append(R)
        ok &= all(R["Xs"] == Rs[0]["Xs"] and R["x"] == Rs[0]["x"] for R in Rs)
        Hb0, _ = symmetriser_blocks(Rs[0])
        ok &= all(symmetriser_blocks(R)[0] == Hb0 for R in Rs[1:])
        sok, W, q = symmetriser_ok(Rs[0])
        bound = 2 * _prod(g + 1 for g in degs)
        ok &= sok and Rs[0]["D"] < bound
        Rr.check(f"parameter family with degrees {degs}: one fixed chain pencil, only y depends on the parameter", "Cor 7.3(b)", "A", ok,
                 f"D = {Rs[0]['D']} < 2 prod(deg + 1) = {bound}; staircase {len(degs) * _prod(g + 1 for g in degs)}; "
                 f"X_j, x and the symmetriser identical for six parameter values")
    # ---------------------------------------------------------------- Proposition 7.4(b): d copies of one coupling
    from math import comb as _comb
    from exact_arithmetic.core import single_coeffs
    H0, V, z, a, b = [Fr(-1), Fr(2), Fr(3)], [[Fr(1), Fr(2), Fr(0)], [Fr(2), Fr(-1), Fr(1)], [Fr(0), Fr(1), Fr(2)]], Fr(0), \
        [Fr(1), Fr(1), Fr(-1)], [Fr(2), Fr(-1), Fr(1)]
    c = single_coeffs(H0, V, z, a, b, 12)
    ok = True
    for d in (2, 3):
        Fm = multi_coeffs(H0, [V] * d, z, a, b, tuple([5] * d))
        for n, val in Fm.items():
            k = sum(n)
            mult = 1
            rest = k
            for nj in n:
                mult *= _comb(rest, nj); rest -= nj
            ok &= val == mult * c[k]
    Rr.check("d copies of one coupling: F(n) = |W(n)| c_|n| for d = 2, 3 (indefinite resolvent)", "Prop 7.4(b)", "A", ok,
             "exact on 5^d multi-indices; zeros of F correspond to zeros of the one-coupling sequence")
    return Rr.rows


def _deg(c):
    k = len(c) - 1
    while k > 0 and c[k] == 0:
        k -= 1
    return k


def _prod(it):
    p = 1
    for x in it:
        p *= x
    return p


def _pf_prod(fs, n):
    p = Fr(1)
    for f, k in zip(fs, n):
        p *= _pf(f, k)
    return p
