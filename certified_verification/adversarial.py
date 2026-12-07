"""Adversarial, mutation and property-based tests of the independent verifier (Proposition 8.2).

Category B. Every forged certificate must be rejected, every genuine certificate accepted, and no mutated
certificate may be accepted unless its claimed zero set and instance are those of the genuine one.
Line coverage of verify_certificate.py is measured with sys.settrace (standard library only)."""
import copy
import json
import os
import random
import sys
from fractions import Fraction as Fr
from exact_arithmetic.harness import Recorder
from .certificate import certify
from .algebraic import certify_algebraic
from . import verify_certificate as VC
from .checks import CASES
from exact_arithmetic.gauss import G

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")

ALG_CASES = [
    ("Q(sqrt 2), zero at n = 3", dict(minpoly=["1", "0", "-2"], H0=[["-1", "0"], ["-2", "-1"]], z=["0", "0"],
                                      V=[[["2", "0"], ["0", "0"]], [["0", "0"], ["2", "1"]]],
                                      a=[["1", "0"], ["1", "0"]], b=[["1", "1"], ["-32", "-24"]]), [3]),
    ("Q(sqrt 5), sign-change bound attained", dict(minpoly=["1", "0", "-5"], H0=[["-1", "0"]] * 3, z=["0", "0"],
                                                   V=[[["3", "0"], ["0", "0"], ["0", "0"]], [["0", "0"], ["2", "0"], ["0", "0"]],
                                                      [["0", "0"], ["0", "0"], ["1", "0"]]],
                                                   a=[["1", "0"]] * 3, b=[["1", "1"], ["-6", "-6"], ["15", "15"]]), [2, 4]),
    ("cubic field x^3 - 3x + 1, non-diagonal coupling", dict(minpoly=["1", "0", "-3", "1"], H0=[["-1", "0", "-1"], ["-3", "-1", "0"]],
                                                         z=["0", "0", "0"], V=[[["1", "1", "0"], ["1", "0", "0"]], [["1", "0", "0"], ["2", "0", "1"]]],
                                                         a=[["1", "0", "0"], ["0", "1", "0"]], b=[["1", "0", "0"], ["-1", "0", "1"]]), []),
]
NOT_COVERED = dict(minpoly=["1", "0", "-2"], H0=[["0", "1"], ["-3", "0"]], z=["0", "0"],
                   V=[[["1", "0"], ["0", "0"]], [["0", "0"], ["1", "0"]]], a=[["1", "0"], ["1", "0"]], b=[["1", "0"], ["1", "0"]])


EDGE_GENUINE = [
    ("algebraic data, one parity class identically zero",
     dict(minpoly=["1", "0", "-2"], H0=[["-1", "0"], ["-1", "0"]], z=["0", "0"],
          V=[[["1", "0"], ["0", "0"]], [["0", "0"], ["-1", "0"]]], a=[["1", "0"], ["1", "0"]], b=[["1", "0"], ["1", "0"]])),
    ("algebraic data with purely irrational coefficients (pivoting in the norm)",
     dict(minpoly=["1", "0", "-2"], H0=[["-1", "0"], ["-1", "0"]], z=["0", "0"],
          V=[[["2", "0"], ["0", "0"]], [["0", "0"], ["1", "0"]]], a=[["1", "0"], ["1", "0"]], b=[["0", "1"], ["0", "-8"]])),
]
EDGE_GENUINE_RATIONAL = [
    ("complex probes, real part identically zero", dict(H0=[-1, -2], z=0, V=[[1, 1], [1, 2]], a=[G(0, 1), G(0, 1)], b=[1, -1])),
]


