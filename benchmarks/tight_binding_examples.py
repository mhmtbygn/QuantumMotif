"""Exact tight-binding examples (release 1.3.3): symmetry- and interference-induced zeros.

Levels are on-site energies (H0 diagonal), couplings are hopping matrices, probes are site vectors, and the
energy lies outside the hull of the levels, so every one-coupling instance is in the definite regime of
Theorem 3.1 and is decided by a certificate that the independent verifier checks. The two-coupling SSH array
is sign-balanced (Proposition 6.1) and is compared exactly with its closed-form zero set on a box.
No example belongs to an undecidable regime. Writes results/tight_binding_examples.json.
Run:  python benchmarks/tight_binding_examples.py
"""
import json, os, sys
from fractions import Fraction as Fr
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from exact_arithmetic.gauss import G
from exact_arithmetic.core import multi_coeffs
from certified_verification.certificate import certify
from certified_verification.verify_certificate import verify


def zeros_(n, k=None):
    return [[0] * n for _ in range(k or n)]


def chain(hops, n):
    V = zeros_(n)
    for (i, j), t in hops.items():
        V[i][j] = t
        V[j][i] = t.conj() if isinstance(t, G) else t
    return V


def e(i, n):
    v = [0] * n; v[i] = 1; return v


def one_coupling_cases():
    cases = []
    n = 6                                          # SSH chain, t1 = 1 (intra), t2 = 2 (inter), on-site 0
    ssh = chain({(0, 1): 1, (1, 2): 2, (2, 3): 1, (3, 4): 2, (4, 5): 1}, n)
    cases.append(("SSH chain, 6 sites, t1 = 1, t2 = 2, end to end", dict(H0=[0] * n, z=4, V=ssh, a=e(0, n), b=e(5, n)),
                  "symmetry (bipartite) and distance"))
    cases.append(("SSH chain, 6 sites, return amplitude at the edge", dict(H0=[0] * n, z=4, V=ssh, a=e(0, n), b=e(0, n)),
                  "symmetry (bipartite)"))
    for name, t43, mech in (("Aharonov-Bohm diamond, flux 0", 1, "symmetry (bipartite)"),
                            ("Aharonov-Bohm diamond, flux pi", -1, "destructive interference (Aharonov-Bohm caging)"),
                            ("Aharonov-Bohm diamond, flux pi/2", G(0, 1), "symmetry (bipartite); partial interference")):
        V = chain({(0, 1): 1, (1, 2): 1, (0, 3): 1, (3, 2): t43}, 4)
        cases.append((name + ", opposite corners", dict(H0=[0] * 4, z=2, V=V, a=e(0, 4), b=e(2, 4)), mech))
    n = 5                                          # Anderson chain: rational disorder, hopping 1
    lev = [Fr(1, 3), Fr(-1, 2), Fr(3, 4), Fr(-1, 5), Fr(2, 7)]
    V = chain({(i, i + 1): 1 for i in range(n - 1)}, n)
    cases.append(("Anderson chain, 5 sites, rational disorder, end to end", dict(H0=lev, z=3, V=V, a=e(0, n), b=e(4, n)), "distance"))
    cases.append(("Anderson chain, 5 sites, extended probes", dict(H0=lev, z=3, V=V, a=[1, -1, 1, -1, 1], b=[1, 2, 0, -1, 1]),
                  "generic case"))
    return cases


def ssh_two_couplings(box=14):
    """SSH chain with the intra-cell (V1) and inter-cell (V2) hoppings as two couplings, end to end. Every walk
    from site 1 to site 6 crosses each bond an odd number of times, so it uses an odd number n1 >= 3 of intra
    steps and an even number n2 >= 2 of inter steps, and every such pair occurs; all weights are positive
    (sign-balanced pencil), so F(n1, n2) != 0 exactly when n1 is odd, n1 >= 3, n2 is even and n2 >= 2."""
    n = 6
    V1 = chain({(0, 1): 1, (2, 3): 1, (4, 5): 1}, n)
    V2 = chain({(1, 2): 2, (3, 4): 2}, n)
    F = multi_coeffs([Fr(0)] * n, [V1, V2], Fr(4), e(0, n), e(5, n), (box, box))
    pred = {k: (k[0] % 2 == 1 and k[0] >= 3 and k[1] % 2 == 0 and k[1] >= 2) for k in F}
    agree = all((F[k] != 0) == pred[k] for k in F)
    return dict(box=[box, box], nonzero=sum(1 for k in F if F[k] != 0), agree_with_closed_form=agree)


def run():
    out = []
    for name, inst, mech in one_coupling_cases():
        c = certify(inst)
        out.append(dict(system=name, regime=c["regime"], zero_set=c["zero_set"], verifier=verify(c), mechanism=mech))
    res = dict(one_coupling=out, ssh_two_couplings=ssh_two_couplings())
    json.dump(res, open(os.path.join(ROOT, "results", "tight_binding_examples.json"), "w"), indent=1, default=str)
    return res


if __name__ == "__main__":
    r = run()
    for x in r["one_coupling"]:
        print(x["system"], "|", x["regime"], "|", x["zero_set"], "|", x["verifier"])
    print(r["ssh_two_couplings"])
