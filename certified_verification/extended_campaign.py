"""Extended robustness campaign for the independent verifier (release 1.3.3).

Runs, under the same line tracer as adversarial.py, (i) the 18 genuine certificates, (ii) the 34 forged
certificates and 27 structural cases of adversarial.py, (iii) targeted cases for verifier branches, the edge certificates and
boundary checks of adversarial.py and unit-level calls of verifier helpers, (iv) 60 random mutants of every genuine certificate with a new seed and
(v) 120 property-based random instances with a new seed. It reports counts, false acceptances and the line
coverage of verify_certificate.py. The verifier itself is not changed. Run:
    python -m certified_verification.extended_campaign
"""
import copy, json, os, random, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from certified_verification import verify_certificate as VC
from certified_verification import adversarial as AD
from certified_verification.certificate import certify
from certified_verification.algebraic import certify_algebraic
from certified_verification.checks import CASES

MUTANTS_PER_CERT = 60
PROPERTY_INSTANCES = 120
SEED_MUT, SEED_PROP = 2027, 34
OUT = os.path.join(ROOT, "results", "verifier_extended_campaign.json")


def _targeted(genuine_alg):
    """Cases for verifier branches that the original suite does not reach. Each must not be VALID."""
    out = []
    c = copy.deepcopy(genuine_alg)                      # non-monic minimal polynomial
    c["instance"]["minpoly"] = ["2", "0", "-4"]; AD.rehash(c)
    out.append(("non-monic minimal polynomial", c, None))
    c = copy.deepcopy(genuine_alg)                      # field element with the wrong number of coordinates
    c["instance"]["z"] = ["0"]; AD.rehash(c)
    out.append(("field element with e - 1 coordinates", c, None))
    c = copy.deepcopy(genuine_alg)                      # reducible cubic with a rational root in [-3, 3]
    c["instance"]["minpoly"] = ["1", "-2", "-1", "2"]
    for key in ("H0", "z", "a", "b"):
        c["instance"][key] = json.loads(json.dumps(c["instance"][key]).replace('"]', '", "0"]'))
    c["instance"]["V"] = [[x + ["0"] for x in r] for r in c["instance"]["V"]]; AD.rehash(c)
    out.append(("reducible cubic minimal polynomial", c, None))
    c = copy.deepcopy(genuine_alg)                      # reducible quadratic t^2 - 1
    c["instance"]["minpoly"] = ["1", "0", "-1"]; AD.rehash(c)
    out.append(("reducible quadratic minimal polynomial", c, None))
    deep = "[" * 100000 + "]" * 100000                  # nesting beyond the recursion limit
    out.append(("deeply nested JSON", None, deep))
    return out


def _edges_and_units(genuine_alg):
    """Edge certificates and boundary checks of adversarial.py, plus unit-level calls of verifier helpers
    (expected outcomes stated in each tuple). Returns (number of cases, number with the expected outcome)."""
    from fractions import Fraction as F
    from certified_verification.boundary_checks import run as boundary_run
    ok = []
    gen = [certify_algebraic(inst) for _, inst in AD.EDGE_GENUINE] + [certify(inst) for _, inst in AD.EDGE_GENUINE_RATIONAL]
    ok += [VC.verify_status(c) == "VALID" for c in gen]
    ok += [bool(r["passed"]) for r in boundary_run()]
    ok.append(VC.verify(genuine_alg) is True)
    c = copy.deepcopy(genuine_alg); c["classes"] = {"0": c["classes"]["0"]}
    ok.append(VC.verify_status(c) != "VALID")
    irr = [([2, 0, -4], False), ([1, 5], True), ([1, 0, -1, 0], False), ([1, -2, -1, 2], False),
           ([1, 0, 3, 0, 2], False), ([1, 0, 0, 0, -2], True)]
    ok += [VC._irreducible([F(x) for x in mu]) is exp for mu, exp in irr]
    tok = VC._budget.set(3)
    try:
        VC._irreducible([F(x) for x in [1, 0, 3, 0, 2]]); ok.append(False)
    except VC.ResourceLimit:
        ok.append(True)
    finally:
        VC._budget.reset(tok)
    ok.append(sorted(VC._divisors(12)) == sorted([1, -1, 2, -2, 3, -3, 4, -4, 6, -6, 12, -12]))
    ok.append(VC._det([[F(0), F(1)], [F(1), F(0)]]) == -1)
    bad = copy.deepcopy(genuine_alg["instance"]); bad["minpoly"] = ["2", "0", "-4"]
    try:
        VC._alg_seq(bad, 4); ok.append(False)
    except VC.Reject:
        ok.append(True)
    bad = copy.deepcopy(genuine_alg["instance"]); bad["z"] = ["0"]
    try:
        VC._alg_seq(bad, 4); ok.append(False)
    except VC.Reject:
        ok.append(True)
    return len(ok), sum(ok)