def structural_cases():
    """Malformed or inconsistent inputs aimed at individual rejection branches of the verifier (coverage);
    reported separately from the 34 forged certificates of the 24 classes."""
    c4 = certify(CASES[3][1])
    calg = certify_algebraic(ALG_CASES[0][1])
    comp = lambda c, r="0", part="re": c["classes"][r]["components"][part]
    S = []
    t = copy.deepcopy(c4); cp = comp(t); cp["p"] = ["1"] + ["0"] * 12; cp["L"] = 12
    S.append(("recurrence order above the bound", t, None))
    t = copy.deepcopy(c4); comp(t)["zeros"] = "x"
    S.append(("zero list not a list", t, None))
    S.append(("certificate not an object", None, "[1, 2]"))
    t = copy.deepcopy(c4); t["instance"]["extra"] = 1; rehash(t)
    S.append(("unexpected instance field", t, None))
    t = copy.deepcopy(c4); t["exceptional_orders"] = "0"
    S.append(("exceptional orders not a list", t, None))
    t = copy.deepcopy(c4); t["classes"]["0"]["components"]["re"] = 5
    S.append(("component not an object", t, None))
    t = copy.deepcopy(c4); comp(t)["checked_upto"] = 10 ** 7
    S.append(("exact range above the hard limit", t, None))
    t = copy.deepcopy(c4); t["instance"]["H0"] = ["-1", "1", "1"]; t["instance"]["V"] = [[["1", "0"], ["0", "0"], ["0", "0"]], [["0", "0"], ["-1", "0"], ["0", "0"]], [["0", "0"], ["0", "0"], ["1", "0"]]]; rehash(t)
    S.append(("indefinite resolvent with indefinite coupling", t, None))
    t = copy.deepcopy(c4); t["instance"]["H0"] = ["-1", "1", "1"]; t["instance"]["V"] = [[["0", "0"], ["1", "0"], ["0", "0"]], [["1", "0"], ["0", "0"], ["0", "0"]], [["0", "0"], ["0", "0"], ["0", "0"]]]; rehash(t)
    S.append(("indefinite resolvent, coupling with zero pivot and nonzero row", t, None))
    t = copy.deepcopy(c4); t["instance"]["H0"] = ["-1", "1", "1"]; t["instance"]["V"] = [[["1", "0"], ["2", "0"], ["0", "0"]], [["0", "0"], ["1", "0"], ["0", "0"]], [["0", "0"], ["0", "0"], ["1", "0"]]]; rehash(t)
    S.append(("indefinite resolvent, coupling not Hermitian", t, None))
    t = copy.deepcopy(c4); t["exceptional_orders"] = [0, 1]; t["exceptional_values"] = t["exceptional_values"] + [["0", "0"]]
    t["classes"]["1"]["start"] = 3
    S.append(("exceptional orders inconsistent with the regime", t, None))
    S.append(("non-finite constant NaN in JSON", None, json.dumps(c4).replace('"mstar": ', '"mstar": NaN, "y": ', 1)))
    t = copy.deepcopy(calg); t["instance"]["minpoly"] = ["2", "0", "-4"]; rehash(t)
    S.append(("algebraic: minimal polynomial not monic", t, None))
    t = copy.deepcopy(calg); t["instance"]["minpoly"] = ["1", "-2", "1"]; rehash(t)
    S.append(("algebraic: minimal polynomial not squarefree", t, None))
    t = copy.deepcopy(calg); t["instance"]["minpoly"] = ["1", "0", "1"]; rehash(t)
    S.append(("algebraic: field not totally real", t, None))
    t = copy.deepcopy(calg); t["instance"]["minpoly"] = ["1"]; rehash(t)
    S.append(("algebraic: field of degree zero", t, None))
    t = copy.deepcopy(calg); t["instance"]["H0"][0] = ["0", "0"]; rehash(t)
    S.append(("algebraic: level equal to the energy", t, None))
    t = copy.deepcopy(calg); t["instance"]["H0"][0] = ["1", "1"]; rehash(t)
    S.append(("algebraic: conjugates of different signs", t, None))
    t = copy.deepcopy(calg); t["instance"]["extra"] = 1; rehash(t)
    S.append(("algebraic: unexpected instance field", t, None))
    t = copy.deepcopy(calg); t["instance"]["V"][0][1] = ["1", "0"]; rehash(t)
    S.append(("algebraic: coupling not symmetric", t, None))
    t = copy.deepcopy(calg); t["regime"] = "definite"
    S.append(("algebraic: wrong regime label", t, None))
    t = copy.deepcopy(calg); t["embeddings"] = t["embeddings"][:1]
    S.append(("algebraic: missing embedding", t, None))
    t = copy.deepcopy(calg); t["exceptional_orders"] = [0, 1]
    S.append(("algebraic: wrong exceptional orders", t, None))
    t = copy.deepcopy(calg); t["classes"]["0"]["start"] = 1
    S.append(("algebraic: wrong class start", t, None))
    t = copy.deepcopy(calg); t["classes"]["0"]["components"] = {"re": {}}
    S.append(("algebraic: wrong component name", t, None))
    t = copy.deepcopy(calg); t["classes"]["0"]["components"]["norm"]["checked_upto"] = 10 ** 7
    S.append(("algebraic: exact range above the hard limit", t, None))
    t = copy.deepcopy(calg); t["instance"]["z"] = ["0", "0", "0"]; rehash(t)
    S.append(("algebraic: field element with wrong number of coordinates", t, None))
    return S


