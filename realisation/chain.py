"""Theorem 7.2: phase-chain realisations of polynomial arrays from a factorisation
Q(n) = H_1(n_1) H_2(n_2) ... H_d(n_d), H_j an r_(j-1) x r_j matrix of polynomials, r_0 = r_d = 1.

Polynomials are stored in the binomial basis: a list c with h(n) = sum_s c[s] binom(n, s). For the
unipotent Jordan block J of size k one has (J^n)_(0,s) = binom(n, s), so a row of polynomials of degree
e is realised as e_0^T J^n G with a (e+1) x r matrix G of coefficients.

The realisation has dimension sum_j sum_alpha (e_(j,alpha) + 1), where e_(j,alpha) is the degree of row
alpha of H_j. It is exact and rational. A phase-triangular common accretive symmetriser is built in
symmetriser(). Everything is exact."""
from fractions import Fraction as Fr
from itertools import product
from math import comb
from exact_arithmetic.core import zeros, eye, mm, tr, inv, jordan_unipotent, binomial_basis, evalQ
from accretive_symmetrizer.construct import lyapunov


def _deg(c):
    k = len(c) - 1
    while k > 0 and c[k] == 0:
        k -= 1
    return k


def _matmul(A, B):
    return [[sum((A[i][k] * B[k][j] for k in range(len(B))), Fr(0)) for j in range(len(B[0]))] for i in range(len(A))]


def _const(Hj):
    return [[Fr(c[0]) if c else Fr(0) for c in row] for row in Hj]


def realise(Hs, pad=False):
    """pad=True keeps every row at the full length of its coefficient lists, so that the block sizes do
    not depend on the values of the coefficients (fixed pencils, Corollary 7.3(b))."""
    d = len(Hs)
    r = [1] + [len(Hs[j][0]) for j in range(d)]
    assert r[-1] == 1 and all(len(Hs[j]) == r[j] for j in range(d)), "shapes must be r_(j-1) x r_j with r_0 = r_d = 1"
    phases = []
    for j, Hj in enumerate(Hs):
        rows = []
        for alpha, row in enumerate(Hj):
            e = max((len(c) - 1 if pad else _deg(c)) if c else 0 for c in row)
            rows.append(e + 1)
        k = sum(rows)
        off = [0]
        for t in rows:
            off.append(off[-1] + t)
        E = zeros(r[j], k)
        for alpha in range(r[j]):
            E[alpha][off[alpha]] = Fr(1)
        A = zeros(k)
        for alpha, t in enumerate(rows):
            J = jordan_unipotent(t)
            for i in range(t):
                for l in range(t):
                    A[off[alpha] + i][off[alpha] + l] = J[i][l]
        Gm = zeros(k, r[j + 1])
        for alpha, row in enumerate(Hj):
            for beta, c in enumerate(row):
                for s, v in enumerate(c):
                    if s < rows[alpha]:
                        Gm[off[alpha] + s][beta] = Fr(v)
        phases.append(dict(k=k, rows=rows, off=off, E=E, A=A, G=Gm, H0=_const(Hj)))
    sizes = [ph["k"] for ph in phases]
    po = [0]
    for t in sizes:
        po.append(po[-1] + t)
    D = po[-1]

    def H0prod(a, b):                      # H_a(0) ... H_b(0) for a <= b (0-indexed, inclusive); identity if a > b
        if a > b:
            return eye(r[a])
        P = phases[a]["H0"]
        for t in range(a + 1, b + 1):
            P = _matmul(P, phases[t]["H0"])
        return P
    T = {}                                  # T[(p, j)] : k_p x k_j with X_j block (p, j) = T_pj A_j
    for j in range(d):
        T[(j, j)] = eye(sizes[j])
        for p in range(j):
            T[(p, j)] = _matmul(_matmul(phases[p]["G"], H0prod(p + 1, j - 1)), phases[j]["E"])
    Xs = []
    for j in range(d):
        X = zeros(D)
        Aj = phases[j]["A"]
        for p in range(j + 1):
            B = _matmul(T[(p, j)], Aj)
            for i in range(sizes[p]):
                for l in range(sizes[j]):
                    X[po[p] + i][po[j] + l] = B[i][l]
        Xs.append(X)
    x = [Fr(0)] * D
    for l in range(sizes[0]):
        x[l] = phases[0]["E"][0][l]
    y = [Fr(0)] * D
    for j in range(d):
        yj = _matmul(phases[j]["G"], H0prod(j + 1, d - 1))
        for i in range(sizes[j]):
            y[po[j] + i] = yj[i][0]
    return dict(Xs=Xs, x=x, y=y, D=D, sizes=sizes, offsets=po, phases=phases, T=T, r=r)


