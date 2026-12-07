"""Category B: certificates of Theorem 3.1(f) and Theorem 4.8(d) produced by certificate.py and accepted by
the independent verifier verify_certificate.py. Implementation domain: rational levels and energy,
rational or Gaussian-rational couplings and probes."""
import json, os
from fractions import Fraction as Fr
from exact_arithmetic.gauss import G
from exact_arithmetic.harness import Recorder
from .certificate import certify
from .verify_certificate import verify

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results", "certificates")

CASES = [
    ("near-degenerate roots, eps = 1e-8", dict(H0=[-1, -1], z=0, V=[[1 + Fr(1, 10 ** 8), 0], [0, 1]], a=[1, 1], b=[1, 1]), []),
    ("near-degenerate roots, eps = 1e-16", dict(H0=[-1, -1], z=0, V=[[1 + Fr(1, 10 ** 16), 0], [0, 1]], a=[1, 1], b=[1, 1]), []),
    ("near-degenerate roots, eps = 1e-24", dict(H0=[-1, -1], z=0, V=[[1 + Fr(1, 10 ** 24), 0], [0, 1]], a=[1, 1], b=[1, 1]), []),
    ("sign-change bound attained, beta = (1,-6,15)", dict(H0=[-1, -1, -1], z=0, V=[[3, 0, 0], [0, 2, 0], [0, 0, 1]], a=[1, 1, 1], b=[1, -6, 15]), [2, 4]),
    ("close roots, weights of opposite sign", dict(H0=[-1, -1], z=0, V=[[1 + Fr(1, 10 ** 6), 0], [0, 1]], a=[1, 1], b=[1, -1]), [0]),
    ("small nonzero weight 1e-30", dict(H0=[-1, -1], z=0, V=[[2, 0], [0, 1]], a=[1, 1], b=[Fr(1, 10 ** 30), -1]), []),
    ("complex weights, Re and Im with different sign patterns", dict(H0=[-1, -1, -1], z=0, V=[[3, 0, 0], [0, 2, 0], [0, 0, 1]], a=[1, 1, 1], b=[G(1, 1), G(-6, 1), G(15, 1)]), []),
    ("complex weights with common zeros", dict(H0=[-1, -1, -1], z=0, V=[[3, 0, 0], [0, 2, 0], [0, 0, 1]], a=[1, 1, 1], b=[G(1, 1), G(-6, -6), G(15, 15)]), [2, 4]),
    ("negative definite resolvent", dict(H0=[2, 3, 5], z=0, V=[[1, 1, 0], [1, 0, 2], [0, 2, -1]], a=[1, 0, 1], b=[0, 1, 1]), None),
    ("singular coupling", dict(H0=[-1, -1, -1], z=0, V=[[0, 0, 0], [0, 1, 0], [0, 0, -2]], a=[2, 1, 1], b=[3, 1, 1]), []),
    ("zero coupling (both classes vanish)", dict(H0=[-1, -1], z=0, V=[[0, 0], [0, 0]], a=[1, 2], b=[1, 2]),
     ["all n >= 2 with n = 0 mod 2", "all n >= 1 with n = 1 mod 2"]),
    ("odd class vanishes identically", dict(H0=[-1, -1], z=0, V=[[2, 0], [0, -2]], a=[1, 1], b=[1, 1]), ["all n >= 1 with n = 1 mod 2"]),
    ("rank-one PSD coupling, indefinite resolvent", dict(H0=[-1, 1, 2], z=0, V=[[1, 1, 0], [1, 1, 0], [0, 0, 0]], a=[1, 1, 1], b=[1, -1, 2]),
     [1, "all n >= 2 with n = 0 mod 2", "all n >= 3 with n = 1 mod 2"]),
    ("positive definite coupling, indefinite resolvent", dict(H0=[-1, 1, 2], z=0, V=[[2, 1, 0], [1, 2, 1], [0, 1, 2]], a=[1, 2, 1], b=[1, -1, 3]), None),
    ("Gaussian-rational PSD coupling, indefinite resolvent", dict(H0=[-2, -1, 1, 3], z=0,
     V=[[2, G(1, 1), 0, 0], [G(1, -1), 1, 0, 0], [0, 0, 1, G(0, 1)], [0, 0, G(0, -1), 1]], a=[1, G(0, 1), 1, 2], b=[G(1, -1), 1, -1, 1]), None),
]