def rehash(c):
    c["instance_sha256"] = VC.digest(c["instance"])
    return c


def _txt(c):
    return json.dumps(c)


def domain_forgery_cases():
    # Both certificates have consistent digests and unchanged, apparently plausible zero claims.
    # The first probes an invariant direction, hiding the non-Hermitian off-diagonal entry.
    c = certify(dict(H0=[-1,-1], z=0, V=[[1,0],[0,1]], a=[1,0], b=[1,0]))
    c["instance"]["V"][0][1] = ["1","0"]
    rehash(c)
    # In Q[t]/(t(t-1)), t is a nonzero zero divisor, with norm zero.
    # A forged certificate can falsely claim all n>=1 vanish.
    t = certify_algebraic(dict(minpoly=["1","0","-2"], H0=[["-1","0"]], z=["0","0"],
                              V=[[["0","0"]]], a=[["1","0"]], b=[["1","0"]]))
    t["instance"]["minpoly"] = ["1","-1","0"]
    t["instance"]["V"][0][0] = ["0","1"]
    t["embeddings"] = [["-1","0"],["0","2"]]
    rehash(t)
    return [("non-Hermitian coupling in definite regime", c), ("reducible number-field polynomial", t)]


def scenarios():
    c4 = certify(CASES[3][1])                    # zero set [2, 4]
    c13 = certify(CASES[12][1])                  # semidefinite coupling, exceptional orders 0, 1
    cz = certify(dict(H0=[-1, -1], z=0, V=[[2, 0], [0, 1]], a=[1, 1], b=[1, -4 ** 11]))     # zero at n = 22
    calg = certify_algebraic(ALG_CASES[0][1])
    comp = lambda c, r="0", part="re": c["classes"][r]["components"][part]
    S = []

    def add(name, cert=None, text=None, expected=None):
        S.append((name, cert, text, expected))
    t = copy.deepcopy(c4); cp = comp(t); [cp[k].pop() for k in ("intervals", "weights", "signs")]; cp["L"] -= 1
    add("missing root (interval, weight and sign of one root removed)", t)
    t = copy.deepcopy(c4); cp = comp(t); l, u = Fr(cp["intervals"][0][0]), Fr(cp["intervals"][0][1]); cp["intervals"][0] = [str(u + 1), str(u + 2)]
    add("wrong isolating interval", t)
    t = copy.deepcopy(c4); cp = comp(t); cp["intervals"][1] = list(cp["intervals"][0])
    add("overlapping isolating intervals", t)
    t = copy.deepcopy(c4); cp = comp(t); p = [Fr(x) for x in cp["p"]]; q = p + [Fr(0)]
    q = [a - 7 * b for a, b in zip(q, [Fr(0)] + p)]; cp["p"] = [str(x) for x in q]; cp["L"] += 1
    add("wrong minimal polynomial (multiplied by t - 7)", t)
    t = copy.deepcopy(c4); cp = comp(t); cp["p"][1] = str(Fr(cp["p"][1]) + 1)
    add("wrong recurrence coefficient", t)
    t = copy.deepcopy(c4); cp = comp(t); cp["signs"][0] = -cp["signs"][0]
    add("wrong weight sign", t)
    t = copy.deepcopy(c4); cp = comp(t); cp["signs"] = cp["signs"][:-1]
    add("missing weight sign", t)
    t = copy.deepcopy(c4); t["classes"]["0"]["components"]["re"] = dict(kind="zero", L=0, zeros="all")
    t["classes"]["0"]["zeros_m"] = "all"; t["zero_set"] = ["all n >= 2 with n = 0 mod 2"]
    add("fake eventual vanishing of a class", t)
    t = copy.deepcopy(c4); del t["classes"]["1"]
    add("missing parity class", t)
    t = copy.deepcopy(c4); del t["classes"]["0"]["components"]["im"]
    add("missing imaginary component", t)
    t = copy.deepcopy(c13); t["exceptional_orders"] = [0]; t["exceptional_values"] = t["exceptional_values"][:1]
    add("missing exceptional order", t)
    t = copy.deepcopy(c4); cp = comp(t); cp.update(mstar=0, checked_upto=0, zeros=[0]); t["classes"]["0"]["zeros_m"] = [0]; t["zero_set"] = [2]
    add("wrong upper bound (location bound understated, zero at n = 4 hidden)", t)
    t = copy.deepcopy(c4); cp = comp(t); cp["rho_lo"] = str(Fr(cp["rho_lo"]) * 2)
    add("wrong lower bound for the dominant ratio", t)
    t = copy.deepcopy(c4); t["zero_set"] = t["zero_set"][:-1]
    add("truncated zero set", t)
    t = copy.deepcopy(c4); t["zero_set"] = t["zero_set"] + [6]; cp = comp(t); cp["zeros"] = cp["zeros"] + [2]
    t["classes"]["0"]["zeros_m"] = t["classes"]["0"]["zeros_m"] + [2]
    add("added fake zero", t)
    t = copy.deepcopy(cz); cp = comp(t)
    cp.update(signs=[1], sigma=0, zeros=[], mstar=-1, checked_upto=-1); t["classes"]["0"]["zeros_m"] = []; t["zero_set"] = []
    add("hidden real zero at n = 22 (shortened sign list)", t)
    t = copy.deepcopy(c4); t["instance"]["V"][0][0] = ["4", "0"]; rehash(t)
    add("wrong input matrix (consistent digest, compared with the supplied instance)", t, expected=c4["instance"])
    t = copy.deepcopy(c4); t["version"] = 1
    add("corrupted metadata: version", t)
    t = copy.deepcopy(c4); t["instance_sha256"] = "0" * 64
    add("corrupted metadata: instance digest", t)
    t = copy.deepcopy(c4); t["format"] = "other"
    add("corrupted metadata: format", t)
    txt = _txt(c4)
    add("duplicate JSON keys", text='{"zero_set": [], ' + txt[1:])
    for bad in ("1.5", "abc", "+1", "1/-2"):
        t = copy.deepcopy(c4); comp(t)["p"][1] = bad
        add(f"invalid rational {bad!r}", t)
    add("floating-point number in JSON", text=txt.replace('"mstar": ', '"mstar": 1.5, "x": ', 1))
    t = copy.deepcopy(c4); comp(t)["h"][0] = "1/0"
    add("zero denominator", t)
    t = copy.deepcopy(c4); t["instance"]["V"] = t["instance"]["V"][:-1]; rehash(t)
    add("wrong dimension: V not square", t)
    t = copy.deepcopy(c4); t["instance"]["a"] = t["instance"]["a"][:-1]; rehash(t)
    add("wrong dimension: probe too short", t)
    t = copy.deepcopy(calg); t["instance"]["H0"][1] = ["0", "1"]; rehash(t)
    add("algebraic data outside the totally definite class", t)
    t = copy.deepcopy(calg); t["zero_set"] = []; t["classes"]["1"]["zeros_m"] = []; t["classes"]["1"]["components"]["norm"]["zeros"] = []
    add("algebraic certificate hiding the zero at n = 3", t)
    for name, cert in domain_forgery_cases():
        add(name, cert)
    t = certify(dict(H0=[-1], z=0, V=[[0]], a=[1], b=[1]))
    t["classes"]["0"]["components"]["re"] = dict(kind="exp", L=0, p=["1"], h=["0"], intervals=[], weights=[], signs=[], sigma=0, zeros=[])
    t["classes"]["0"]["zeros_m"] = []
    t["zero_set"] = [z for z in t["zero_set"] if z != "all n >= 2 with n = 0 mod 2"]
    add("zero-degree nonzero component hiding an identically zero class", t)
    return S


