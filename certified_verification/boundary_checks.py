"""Exact regression tests for the verifier's input domain and resource semantics."""
import copy, json
from fractions import Fraction as F
from math import isqrt
from exact_arithmetic.harness import Recorder
from . import verify_certificate as VC
from .certificate import certify
from .algebraic import certify_algebraic


def run():
    from .adversarial import domain_forgery_cases
    R = Recorder("verifier domain and boundary regression")
    cases = domain_forgery_cases()
    for name, c in cases:
        ok = VC.verify_status(c) == "REJECTED"
        try:
            if c["kind"] == "algebraic":
                certify_algebraic(c["instance"])
            else:
                certify(dict(H0=[-1,-1], z=0, V=[[1,1],[0,1]], a=[1,0], b=[1,0]))
            refused = False
        except ValueError:
            refused = True
        R.check(name + ": both implementations refuse", "Prop 8.2", "B", ok and refused)
    R.check("exact irreducibility: linear, quadratic, cubic, quartic and rational coefficients", "Prop 8.1", "B",
            all(VC._irreducible(list(map(F, p))) == expected for p, expected in [
                ([1,-1],True), ([1,0,-2],True), ([1,-1,0],False), ([1,0,-3,1],True),
                ([1,0,-5,0,6],False), ([1,0,-10,0,1],True), ([1,F(1,2),F(-1,2)],False),
                ([1,0,0,0],False)]))
    c = certify(dict(H0=[-1,-1], z=0, V=[[2,0],[0,1]], a=[1,1], b=[1,-8]))
    R.check("resource budget distinguished from invalidity; unlimited replay", "Prop 8.2", "B",
            VC.verify_status(c, budget=0) == "RESOURCE_LIMIT" and VC.verify_status(c, budget=None) == "VALID"
            and VC.verify_status(cases[0][1]) == "REJECTED" and VC.verify(c))
    from .adversarial import ALG_CASES
    cubic = certify_algebraic(ALG_CASES[2][1])
    R.check("irreducibility work budget distinguished from invalidity", "Prop 8.2", "B",
            VC.verify_status(cubic, budget=0) == "RESOURCE_LIMIT" and VC.verify_status(cubic, budget=None) == "VALID")
    # 5001-digit exact rational input, bypassing CPython's decimal conversion limit without changing it.
    big = "1" + "0"*5000
    t = certify(dict(H0=[-1], z=0, V=[[0]], a=[1], b=[1]))
    t["instance"]["b"][0] = [big,"0"]
    t["exceptional_values"][0] = [big,"0"]
    t["instance_sha256"] = VC.digest(t["instance"])
    R.check("5001-digit exact rational certificate accepted", "Prop 8.2", "B",
            VC.verify_text_status(json.dumps(t)) == "VALID")
    # A level difference lies less than 2^-450 from zero at one embedding.
    denom = 2**450; near = F(isqrt(2*denom**2),denom)
    inst = dict(minpoly=["1","0","-2"], H0=[[str(near),"-1"]], z=["0","0"],
                V=[[["0","0"]]], a=[["1","0"]], b=[["1","0"]])
    alg = certify_algebraic(inst)
    R.check("near-zero conjugate separation beyond 400 bisections", "Prop 8.1", "B", VC.verify_status(alg) == "VALID")
    nearV = F(1)+F(1,2**450)
    close = certify(dict(H0=[-1,-1],z=0,V=[[1,0],[0,nearV]],a=[1,1],b=[1,1]))
    R.check("near-coincident characteristic roots separated exactly", "Thm 3.1(f)", "B", VC.verify_status(close)=="VALID")
    return R.rows
