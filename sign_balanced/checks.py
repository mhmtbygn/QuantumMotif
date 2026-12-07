"""Proposition 6.1: sign-balanced pencils. Exact comparison of the zero set of F with the set of
multi-indices that carry no path of nonzero weight (category A)."""
import random
from fractions import Fraction as Fr
from itertools import product
from exact_arithmetic.core import multi_coeffs, resolvent_diag
from exact_arithmetic.harness import Recorder


def path_support(H0, Vs, z, a, b, shape):
    R = resolvent_diag(H0, z)
    n = len(H0)
    start = {i for i in range(n) if R[i] * a[i] != 0}
    reach = {}
    for idx in sorted(product(*[range(s) for s in shape]), key=sum):
        if sum(idx) == 0:
            reach[idx] = set(start)
        else:
            S = set()
            for j, V in enumerate(Vs):
                if idx[j]:
                    m = list(idx); m[j] -= 1
                    for i in reach[tuple(m)]:
                        S |= {l for l in range(n) if V[i][l] != 0}
            reach[idx] = S
    return {idx for idx, S in reach.items() if any(b[l] != 0 for l in S)}


def random_balanced(rng, n, d, indefinite):
    sigma = [rng.choice([-1, 1]) for _ in range(n)]
    if indefinite:
        k = rng.randint(1, n - 1)
        H0 = [Fr(rng.randint(-6, -1)) for _ in range(k)] + [Fr(rng.randint(1, 6)) for _ in range(n - k)]
        block = [0] * k + [1] * (n - k)
    else:
        H0 = [Fr(rng.randint(-6, -1)) for _ in range(n)]
        block = [0] * n
    R = resolvent_diag(H0, 0)
    Vs = []
    for _ in range(d):
        V = [[Fr(0)] * n for _ in range(n)]
        for i in range(n):
            for l in range(i, n):
                if block[i] != block[l] or rng.random() < 0.45:
                    continue
                # sign of (V R0)_{il} sigma_i sigma_l must be >= 0, R0 has the sign of the block
                s = sigma[i] * sigma[l] * (1 if R[l] > 0 else -1)
                V[i][l] = V[l][i] = Fr(s * rng.randint(1, 3))
        Vs.append(V)
    a = [Fr(sigma[i] * (1 if R[i] > 0 else -1) * rng.randint(0, 2)) for i in range(n)]
    b = [Fr(sigma[i] * rng.randint(0, 2)) for i in range(n)]
    return H0, Vs, Fr(0), a, b


def run():
    Rec = Recorder("sign-balanced pencils")
    rng = random.Random(61)
    ok = 0
    for t in range(24):
        n, d = rng.randint(3, 6), rng.randint(1, 3)
        H0, Vs, z, a, b = random_balanced(rng, n, d, t % 2 == 1)
        shape = tuple([7, 6, 5][:d])
        F = multi_coeffs(H0, Vs, z, a, b, shape)
        supp = {k for k, v in F.items() if v != 0}
        ok += supp == path_support(H0, Vs, z, a, b, shape)
    Rec.check("24 sign-balanced pencils (12 definite, 12 indefinite direct sums), one to three couplings: "
              "F(n) = 0 exactly when no path of nonzero weight exists", "Prop 6.1", "A", ok == 24, f"{ok}/24")
    return Rec.rows
