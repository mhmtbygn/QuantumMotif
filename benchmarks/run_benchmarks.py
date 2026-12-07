"""Targeted benchmarks for the symmetriser and the chain realisations (Section 8.4).

Writes results/benchmarks.csv. Exact quantities: q (Theorems 5.5, 5.8), the algebraic threshold q* of
Theorem 5.11 (isolating interval of width 2^-40 and degree of its minimal polynomial), bit lengths and
certificate sizes. Condition numbers are certified enclosures obtained from exact LDL^T factorisations (category B). Runtime and
peak Python memory (tracemalloc) are measured on the machine that runs the script and are indicative only."""
import csv
import json
import os
import sys
import time
import tracemalloc
from fractions import Fraction as Fr
import mpmath as mp

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from exact_arithmetic.core import add, tr, mm, ldl_pivots, max_bits
from accretive_symmetrizer.construct import staircase_Us, symmetriser, q_improved, build_W
from accretive_symmetrizer.threshold_exact import blocks_from_staircase, exact_threshold, W_of_q, simplest_between
from realisation.chain import realise, product_factorisation, monomial_to_binomial_1d, separable_factorisation, tt_factorisation, symmetriser_blocks

mp.mp.dps = 30
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")
FIELDS = ["family", "kind", "blocks", "dimension", "q_thm55", "q_thm58", "q_star_low", "q_star_high", "minpoly_degree", "q_simple",
          "kappa_thm55", "kappa_thm58", "kappa_simple_q", "bits_W_thm55", "bits_W_thm58", "bits_W_simple_q", "bits_MW_max",
          "ldl_certificate_bytes", "seconds_construct", "seconds_threshold", "peak_memory_MB"]


ENCLOSURES = []


def _kappa(W):
    """Certified enclosure of the condition number (exact LDL^T bounds); the upper end is reported."""
    from accretive_symmetrizer.theory import kappa_enclosure
    enc = kappa_enclosure(add(W, tr(W)))
    ENCLOSURES.append(enc)
    return float(enc[1])


def _cert_bytes(W):
    piv = ldl_pivots(add(W, tr(W)))
    return len(json.dumps([str(p) for p in piv]))


def row_staircase(degs):
    tracemalloc.start()
    t0 = time.time()
    Us, Cs = staircase_Us(degs)
    S = symmetriser(Us, Cs=Cs)
    q58 = q_improved(Us, Cs)[0]
    t1 = time.time()
    H = blocks_from_staircase(S["Gs"])
    th = exact_threshold(H, len(degs))
    t2 = time.time()
    peak = tracemalloc.get_traced_memory()[1] / 2 ** 20
    tracemalloc.stop()
    W55, W58 = S["W"], build_W(S["Gs"], q58)
    Wh = build_W(S["Gs"], simplest_between(th["lo"] / 2, th["lo"]))
    bits_mw = max(max_bits(mm(M, W58)) for M in S["Ms"])
    return dict(family="staircase " + "x".join(str(g) for g in degs), kind="staircase (Lemma 4.5)", blocks=len(degs),
                dimension=len(S["W"]), q_thm55=f"{float(S['q']):.6g}", q_thm58=f"{float(q58):.6g}",
                q_star_low=f"{float(th['lo']):.12f}", q_star_high=f"{float(th['hi']):.12f}", minpoly_degree=len(th["minpoly"]) - 1,
                q_simple=str(simplest_between(th["lo"] / 2, th["lo"])), kappa_thm55=f"{_kappa(W55):.4g}", kappa_thm58=f"{_kappa(W58):.4g}", kappa_simple_q=f"{_kappa(Wh):.4g}",
                bits_W_thm55=max_bits(W55), bits_W_thm58=max_bits(W58), bits_W_simple_q=max_bits(Wh), bits_MW_max=bits_mw,
                ldl_certificate_bytes=_cert_bytes(W58), seconds_construct=f"{t1 - t0:.3f}", seconds_threshold=f"{t2 - t1:.3f}",
                peak_memory_MB=f"{peak:.2f}")


