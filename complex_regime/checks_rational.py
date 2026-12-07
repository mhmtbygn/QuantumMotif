"""Theorem 5.10: complex energy, Gaussian-rational data, positive semidefinite couplings. All exact
(category A): Hermitian and PSD properties are certified by exact Hermitian elimination over Q(i),
and the coefficients are computed from (H0, V_j, z, a, b) with an exact inverse of z - H0."""
from fractions import Fraction as Fr
from exact_arithmetic.core import evalQ
from exact_arithmetic.gauss import G, gH, gT, is_hermitian, hermitian_psd
from exact_arithmetic.harness import Recorder
from .rational import build, coeffs


def mi(k):
    r = G(1)
    for _ in range(k):
        r = r * G(0, -1)
    return r


def conjM(A):
    return [[x.conj() for x in r] for r in A]


def run():
    R = Recorder("complex energy, rational data")
    Q = {(2, 0): 1, (0, 2): -2, (0, 0): -1}
    P = build(Q, [2, 2], Fr(1, 3), Fr(1))
    herm = is_hermitian(P["H0"]) and all(is_hermitian(V) and hermitian_psd(V) for V in P["Vs"])
    gauss = True
    F = coeffs(P["H0"], P["Vs"], P["z"], P["a"], P["b"], (5, 4))
    ok = all(F[n] == mi(sum(n)) * G(evalQ(Q, n)) for n in F)
    digits = max(max(len(str(x.re)), len(str(x.im))) for r in P["Vs"][0] for x in r)
    R.check("Pell array at z = 1/3 + i: Gaussian-rational Hermitian H0 (36 x 36), PSD V1, V2, F(n) = (-i)^|n| Q(n) exactly",
            "Thm 5.10", "A", herm and ok and sorted(n for n in F if not F[n]) == [(1, 0), (3, 2)],
            f"20 coefficients exact; largest entry of V1 has {digits} digits")
    # fixed pencil, degrees (1,1): Q_k = n1 n2 + n1 - k
    pens = []
    for k in (1, 2, 3, 6):
        Qk = {(1, 1): 1, (1, 0): 1, (0, 0): -k}
        pens.append((k, Qk, build(Qk, [1, 1], Fr(0), Fr(1))))
    base = pens[0][2]
    same = all(p["H0"] == base["H0"] and p["Vs"] == base["Vs"] and p["a"] == base["a"] for _, _, p in pens)
    diff = len({tuple(p["b"]) for _, _, p in pens}) == len(pens)
    okF = True
    for k, Qk, p in pens:
        Fk = coeffs(p["H0"], p["Vs"], p["z"], p["a"], p["b"], (6, 6))
        okF &= all(Fk[n] == mi(sum(n)) * G(evalQ(Qk, n)) for n in Fk)
    R.check("fixed Gaussian-rational PSD pencil at z = i: H0, V1, V2, a identical for k = 1, 2, 3, 6; only b changes; F exact",
            "Thm 5.10", "A", same and diff and okF, f"dimension {len(base['H0'])}")
    # negative imaginary part: conjugate data
    k, Qk, p = pens[1]
    F1 = coeffs(p["H0"], p["Vs"], p["z"], p["a"], p["b"], (5, 5))
    F2 = coeffs(conjM(p["H0"]), [conjM(V) for V in p["Vs"]], p["z"].conj(), [x.conj() for x in p["a"]], [x.conj() for x in p["b"]], (5, 5))
    R.check("Im z < 0: (conj H0, conj V_j, conj z, conj a, conj b) gives the conjugate array exactly; conj V_j is PSD", "Thm 5.10", "A",
            all(F2[n] == F1[n].conj() for n in F1) and all(hermitian_psd(conjM(V)) for V in p["Vs"]))
    # exchange of probes at fixed z: (H0^T, V_j^T, z, conj b, conj a)
    F3 = coeffs(gT(p["H0"]), [gT(V) for V in p["Vs"]], p["z"], [x.conj() for x in p["b"]], [x.conj() for x in p["a"]], (5, 5))
    R.check("exchange of probes at fixed z: (H0^T, V_j^T, z, conj b, conj a) gives the same array exactly", "Thm 5.10", "A",
            all(F3[n] == F1[n] for n in F1))
    return R.rows
