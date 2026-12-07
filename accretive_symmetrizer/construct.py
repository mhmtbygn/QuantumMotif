"""Explicit common accretive symmetriser (Theorem 5.5), exact rational construction.

Input : real matrices U_1,...,U_d of size m whose eigenvalues have positive real part.
Output: the staircase matrices M_j = P_j (x) U_j, a real matrix W and rational s_j = q^(j-1) with
        (i)  M_j W = s_j J_j (x) C_j  symmetric positive semidefinite,
        (ii) W + W^T positive definite,
where C_j solves U_j C_j + C_j U_j^T = I and q = (delta/(delta + 2 B))^2 with the rational bounds
delta = min_j 1/(||U_j||_1 ||U_j||_inf) and B = max_j max(||G_j||_1, ||G_j||_inf), G_j = U_j^{-1} C_j.
"""
from fractions import Fraction as Fr
from exact_arithmetic.core import (zeros, eye, mm, tr, inv, kron, kron_list, norm1, norminf, is_pos_def,
                                   is_symmetric, add, jordan_unipotent, prod_int)


def lyapunov(U):
    """Exact solution C of U C + C U^T = I (unique when the spectra of U and -U are disjoint)."""
    m = len(U)
    N = m * m
    A = zeros(N)
    rhs = [Fr(0)] * N
    for i in range(m):
        for j in range(m):
            r = i * m + j
            rhs[r] = Fr(int(i == j))
            for k in range(m):
                A[r][k * m + j] += U[i][k]          # (U C)_{ij} = sum_k U_ik C_kj
                A[r][i * m + k] += U[j][k]          # (C U^T)_{ij} = sum_k C_ik U_jk
    Ai = inv(A)
    c = [sum((Ai[r][s] * rhs[s] for s in range(N)), Fr(0)) for r in range(N)]
    return [[c[i * m + j] for j in range(m)] for i in range(m)]


def staircase_from(Us):
    d, m = len(Us), len(Us[0])
    Ms = []
    for j in range(d):
        P = zeros(d)
        for p in range(j + 1):
            P[p][j] = Fr(1)
        Ms.append(kron(P, Us[j]))
    return Ms


def bounds(Us, Cs):
    Gs = [mm(inv(U), C) for U, C in zip(Us, Cs)]
    delta = min(Fr(1) / (norm1(U) * norminf(U)) for U in Us)
    B = max(max(norm1(G), norminf(G)) for G in Gs)
    return Gs, delta, B


def build_W(Gs, q):
    d, m = len(Gs), len(Gs[0])
    W = zeros(d * m)
    for j in range(d):
        s = q ** j
        for p in range(j + 1):
            for i in range(m):
                for k in range(m):
                    W[j * m + i][p * m + k] = s * Gs[j][i][k]
    return W


def symmetriser(Us, q=None, Cs=None):
    Cs = Cs or [lyapunov(U) for U in Us]
    Gs, delta, B = bounds(Us, Cs)
    if q is None:
        q = (delta / (delta + 2 * B)) ** 2
    return dict(Ms=staircase_from(Us), W=build_W(Gs, q), q=q, delta=delta, B=B, Cs=Cs, Gs=Gs)


def staircase_Us(degs):
    """Factors U^(j) of Lemma 4.5 (unipotent, hence positive stable) and their Lyapunov solutions,
    computed factor by factor: C_j = I (x) C(J) (x) I."""
    sizes = [g + 1 for g in degs]
    d = len(degs)
    Us, Cs = [], []
    for j in range(d):
        J = jordan_unipotent(sizes[j])
        CJ = lyapunov(J)
        Us.append(kron_list([J if k == j else eye(sizes[k]) for k in range(d)]))
        Cs.append(kron_list([CJ if k == j else eye(sizes[k]) for k in range(d)]))
    return Us, Cs


def verify(S):
    Ms, W = S["Ms"], S["W"]
    d, m = len(S["Cs"]), len(S["Cs"][0])
    out = dict(sym=True, psd_structure=True)
    for j, (M, C) in enumerate(zip(Ms, S["Cs"])):
        P = mm(M, W)
        out["sym"] &= is_symmetric(P)
        # M_j W = s_j J_j (x) C_j
        Jj = zeros(d)
        for a in range(j + 1):
            for b in range(j + 1):
                Jj[a][b] = Fr(1)
        target = kron(Jj, [[S["q"] ** j * x for x in r] for r in C])
        out["psd_structure"] &= P == target
    out["C_pd"] = all(is_pos_def(C) for C in S["Cs"])
    Wsym = add(W, tr(W))
    out["W_accretive"] = is_pos_def(Wsym)
    return out


def threshold(S, Us, lo=Fr(0), hi=Fr(1), steps=18):
    """Largest q (to 2^-steps) for which W + W^T stays positive definite (exact test at each q)."""
    Cs = S["Cs"]
    Gs = S["Gs"]
    for _ in range(steps):
        mid = (lo + hi) / 2
        W = build_W(Gs, mid)
        if is_pos_def(add(W, tr(W))):
            lo = mid
        else:
            hi = mid
    return lo


# ---------------------------------------------------------------- Theorem 5.8 (sharper scaling)

def beta_bounds(Us, Cs):
    """Rational upper bounds beta_jp >= ||U_p C_j||_2 for p < j, via max(||.||_1, ||.||_inf)."""
    d = len(Us)
    out = {}
    for j in range(d):
        for p in range(j):
            X = mm(Us[p], Cs[j])
            out[(j, p)] = max(norm1(X), norminf(X))
    return out


def q_improved(Us, Cs):
    """sqrt(q) = 1/(1 + 2 beta) with beta = max beta_jp (Theorem 5.8(ii)); exact rational."""
    be = beta_bounds(Us, Cs)
    beta = max(be.values()) if be else Fr(0)
    return (Fr(1) / (1 + 2 * beta)) ** 2, beta


def q_two_block(Us, Cs):
    """d = 2: W + W^T > 0 iff q ||U_1 C_2||_2^2 < 1 (Theorem 5.8(iii)). With the rational bound
    beta >= ||U_1 C_2||_2, every q < 1/beta^2 is admissible; q = 1/(beta^2 + 1/1000) is returned."""
    X = mm(Us[0], Cs[1])
    beta = max(norm1(X), norminf(X))
    return Fr(1) / (beta * beta + Fr(1, 1000)), beta


def finite_sum_q(beta, d, steps=60):
    """Largest dyadic q (to 2^-steps) with 2 beta sum_{l=1}^{d-1} q^{l/2} < 1, using exact rational
    sqrt-free test on t = sqrt(q) (t rational) and returning q = t^2."""
    lo, hi = Fr(0), Fr(1)
    for _ in range(steps):
        t = (lo + hi) / 2
        if 2 * beta * sum(t ** l for l in range(1, d)) < 1:
            lo = t
        else:
            hi = t
    return lo * lo
