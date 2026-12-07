"""Single entry point: python run_all.py
Runs every check, writes results/verification_report.json and results/verification_report.md,
and regenerates the figures."""
import json, os, sys, time, platform, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sympy, mpmath, numpy, matplotlib

MODULES = ["definite_regime.checks", "indefinite_regime.checks", "indefinite_regime.checks_psd",
           "diophantine_encoding.checks", "accretive_symmetrizer.checks", "accretive_symmetrizer.checks_sharp",
           "accretive_symmetrizer.checks_theory", "complex_regime.checks", "complex_regime.checks_rational",
           "complex_regime.checks_diagonal", "sign_balanced.checks", "realisation.checks", "certified_verification.checks",
           "certified_verification.adversarial", "benchmarks.run_benchmarks"]
CAT = {"A": "exact", "B": "certified", "C": "numerical"}


def main():
    t0 = time.time()
    rows, timing = [], {}
    for name in MODULES:
        t = time.time()
        try:
            rows += importlib.import_module(name).run()
        except Exception as exc:
            rows.append(dict(section=name, test="module crashed", result="", category="A", passed=False,
                             skipped=False, detail=repr(exc)))
        timing[name] = round(time.time() - t, 1)
        print(f"{name:40s} {timing[name]:7.1f} s")
    from figures.make_figures import run as figs
    t = time.time(); figs(); timing["figures"] = round(time.time() - t, 1)
    total = time.time() - t0
    env = dict(python=platform.python_version(), sympy=sympy.__version__, mpmath=mpmath.__version__,
               numpy=numpy.__version__, matplotlib=matplotlib.__version__, mpmath_digits=60,
               random_seeds="fixed per module (3, 5, 7, 11, 33, 41, 48, 51, 55, 61, 2026)")
    summ = dict(tests=len(rows), passed=sum(r["passed"] for r in rows), failed=sum((not r["passed"]) and not r["skipped"] for r in rows),
                skipped=sum(r["skipped"] for r in rows),
                exact=sum(r["category"] == "A" for r in rows), certified=sum(r["category"] == "B" for r in rows),
                numerical=sum(r["category"] == "C" for r in rows), seconds=round(total, 1))
    os.makedirs("results", exist_ok=True)
    json.dump(dict(summary=summ, environment=env, timing=timing, results=rows), open("results/verification_report.json", "w"), indent=1)
    with open("results/verification_report.md", "w") as f:
        f.write("# Verification report\n\n")
        f.write(" ".join(f"{k}: {v}." for k, v in summ.items()) + "\n\n")
        f.write("Categories: A exact rational or integer arithmetic; B certified (exact root isolation and interval arithmetic); "
                "C numerical (60-digit floating point).\n\n")
        f.write("| Section | Result | Category | Passed | Test | Detail |\n|---|---|---|---|---|---|\n")
        for r in rows:
            f.write(f"| {r['section']} | {r['result']} | {r['category']} | {r['passed']} | {r['test']} | {r['detail']} |\n")
    print(json.dumps(summ))
    write_manifest()
    return summ["failed"] == 0


def write_manifest():
    """SHA-256 of source, metadata and output files in results/SHA256SUMS.txt."""
    import hashlib
    root = os.path.dirname(os.path.abspath(__file__))
    files = []
    for dp, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if x not in ("__pycache__", ".pytest_cache", ".git", ".venv")]
        for f in fs:
            if f != "SHA256SUMS.txt" and not f.endswith((".pyc", ".pyo")):
                files.append(os.path.join(dp, f))
    with open(os.path.join(root, "results", "SHA256SUMS.txt"), "w") as out:
        for f in sorted(files):
            h = hashlib.sha256(open(f, "rb").read()).hexdigest()
            out.write(f"{h}  {os.path.relpath(f, root)}\n")


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