GROUPS = {   # the 25 scenario classes of the protocol, mapped to the forged certificates above
    "missing roots": ["missing root"], "wrong intervals": ["wrong isolating"], "overlapping intervals": ["overlapping"],
    "wrong minimal polynomial": ["wrong minimal"], "wrong recurrence coefficient": ["wrong recurrence"],
    "wrong weight sign": ["wrong weight sign"], "missing weight sign": ["missing weight sign"],
    "fake eventual vanishing": ["fake eventual"], "missing parity class": ["missing parity"],
    "missing imaginary component": ["missing imaginary"], "missing exceptional orders": ["missing exceptional"],
    "wrong upper bound": ["wrong upper bound"], "wrong lower bound": ["wrong lower bound"],
    "truncated zero set": ["truncated zero set"], "added fake zero": ["added fake zero"],
    "hidden real zero": ["hidden real zero", "algebraic certificate hiding"], "wrong input matrix": ["wrong input matrix", "algebraic data outside"],
    "corrupted metadata": ["corrupted metadata"], "duplicate JSON keys": ["duplicate JSON"],
    "invalid rationals": ["invalid rational", "floating-point"], "zero denominator": ["zero denominator"], "wrong dimension": ["wrong dimension"],
    "non-Hermitian definite coupling": ["non-Hermitian coupling"], "reducible field polynomial": ["reducible number-field"],
    "zero-degree exponential component": ["zero-degree nonzero"],
}