def array(Xs, x, y, box):
    """F(n) = sum over W(n) of x^T X_w y on a box, by F-row recursion (exact)."""
    D = len(x)
    R = {}
    F = {}
    for n in sorted(product(*[range(s) for s in box]), key=sum):
        if sum(n) == 0:
            row = list(x)
        else:
            row = [Fr(0)] * D
            for j, X in enumerate(Xs):
                if n[j]:
                    m = list(n); m[j] -= 1
                    prev = R[tuple(m)]
                    for i, v in enumerate(prev):
                        if v:
                            Xi = X[i]
                            for l in range(D):
                                if Xi[l]:
                                    row[l] += v * Xi[l]
        R[n] = row
        F[n] = sum((u * v for u, v in zip(row, y)), Fr(0))
    return F


def eval_chain(Hs, n):
    """Q(n) = H_1(n_1) ... H_d(n_d) evaluated directly."""
    P = [[Fr(1)]]
    for j, Hj in enumerate(Hs):
        M = [[sum((Fr(v) * comb(n[j], s) for s, v in enumerate(c)), Fr(0)) for c in row] for row in Hj]
        P = _matmul(P, M)
    return P[0][0]

# ------------------------------------------------------------------ factorisations


def monomial_to_binomial_1d(coeffs_mono):
    """coefficients of h(n) = sum_k a_k n^k in the binomial basis (exact finite differences)."""
    g = len(coeffs_mono) - 1
    vals = [sum(Fr(a) * t ** k for k, a in enumerate(coeffs_mono)) for t in range(g + 1)]
    out = []
    for s in range(g + 1):
        out.append(sum((-1) ** (s - t) * comb(s, t) * vals[t] for t in range(s + 1)))
    return out


def product_factorisation(fs):
    """Q(n) = prod_j f_j(n_j); f_j in the binomial basis."""
    return [[[list(f)]] for f in fs]


def separable_factorisation(fs):
    """Q(n) = sum_j f_j(n_j), d >= 2:  H_1 = [f_1, 1], H_j = [[1, 0], [f_j, 1]], H_d = [1; f_d]."""
    d = len(fs)
    one, zero = [Fr(1)], [Fr(0)]
    Hs = [[[list(fs[0]), one]]]
    for j in range(1, d - 1):
        Hs.append([[one, zero], [list(fs[j]), one]])
    Hs.append([[one], [list(fs[-1])]])
    return Hs


def tt_factorisation(Q, degs):
    """Exact tensor-train factorisation of the binomial-basis coefficient tensor of Q, with ranks equal to
    the ranks of the sequential unfoldings (row reduction over Q). Returns Hs and the ranks."""
    d = len(degs)
    q = binomial_basis(Q, degs)
    shape = [g + 1 for g in degs]
    # current core: dict from (alpha, s_j, ..., s_d) to coefficient, with alpha in range(rank)
    cur = {(0,) + s: v for s, v in q.items()}
    rank_prev = 1
    Hs, ranks = [], [1]
    for j in range(d - 1):
        rest = list(product(*[range(t) for t in shape[j + 1:]]))
        rows = [(a, s) for a in range(rank_prev) for s in range(shape[j])]
        M = [[cur.get((a, s) + tuple(rr), Fr(0)) for rr in rest] for (a, s) in rows]
        # column space basis by exact row reduction of M^T: M = L R with R = independent rows of M
        basis_rows, coef = _row_basis(M)
        rk = len(basis_rows)
        # H_j[alpha][beta] has binomial coefficients coef over s
        Hj = [[[Fr(0)] * shape[j] for _ in range(rk)] for _ in range(rank_prev)]
        for idx, (a, s) in enumerate(rows):
            for beta in range(rk):
                Hj[a][beta][s] = coef[idx][beta]
        Hs.append(Hj)
        new = {}
        for beta, bi in enumerate(basis_rows):
            for ci, rr in enumerate(rest):
                if M[bi][ci] != 0:
                    new[(beta,) + tuple(rr)] = M[bi][ci]
        cur = new
        rank_prev = rk
        ranks.append(rk)
    Hd = [[[cur.get((a, s), Fr(0)) for s in range(shape[-1])]] for a in range(rank_prev)]
    Hs.append(Hd)
    ranks.append(1)
    return Hs, ranks


