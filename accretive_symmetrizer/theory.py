"""Theorems 5.12-5.14: structure of common accretive symmetrisers (exact helpers)."""
from fractions import Fraction as Fr
from exact_arithmetic.core import zeros, eye, mm, tr, inv, add, scal, is_symmetric, is_pos_def, is_pos_semidef, rank


def is_cas(Ms, W):
    """W is a common accretive symmetriser of Ms: every M_j W symmetric PSD and W + W^T PD (exact)."""
    for M in Ms:
        P = mm(M, W)
        if not (is_symmetric(P) and is_pos_semidef(P)):
            return False
    return is_pos_def(add(W, tr(W)))


def nullspace(A):
    """Exact basis of the right null space of a rational matrix."""
    m = len(A); n = len(A[0]) if m else 0
    R = [list(r) for r in A]
    piv = []
    row = 0
    for col in range(n):
        pr = next((i for i in range(row, m) if R[i][col] != 0), None)
        if pr is None:
            continue
        R[row], R[pr] = R[pr], R[row]
        pv = R[row][col]
        R[row] = [x / pv for x in R[row]]
        for i in range(m):
            if i != row and R[i][col] != 0:
                f = R[i][col]
                R[i] = [a - f * b for a, b in zip(R[i], R[row])]
        piv.append(col)
        row += 1
        if row == m:
            break
    free = [c for c in range(n) if c not in piv]
    basis = []
    for f in free:
        v = [Fr(0)] * n
        v[f] = Fr(1)
        for i, pc in enumerate(piv):
            v[pc] = -R[i][f]
        basis.append(v)
    return basis


def symmetry_subspace(Ms):
    """Basis of L = {W : M_j W symmetric for all j}, as N x N matrices (exact)."""
    N = len(Ms[0])
    rows = []
    for M in Ms:
        for a in range(N):
            for b in range(a + 1, N):
                # (M W)_ab - (M W)_ba = sum_k M_ak W_kb - M_bk W_ka
                r = [Fr(0)] * (N * N)
                for k in range(N):
                    r[k * N + b] += M[a][k]
                    r[k * N + a] -= M[b][k]
                if any(r):
                    rows.append(r)
    B = nullspace(rows) if rows else [[Fr(int(i == j)) for j in range(N * N)] for i in range(N * N)]
    return [[v[i * N:(i + 1) * N] for i in range(N)] for v in B]


def functional_vanishes_on(L, Ys, Ms, Z):
    """sum_j <Y_j, M_j W> + <Z, W + W^T> = 0 for every W in the span of L (exact)."""
    def inner(A, B):
        return sum(a * b for ra, rb in zip(A, B) for a, b in zip(ra, rb))
    for W in L:
        s = sum((inner(Y, mm(M, W)) for Y, M in zip(Ys, Ms)), Fr(0)) + inner(Z, add(W, tr(W)))
        if s != 0:
            return False
    return True


def all_unit_matrices(N):
    out = []
    for a in range(N):
        for b in range(N):
            E = zeros(N)
            E[a][b] = Fr(1)
            out.append(E)
    return out


def d1_symmetriser(T, Nmat, k0):
    """d = 1, M = T (N (+) 0_k0) T^(-1) with N positive stable: W = T (N^(-1) C (+) I) T^T (Theorem 5.12(b))."""
    from accretive_symmetrizer.construct import lyapunov
    C = lyapunov(Nmat)
    core = mm(inv(Nmat), C)
    n = len(Nmat)
    Dm = n + k0
    B = zeros(Dm)
    for i in range(n):
        for j in range(n):
            B[i][j] = core[i][j]
    for i in range(k0):
        B[n + i][n + i] = Fr(1)
    W = mm(mm(T, B), tr(T))
    Mcore = zeros(Dm)
    for i in range(n):
        for j in range(n):
            Mcore[i][j] = Nmat[i][j]
    M = mm(mm(T, Mcore), inv(T))
    return M, W


def staircase_parametrisation_dim(degs):
    """dim L for the staircase family predicted by Theorem 5.13(d): d m (m + 1) / 2."""
    m = 1
    for g in degs:
        m *= g + 1
    return len(degs) * m * (m + 1) // 2


def _rat(x, den=10 ** 12):
    from fractions import Fraction
    import mpmath as mp
    return Fraction(int(mp.nint(x * den)), den)


def kappa_enclosure(S, rel=10 ** -6):
    """Certified enclosure [k_lo, k_hi] of the spectral condition number of a rational symmetric positive
    definite matrix S. Floating point only proposes candidates; every bound is checked exactly:
    S - l I > 0 and u I - S > 0 by exact LDL^T (so lambda_min > l, lambda_max < u), and the Rayleigh
    quotients of rational vectors give lambda_max >= r_max and lambda_min <= r_min. Returns None if a check fails."""
    import mpmath as mp
    mp.mp.dps = 40
    n = len(S)
    E, Q = mp.eigsy(mp.matrix([[mp.mpf(x.numerator) / x.denominator for x in r] for r in S]))
    i_min = min(range(n), key=lambda k: E[k]); i_max = max(range(n), key=lambda k: E[k])
    l = _rat(E[i_min] * (1 - rel)); u = _rat(E[i_max] * (1 + rel))
    I = eye(n)
    if not (is_pos_def(add(S, scal(-l, I))) and is_pos_def(add(scal(u, I), scal(-1, S)))):
        return None

    def rq(k):
        v = [_rat(Q[i, k], 10 ** 15) for i in range(n)]
        Sv = [sum(S[i][j] * v[j] for j in range(n)) for i in range(n)]
        return sum(a * b for a, b in zip(v, Sv)) / sum(a * a for a in v)
    r_min, r_max = rq(i_min), rq(i_max)
    return r_max / r_min, u / l, l, u, r_min, r_max


def rayleigh_bounds(A, k_top=True):
    """Rational Rayleigh quotient of A^T A at a rational approximation of its top (k_top) or bottom
    right singular vector: a certified lower bound for sigma_max^2, or upper bound for sigma_min^2."""
    import mpmath as mp
    mp.mp.dps = 40
    AtA = mm(tr(A), A)
    n = len(AtA)
    E, Q = mp.eigsy(mp.matrix([[mp.mpf(x.numerator) / x.denominator for x in r] for r in AtA]))
    k = max(range(n), key=lambda t: E[t]) if k_top else min(range(n), key=lambda t: E[t])
    v = [_rat(Q[i, k], 10 ** 15) for i in range(n)]
    Av = [sum(AtA[i][j] * v[j] for j in range(n)) for i in range(n)]
    return sum(a * b for a, b in zip(v, Av)) / sum(a * a for a in v)