def _accepts(cert=None, text=None, expected=None):
    if text is not None:
        return VC.verify_text(text, expected)
    return VC.verify_text(json.dumps(cert), expected)


def _leaves(obj, path=()):
    if isinstance(obj, dict):
        yield path, obj
        for k, v in obj.items():
            yield from _leaves(v, path + (k,))
    elif isinstance(obj, list):
        yield path, obj
        for i, v in enumerate(obj):
            yield from _leaves(v, path + (i,))
    else:
        yield path, obj


def _get(obj, path):
    for k in path:
        obj = obj[k]
    return obj


def mutate(cert, rnd):
    t = copy.deepcopy(cert)
    items = [(p, v) for p, v in _leaves(t) if p]
    path, val = rnd.choice(items)
    parent = _get(t, path[:-1]); key = path[-1]
    if isinstance(val, bool):
        parent[key] = not val
    elif isinstance(val, int):
        parent[key] = val + rnd.choice([-2, -1, 1, 2])
    elif isinstance(val, str):
        if VC.RAT.match(val):
            parent[key] = str(Fr(val) + Fr(rnd.choice([-1, 1]), rnd.choice([1, 3, 1000])))
        else:
            parent[key] = val + "x"
    elif isinstance(val, list):
        if val and rnd.random() < 0.5:
            val.pop(rnd.randrange(len(val)))
        elif val:
            val.append(copy.deepcopy(rnd.choice(val)))
        else:
            val.append("0")
    elif isinstance(val, dict):
        if val:
            del val[rnd.choice(list(val.keys()))]
    return t