def run():
    R = Recorder("certified verification")
    os.makedirs(OUT, exist_ok=True)
    for k, (name, inst, expect) in enumerate(CASES):
        cert = certify(inst)
        path = os.path.join(OUT, f"certificate_{k + 1:02d}.json")
        json.dump(cert, open(path, "w"), indent=1)
        ok = verify(json.load(open(path)))
        if expect is not None:
            ok &= cert["zero_set"] == expect
        R.check(f"certificate {k + 1:02d}: {name}", "Thm 3.1(f)" if cert["regime"] == "definite" else "Thm 4.8(d)", "B", ok,
                f"zero set {cert['zero_set']}; regime {cert['regime']}; accepted by the independent verifier")
    # tamper tests: every forged certificate must be rejected
    import copy
    forged = []
    c4 = certify(CASES[3][1])
    t = copy.deepcopy(c4); t["classes"]["0"]["components"]["re"]["zeros"] = [2]; forged.append(("one zero removed from a component", t))
    t = copy.deepcopy(c4); t["zero_set"] = []; forged.append(("final zero set replaced by the empty set", t))
    t = copy.deepcopy(c4); del t["classes"]["0"]; t["zero_set"] = []; forged.append(("a parity class deleted", t))
    t = copy.deepcopy(c4); t["classes"]["0"]["zeros_m"] = []; forged.append(("class zero list emptied", t))
    c1 = certify(CASES[0][1])
    t = copy.deepcopy(c1); t["classes"]["0"]["components"]["re"]["signs"] = [1, -1]; forged.append(("false sign pattern", t))
    c13 = certify(CASES[12][1])
    t = copy.deepcopy(c13); t["exceptional_orders"] = []; t["exceptional_values"] = []; forged.append(("exceptional orders omitted", t))
    # shortened sign list hiding a true zero at n = 22 (c_n = 2^n - 4^11)
    cz = certify(dict(H0=[-1, -1], z=0, V=[[2, 0], [0, 1]], a=[1, 1], b=[1, -4 ** 11]))
    t = copy.deepcopy(cz); cp = t["classes"]["0"]["components"]["re"]
    cp.update(signs=[1], sigma=0, zeros=[], mstar=-1, checked_upto=-1); t["classes"]["0"]["zeros_m"] = []; t["zero_set"] = []
    forged.append(("shortened sign list hiding the zero at n = 22", t))
    # location bound at A = 1 claimed as -1 (true zero at n = 2 for c_n = 2^n/4 - 1)
    ca = certify(dict(H0=[-1, -1], z=0, V=[[2, 0], [0, 1]], a=[1, 1], b=[Fr(1, 4), -1]))
    t = copy.deepcopy(ca); cp = t["classes"]["0"]["components"]["re"]
    cp.update(intervals=[["3", "4"], ["1/2", "1"]], mstar=-1, checked_upto=-1, zeros=[]); t["classes"]["0"]["zeros_m"] = []; t["zero_set"] = []
    forged.append(("location bound understated at A = 1, hiding the zero at n = 2", t))
    # algebraic data (Proposition 8.1): certificates written to file and checked by the verifier run as a
    # separate process in isolated mode (standard library only)
    import subprocess, sys
    from .algebraic import certify_algebraic
    from .adversarial import ALG_CASES
    vpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "verify_certificate.py")
    for k, (name, inst, expect) in enumerate(ALG_CASES):
        cert = certify_algebraic(inst)
        path = os.path.join(OUT, f"algebraic_certificate_{k + 1:02d}.json")
        json.dump(cert, open(path, "w"), indent=1)
        ipath = os.path.join(OUT, f"algebraic_instance_{k + 1:02d}.json")
        json.dump(inst, open(ipath, "w"), indent=1)
        res = subprocess.run([sys.executable, "-I", vpath, path, ipath], capture_output=True, text=True, cwd="/")
        ok = res.returncode == 0 and "CERTIFICATE VALID" in res.stdout and cert["zero_set"] == expect
        R.check(f"algebraic certificate {k + 1:02d}: {name}", "Prop 8.1", "B", ok,
                f"zero set {cert['zero_set']}; verifier run as an isolated process, instance compared with a separate file")
    R.check("true zero sets of the two adversarial instances found: n = 22 and n = 2", "Thm 3.1(f)", "B",
            cz["zero_set"] == [22] and ca["zero_set"] == [2] and verify(cz) and verify(ca))
    for name, t in forged:
        R.check(f"forged certificate rejected: {name}", "Thm 3.1(f)", "B", not verify(json.loads(json.dumps(t))))
    return R.rows
