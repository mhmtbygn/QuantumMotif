"""Exact rational end points of the isolating intervals of the admissible scaling thresholds (Theorem 5.11(d))
for the staircase families of Table 2, with decimal end points rounded outward to twelve places.
Writes results/threshold_intervals_exact.csv. Run:  python benchmarks/exact_intervals.py"""
import csv, math, os, sys
from fractions import Fraction
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from accretive_symmetrizer.construct import staircase_Us, symmetriser
from accretive_symmetrizer.threshold_exact import blocks_from_staircase, exact_threshold

FAMILIES = ([1, 1], [2, 2], [3, 3], [1, 1, 1], [1, 2, 1], [1, 1, 1, 1])
PLACES = 12


def _dec(x, up):
    k = 10 ** PLACES
    m = math.ceil(x * k) if up else math.floor(x * k)
    s = "-" if m < 0 else ""
    m = abs(m)
    return f"{s}{m // k}.{m % k:0{PLACES}d}"


def run():
    rows = []
    for degs in FAMILIES:
        Us, Cs = staircase_Us(degs)
        th = exact_threshold(blocks_from_staircase(symmetriser(Us, Cs=Cs)["Gs"]), len(degs))
        lo, hi = Fraction(th["lo"]), Fraction(th["hi"])
        assert th["ldl_ok"] and lo < hi
        rows.append(dict(family="staircase (" + ",".join(map(str, degs)) + ")", lower_exact=str(lo), upper_exact=str(hi),
                         lower_rounded_down=_dec(lo, False), upper_rounded_up=_dec(hi, True),
                         minpoly_degree=len(th["minpoly"]) - 1, ldl_endpoint_certificates=th["ldl_ok"]))
    out = os.path.join(ROOT, "results", "threshold_intervals_exact.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return out, rows


if __name__ == "__main__":
    path, rows = run()
    for r in rows:
        print(r["family"], "(" + r["lower_rounded_down"] + ", " + r["upper_rounded_up"] + "]")
    print("written", os.path.relpath(path, ROOT))