def random_instance(rnd):
    D = rnd.randint(2, 4)
    if rnd.random() < 0.6:
        H0 = [rnd.randint(-4, -1) for _ in range(D)]
        V = [[0] * D for _ in range(D)]
        for i in range(D):
            for j in range(i, D):
                V[i][j] = V[j][i] = rnd.randint(-3, 3)
    else:                                        # semidefinite coupling, indefinite resolvent
        H0 = [rnd.choice([-3, -2, -1, 1, 2, 3]) for _ in range(D)]
        k = rnd.randint(1, D)
        B = [[rnd.randint(-2, 2) for _ in range(k)] for _ in range(D)]
        V = [[sum(B[i][k] * B[j][k] for k in range(len(B[0]))) for j in range(D)] for i in range(D)]
    a = [rnd.randint(-3, 3) for _ in range(D)]
    b = [rnd.randint(-3, 3) for _ in range(D)]
    return dict(H0=H0, z=0, V=V, a=a, b=b)


def brute_zeros(inst, N):
    vals = VC.seq(json.loads(json.dumps(certify_ser(inst))), N)
    return [n for n in range(N + 1) if vals[n] == (0, 0)]


def certify_ser(inst):
    from .certificate import _ser
    return _ser(inst)


def matches(zero_set, zeros_upto, N):
    pred = set()
    for z in zero_set:
        if isinstance(z, int):
            pred.add(z)
        else:
            st, r = int(z.split(">= ")[1].split(" ")[0]), int(z.split("= ")[-1].split(" ")[0])
            pred |= {n for n in range(st, N + 1) if n % 2 == r}
    return {n for n in pred if n <= N} == set(zeros_upto)


def run():
    R = Recorder("verifier robustness")
    lines = set()
    target = os.path.abspath(VC.__file__)

    def tracer(frame, event, arg):
        if os.path.abspath(frame.f_code.co_filename) == target:
            if event in ("call", "line"):
                lines.add(frame.f_lineno)
            return tracer
        return None
    import importlib
    sys.settrace(tracer)
    try:
        importlib.reload(VC)                      # module-level lines are executed under the tracer
        summary = _run(R)
        summary.update(_run_edges(R))
    finally:
        sys.settrace(None)
    # executable lines of the verifier
    import dis
    code = compile(open(target).read(), target, "exec")
    exe = set()
    stack = [code]
    while stack:
        co = stack.pop()
        for _, _, ln in co.co_lines():
            if ln is not None:
                exe.add(ln)
        stack += [c for c in co.co_consts if hasattr(c, "co_lines")]
    main_block = {ln for ln in exe if ln >= _main_line(target)}
    exe -= main_block
    cov = len(lines & exe) / len(exe)
    summary["verifier_line_coverage"] = round(cov, 3)
    summary["verifier_lines_executable"] = len(exe)
    unreached = sorted(exe - lines)
    src = open(target).read().splitlines()
    summary["verifier_unreached_lines"] = [f"{ln}: {src[ln - 1].strip()}" for ln in unreached]
    R.check("line coverage measurement (diagnostic, not a soundness proof)", "Prop 8.2", "B", cov >= 0.97,
            f"{len(lines & exe)} of {len(exe)} executable lines ({100 * cov:.1f} %), command-line block excluded")
    os.makedirs(OUT, exist_ok=True)
    json.dump(summary, open(os.path.join(OUT, "verifier_robustness.json"), "w"), indent=1)
    return R.rows


def _run_edges(R):
    out = {}
    cases = structural_cases()
    statuses = [VC.verify_text_status(t if t is not None else json.dumps(c)) for _, c, t in cases]
    rejected = statuses.count("REJECTED"); limited = statuses.count("RESOURCE_LIMIT")
    R.check(f"malformed and inconsistent inputs, including resource limits ({len(cases)} cases)", "Prop 8.2", "B", all(s != "VALID" for s in statuses),
            f"{rejected} rejected, {limited} resource-limited; none accepted; separate from the 34 forged certificates")
    gen = [certify_algebraic(inst) for _, inst in EDGE_GENUINE] + [certify(inst) for _, inst in EDGE_GENUINE_RATIONAL]
    acc = [_accepts(c) for c in gen]
    allcls = any("all" in str(z) for z in gen[0]["zero_set"])
    R.check(f"additional genuine edge certificates accepted ({len(gen)} cases)", "Prop 8.2", "B", all(acc) and allcls,
            f"{sum(acc)}/{len(gen)} accepted: an identically vanishing parity class, a purely irrational algebraic sequence, "
            f"and complex probes with vanishing real part; zero sets {[g['zero_set'] for g in gen]}")
    # New focused regression cases run under the same trace as the adversarial suite.
    from .boundary_checks import run as boundary_run
    extra = boundary_run()
    R.rows.extend(extra)
    out.update(boundary_checks=len(extra), boundary_passed=sum(r["passed"] for r in extra))
    out.update(structural_cases=len(cases), structural_rejected=rejected, structural_resource_limited=limited, edge_genuine=len(gen), edge_genuine_accepted=sum(acc))
    return out


