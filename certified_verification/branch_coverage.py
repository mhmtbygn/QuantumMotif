"""Branch coverage of certified_verification/verify_certificate.py.

Runs the workload of extended_campaign.py (genuine, forged, structural, targeted, edge and unit cases,
1080 mutants and 120 property-based instances, same seeds), two unit calls and six calls of the command-line
entry point under coverage.py in branch mode. The campaign's
own line tracer is switched off for this run, because coverage.py installs its own tracer, and the campaign's
output file is redirected to a temporary file, so results/verifier_extended_campaign.json is not changed.
Line and branch coverage are evidence about the tests, not a proof of correctness. The verifier is not changed.

Run:  python -m certified_verification.branch_coverage      (needs coverage >= 7)
Writes results/verifier_branch_coverage.json.
"""
import json, os, sys, tempfile, time, types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
OUT = os.path.join(ROOT, "results", "verifier_branch_coverage.json")
TARGET = os.path.join(ROOT, "certified_verification", "verify_certificate.py")


def _units_and_cli():
    """Two unit calls for loop exits not reached by the campaign, and the command-line entry point of the verifier
    (run in-process with runpy so that coverage.py records it)."""
    import runpy, io, contextlib
    from fractions import Fraction
    from certified_verification import verify_certificate as VC
    out = {}
    out["sturm_of_constant"] = len(VC.sturm([Fraction(3)]))
    out["divisors_of_10"] = sorted(VC._divisors(10))
    c = os.path.join(ROOT, "results", "certificates")
    calls = {"valid certificate": [os.path.join(c, "certificate_01.json")],
             "certificate with separate instance file": [os.path.join(c, "algebraic_certificate_01.json"), os.path.join(c, "algebraic_instance_01.json")],
             "unlimited budget": ["--unlimited", os.path.join(c, "certificate_01.json")],
             "zero budget": ["--budget", "0", os.path.join(c, "certificate_01.json")],
             "negative budget": ["--budget", "-1", os.path.join(c, "certificate_01.json")],
             "missing file": [os.path.join(c, "does_not_exist.json")]}
    argv = sys.argv
    for name, args in calls.items():
        sys.argv = ["verify_certificate.py"] + args
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
                runpy.run_path(TARGET, run_name="__main__")
            code = None
        except SystemExit as exc:
            code = exc.code
        out["cli: " + name] = dict(exit_code=code, output=buf.getvalue().strip())
    sys.argv = argv
    return out


def run():
    import coverage
    t0 = time.time()
    tmp = tempfile.mkdtemp()
    cov = coverage.Coverage(branch=True, include=[TARGET], data_file=None)
    cov.start()
    try:
        from certified_verification import extended_campaign as EC
        EC.sys = types.SimpleNamespace(settrace=lambda f: None, path=sys.path)
        EC.OUT = os.path.join(tmp, "campaign.json")
        camp = EC.run()
        units = _units_and_cli()
    finally:
        cov.stop()
    rep = os.path.join(tmp, "coverage.json")
    cov.json_report(outfile=rep, include=[TARGET])
    data = json.load(open(rep))
    f = next(iter(data["files"].values()))
    s = f["summary"]
    src = open(TARGET).read().splitlines()
    res = dict(
        tool=f"coverage.py {coverage.__version__}, branch mode",
        workload="extended_campaign.run (same seeds); campaign line tracer disabled",
        campaign_false_acceptances=camp["false_acceptances_total"],
        campaign_genuine_accepted=f"{camp['genuine_accepted']}/{camp['genuine']}",
        statements=s["num_statements"], statements_covered=s["covered_lines"],
        statements_missing=s["missing_lines"], excluded_lines=s.get("excluded_lines", 0),
        branches=s["num_branches"], branches_covered=s["covered_branches"],
        branches_partial=s["num_partial_branches"], branches_missing=s["missing_branches"],
        branch_coverage=round(s["covered_branches"] / s["num_branches"], 4) if s["num_branches"] else None,
        missing_branch_arcs=[f"{a} -> {b}: {src[a - 1].strip()}" for a, b in f.get("missing_branches", [])],
        missing_lines=[f"{ln}: {src[ln - 1].strip()}" for ln in f.get("missing_lines", [])],
        note="Statement counts of coverage.py differ from the 553 executable lines counted by extended_campaign.py, "
             "which uses the line table of the compiled code object and excludes the __main__ block.",
        unit_and_cli_calls=units,
        seconds=round(time.time() - t0, 1))
    json.dump(res, open(OUT, "w"), indent=1)
    return res


if __name__ == "__main__":
    r = run()
    print(json.dumps({k: v for k, v in r.items() if k not in ("missing_branch_arcs", "missing_lines")}, indent=1))