def row_chain(name, Hs):
    tracemalloc.start()
    t0 = time.time()
    R = realise(Hs)
    Hb, Cs = symmetriser_blocks(R)
    t1 = time.time()
    d = len(R["Xs"])
    th = exact_threshold(Hb, d)
    t2 = time.time()
    peak = tracemalloc.get_traced_memory()[1] / 2 ** 20
    tracemalloc.stop()
    q = simplest_between(th["lo"] / 2, th["lo"])
    W = W_of_q(Hb, d, q)
    bits_mw = max(max_bits(mm(X, W)) for X in R["Xs"])
    return dict(family=name, kind="phase chain (Theorem 7.2)", blocks=d, dimension=R["D"], q_thm55="", q_thm58="",
                q_star_low=f"{float(th['lo']):.12f}", q_star_high=f"{float(th['hi']):.12f}", minpoly_degree=len(th["minpoly"]) - 1,
                q_simple=str(q), kappa_thm55="", kappa_thm58="", kappa_simple_q=f"{_kappa(W):.4g}", bits_W_thm55="", bits_W_thm58="", bits_W_simple_q=max_bits(W),
                bits_MW_max=bits_mw, ldl_certificate_bytes=_cert_bytes(W), seconds_construct=f"{t1 - t0:.3f}",
                seconds_threshold=f"{t2 - t1:.3f}", peak_memory_MB=f"{peak:.2f}")


def main():
    rows = []
    for degs in ([1, 1], [2, 2], [3, 3], [1, 1, 1], [1, 2, 1], [1, 1, 1, 1]):
        rows.append(row_staircase(degs))
        print(rows[-1]["family"], rows[-1]["seconds_threshold"], flush=True)
    lin = monomial_to_binomial_1d([-1, 1])
    for d in range(2, 10):
        rows.append(row_chain(f"product of {d} linear factors", product_factorisation([lin] * d)))
        print(rows[-1]["family"], rows[-1]["seconds_threshold"], flush=True)
    rows.append(row_chain("Pell n1^2 - 2 n2^2 - 1", separable_factorisation([monomial_to_binomial_1d([-1, 0, 1]), monomial_to_binomial_1d([0, 0, -2])])))
    Hs, _ = tt_factorisation({(2, 0, 0): 1, (0, 2, 0): 1, (0, 0, 2): 1, (1, 1, 1): -3}, [2, 2, 2])
    rows.append(row_chain("Markov x^2 + y^2 + z^2 - 3xyz", Hs))
    sep5 = separable_factorisation([monomial_to_binomial_1d([0, 1, 1])] * 5)
    rows.append(row_chain("separable sum of 5 quadratics", sep5))
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "benchmarks.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    return rows


def run():
    """Entry for run_all: records that the CSV was produced and that exact quantities are consistent."""
    from exact_arithmetic.harness import Recorder
    R = Recorder("benchmarks")
    rows = main()
    ok = all(float(r["q_star_low"]) > 0 for r in rows)
    ok &= all(float(r["q_thm55"]) <= float(r["q_thm58"]) <= float(r["q_star_low"]) for r in rows if r["q_thm55"])
    R.check(f"benchmark table written ({len(rows)} families, 2 to 9 blocks)", "Sec 8.4", "A", ok,
            "results/benchmarks.csv; exact q values ordered q(5.5) <= q(5.8) < q*")
    ok = all(e is not None and e[1] / e[0] - 1 < Fr(1, 10 ** 5) for e in ENCLOSURES)
    R.check("condition numbers in the benchmark table", "Sec 8.4", "B", ok,
            f"{len(ENCLOSURES)} certified enclosures (exact LDL^T and rational Rayleigh quotients), relative width below 1e-5; "
            "the reported value is the upper end")
    return R.rows


if __name__ == "__main__":
    main()