def _main_line(path):
    for i, line in enumerate(open(path), 1):
        if line.startswith('if __name__ == "__main__":'):
            return i
    return 10 ** 9


def _run(R):
    summary = {}
    # genuine certificates
    genuine = []
    for name, inst, exp in CASES:
        genuine.append((name, certify(inst), exp))
    for name, inst, exp in ALG_CASES:
        genuine.append((name, certify_algebraic(inst), exp))
    acc = [_accepts(c) for _, c, _ in genuine]
    zs_ok = all(exp is None or c["zero_set"] == exp for _, c, exp in genuine)
    R.check("genuine certificates accepted (15 rational, 3 algebraic)", "Prop 8.2", "B", all(acc) and zs_ok,
            f"{sum(acc)}/{len(acc)} accepted; expected zero sets reproduced")
    try:
        certify_algebraic(NOT_COVERED)
        scope = False
    except ValueError:
        scope = True
    R.check("algebraic data outside the totally definite class are refused by the generator", "Prop 8.1", "B", scope,
            "Q(sqrt 2) with an embedding that makes the resolvent indefinite")
    # forged scenarios
    S = scenarios()
    rej = [not _accepts(c, t, e) for _, c, t, e in S]
    per_group = {}
    for g, keys in GROUPS.items():
        idx = [i for i, (n, *_r) in enumerate(S) if any(n.startswith(k) for k in keys)]
        per_group[g] = (len(idx), sum(rej[i] for i in idx))
    for g, (n, r) in per_group.items():
        R.check(f"forged certificates rejected: {g}", "Prop 8.2", "B", n > 0 and r == n, f"{r}/{n} rejected")
    summary.update(scenario_classes=len(per_group), forged=len(S), forged_rejected=sum(rej),
                   false_acceptances=len(S) - sum(rej), genuine=len(acc), genuine_accepted=sum(acc),
                   false_rejections=len(acc) - sum(acc))
    # mutation testing
    rnd = random.Random(2026)
    muts = acc_benign = false_acc = 0
    for name, c, exp in genuine[:15] + genuine[15:]:
        for _ in range(40):
            t = mutate(c, rnd)
            muts += 1
            if _accepts(t):
                same = t.get("zero_set") == c["zero_set"] and VC.digest(t["instance"]) == VC.digest(c["instance"])
                if same:
                    acc_benign += 1
                else:
                    false_acc += 1
    summary.update(mutants=muts, mutants_rejected=muts - acc_benign - false_acc, mutants_accepted_equivalent=acc_benign,
                   mutants_false_acceptances=false_acc)
    R.check("mutation testing: no mutated certificate accepted with a different zero set or instance", "Prop 8.2", "B", false_acc == 0,
            f"{muts} mutants; {muts - acc_benign - false_acc} rejected; {acc_benign} accepted with unchanged claims "
            f"(weakened but valid bounds or untouched text); 0 false acceptances")
    # property-based testing
    rnd = random.Random(33)
    n_inst, ok_all, cov_all = 40, True, True
    for _ in range(n_inst):
        inst = random_instance(rnd)
        c = certify(inst)
        ok_all &= _accepts(c)
        N = 60
        cov_all &= matches(c["zero_set"], brute_zeros(inst, N), N)
    R.check("property-based testing: 40 random instances certified, accepted and consistent with direct evaluation to n = 60",
            "Prop 8.2", "B", ok_all and cov_all, "definite resolvents and semidefinite couplings with indefinite resolvent")
    summary.update(property_instances=n_inst)
    return summary