def _row_basis(M):
    """Indices of a maximal set of independent rows of M and coefficients expressing every row in them."""
    basis, red = [], []                     # red: reduced copies with pivot columns
    coef_rows = []
    piv_cols = []
    for i, row in enumerate(M):
        v = list(row)
        comb_ = [Fr(0)] * len(basis)
        for t, (pc, rv) in enumerate(zip(piv_cols, red)):
            if v[pc] != 0:
                f = v[pc] / rv[pc]
                v = [a - f * b for a, b in zip(v, rv)]
                comb_[t] = f
        if any(v):
            pc = next(c for c, a in enumerate(v) if a != 0)
            basis.append(i); red.append(v); piv_cols.append(pc)
    # coefficients: solve row_i = sum_t c_t M[basis_t] by expressing via the reduced (triangular) system
    B = [M[b] for b in basis]
    out = []
    for row in M:
        out.append(_solve_comb(B, row))
    return basis, out


def _solve_comb(B, row):
    """c with sum_t c_t B[t] = row (exists by construction), exact least-pivot elimination."""
    k = len(B)
    if k == 0:
        return []
    ncol = len(row)
    # augmented system B^T c = row
    A = [[B[t][c] for t in range(k)] + [row[c]] for c in range(ncol)]
    piv_r = 0
    pos = []
    for col in range(k):
        pr = next((r for r in range(piv_r, ncol) if A[r][col] != 0), None)
        if pr is None:
            continue
        A[piv_r], A[pr] = A[pr], A[piv_r]
        pv = A[piv_r][col]
        A[piv_r] = [a / pv for a in A[piv_r]]
        for r in range(ncol):
            if r != piv_r and A[r][col] != 0:
                f = A[r][col]
                A[r] = [a - f * b for a, b in zip(A[r], A[piv_r])]
        pos.append((piv_r, col))
        piv_r += 1
    c = [Fr(0)] * k
    for r, col in pos:
        c[col] = A[r][-1]
    return c


def dimension_chain(Hs):
    return sum(max(_deg(c) if c else 0 for c in row) + 1 for Hj in Hs for row in Hj)

# ------------------------------------------------------------------ phase-triangular symmetriser


def symmetriser_blocks(R):
    """H_jq = A_j^(-1) C_j T_qj^T for q <= j, with A_j C_j + C_j A_j^T = I (block-diagonal C_j)."""
    ph, T = R["phases"], R["T"]
    d = len(ph)
    Cs, Hb = [], {}
    for j in range(d):
        k = ph[j]["k"]
        C = zeros(k)
        for alpha, t in enumerate(ph[j]["rows"]):
            Cj = lyapunov(jordan_unipotent(t))
            o = ph[j]["off"][alpha]
            for i in range(t):
                for l in range(t):
                    C[o + i][o + l] = Cj[i][l]
        Cs.append(C)
        AinvC = mm(inv(ph[j]["A"]), C)
        for qq in range(j + 1):
            Hb[(j, qq)] = mm(AinvC, tr(T[(qq, j)]))
    return Hb, Cs


def products_with_W(R, W):
    return [mm(X, W) for X in R["Xs"]]


def prefix_factorisation(q, degs):
    """Factorisation with universal cores H_1..H_(d-1) (they enumerate the binomial monomials of the first
    j variables) and all coefficients q_s in H_d. Used for fixed pencils (Corollary 7.3(b)): only y depends
    on the coefficients. q maps exponent tuples s (binomial basis) to coefficients."""
    d = len(degs)
    sizes = [g + 1 for g in degs]
    Hs = []
    r_prev = 1
    for j in range(d - 1):
        r = r_prev * sizes[j]
        Hj = [[[Fr(0)] * sizes[j] for _ in range(r)] for _ in range(r_prev)]
        for a in range(r_prev):
            for s in range(sizes[j]):
                Hj[a][a * sizes[j] + s][s] = Fr(1)
        Hs.append(Hj)
        r_prev = r
    Hd = [[[Fr(0)] * sizes[-1]] for _ in range(r_prev)]
    for s, c in q.items():
        idx = 0
        for sj, m in zip(s[:-1], sizes[:-1]):
            idx = idx * m + sj
        Hd[idx][0][s[-1]] += Fr(c)
    Hs.append(Hd)
    return Hs