def run():
    lines = set()
    target = os.path.abspath(VC.__file__)

    def tracer(frame, event, arg):
        if os.path.abspath(frame.f_code.co_filename) == target:
            if event in ("call", "line"):
                lines.add(frame.f_lineno)
            return tracer
        return None
    import importlib
    t0 = time.time()
    res = {}
    sys.settrace(tracer)
    try:
        importlib.reload(VC)
        AD.VC = VC
        genuine = [(n, certify(i), e) for n, i, e in CASES] + [(n, certify_algebraic(i), e) for n, i, e in AD.ALG_CASES]
        acc = [VC.verify_status(c) == "VALID" for _, c, _ in genuine]
        res.update(genuine=len(acc), genuine_accepted=sum(acc))
        S = AD.scenarios()
        forged_valid = sum(AD._accepts(c, t, e) for _, c, t, e in S)
        res.update(forged=len(S), forged_accepted=forged_valid)
        st = [VC.verify_text_status(t if t is not None else json.dumps(c)) for _, c, t in AD.structural_cases()]
        res.update(structural=len(st), structural_valid=st.count("VALID"), structural_resource_limit=st.count("RESOURCE_LIMIT"))
        tg = _targeted(genuine[15][1])
        tst = [VC.verify_text_status(t) if t is not None else VC.verify_status(c) for _, c, t in tg]
        try:
            VC.verify_status(genuine[0][1], budget=-1); bad_budget = False
        except ValueError:
            bad_budget = True
        res.update(targeted=len(tg) + 1, targeted_valid=tst.count("VALID"),
                   targeted_status={n: s for (n, _, _), s in zip(tg, tst)}, invalid_budget_rejected=bad_budget)
        n_eu, ok_eu = _edges_and_units(genuine[15][1])
        res.update(edge_and_unit_cases=n_eu, edge_and_unit_expected=ok_eu)
        rnd = random.Random(SEED_MUT)
        muts = benign = false_acc = 0
        for _, c, _ in genuine:
            for _ in range(MUTANTS_PER_CERT):
                t = AD.mutate(c, rnd); muts += 1
                if AD._accepts(t):
                    same = t.get("zero_set") == c["zero_set"] and VC.digest(t["instance"]) == VC.digest(c["instance"])
                    benign += same; false_acc += not same
        res.update(mutants=muts, mutants_rejected=muts - benign - false_acc, mutants_accepted_equivalent=benign,
                   mutants_false_acceptances=false_acc)
        rnd = random.Random(SEED_PROP)
        ok = agree = 0
        for _ in range(PROPERTY_INSTANCES):
            inst = AD.random_instance(rnd); c = certify(inst)
            ok += AD._accepts(c); agree += AD.matches(c["zero_set"], AD.brute_zeros(inst, 60), 60)
        res.update(property_instances=PROPERTY_INSTANCES, property_accepted=ok, property_agree_direct_evaluation=agree)
    finally:
        sys.settrace(None)
    code = compile(open(target).read(), target, "exec")
    exe, stack = set(), [code]
    while stack:
        co = stack.pop()
        exe |= {ln for _, _, ln in co.co_lines() if ln is not None}
        stack += [k for k in co.co_consts if hasattr(k, "co_lines")]
    exe -= {ln for ln in exe if ln >= AD._main_line(target)}
    src = open(target).read().splitlines()
    res.update(verifier_lines_executable=len(exe), verifier_lines_covered=len(lines & exe),
               verifier_line_coverage=round(len(lines & exe) / len(exe), 4),
               verifier_unreached_lines=[f"{ln}: {src[ln - 1].strip()}" for ln in sorted(exe - lines)],
               adversarial_total=res["forged"] + res["structural"] + res["targeted"],
               false_acceptances_total=res["forged_accepted"] + res["structural_valid"] + res["targeted_valid"] + res["mutants_false_acceptances"],
               seconds=round(time.time() - t0, 1), seeds=dict(mutation=SEED_MUT, property=SEED_PROP))
    json.dump(res, open(OUT, "w"), indent=1)
    return res


if __name__ == "__main__":
    r = run()
    print(json.dumps({k: v for k, v in r.items() if k != "verifier_unreached_lines"}, indent=1))
    print("unreached:", r["verifier_unreached_lines"])
