"""Repeated timing of the exact threshold computation (release 1.3.3).

Runs the construction and the exact threshold of Theorem 5.11 for the 17 benchmark families of
run_benchmarks.py five times each, in one process, with tracemalloc active as in the benchmark table, and
reports median, interquartile range and maximum of the threshold time and the largest Python peak memory.
One untimed warm-up call precedes the measurements. The exact outputs (end points of the isolating interval) are compared across repetitions.
Writes results/benchmarks_repeated.csv. Run:  python benchmarks/repeat_timing.py
"""
import csv, os, statistics, sys, time, tracemalloc
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from accretive_symmetrizer.construct import staircase_Us, symmetriser
from accretive_symmetrizer.threshold_exact import blocks_from_staircase, exact_threshold
from realisation.chain import realise, product_factorisation, monomial_to_binomial_1d, separable_factorisation, tt_factorisation, symmetriser_blocks

REPEATS = 5


def families():
    out = []
    for degs in ([1, 1], [2, 2], [3, 3], [1, 1, 1], [1, 2, 1], [1, 1, 1, 1]):
        def make(degs=degs):
            Us, Cs = staircase_Us(degs)
            return blocks_from_staircase(symmetriser(Us, Cs=Cs)["Gs"]), len(degs)
        out.append(("staircase " + "x".join(map(str, degs)), make))
    lin = monomial_to_binomial_1d([-1, 1])
    chains = [(f"product of {d} linear factors", product_factorisation([lin] * d)) for d in range(2, 10)]
    chains.append(("Pell n1^2 - 2 n2^2 - 1", separable_factorisation([monomial_to_binomial_1d([-1, 0, 1]), monomial_to_binomial_1d([0, 0, -2])])))
    chains.append(("Markov x^2 + y^2 + z^2 - 3xyz", tt_factorisation({(2, 0, 0): 1, (0, 2, 0): 1, (0, 0, 2): 1, (1, 1, 1): -3}, [2, 2, 2])[0]))
    chains.append(("separable sum of 5 quadratics", separable_factorisation([monomial_to_binomial_1d([0, 1, 1])] * 5)))
    for name, Hs in chains:
        def make(Hs=Hs):
            R = realise(Hs)
            return symmetriser_blocks(R)[0], len(R["Xs"])
        out.append((name, make))
    return out


def q(xs, p):
    xs = sorted(xs); k = (len(xs) - 1) * p; f = int(k); c = min(f + 1, len(xs) - 1)
    return xs[f] + (xs[c] - xs[f]) * (k - f)


def run():
    rows = []
    fams = families()
    H, d = fams[0][1](); exact_threshold(H, d)          # untimed warm-up call (imports and caches)
    for name, make in fams:
        ts, peaks, ends = [], [], set()
        for _ in range(REPEATS):
            tracemalloc.start()
            H, d = make()
            t0 = time.perf_counter()
            th = exact_threshold(H, d)
            ts.append(time.perf_counter() - t0)
            peaks.append(tracemalloc.get_traced_memory()[1] / 2 ** 20)
            tracemalloc.stop()
            ends.add((th["lo"], th["hi"]))
        rows.append(dict(family=name, repeats=REPEATS, median_s=f"{statistics.median(ts):.3f}",
                         iqr_s=f"{q(ts, 0.75) - q(ts, 0.25):.3f}", max_s=f"{max(ts):.3f}", min_s=f"{min(ts):.3f}",
                         peak_memory_MB=f"{max(peaks):.2f}", identical_exact_output=len(ends) == 1))
        print(rows[-1], flush=True)
    path = os.path.join(ROOT, "results", "benchmarks_repeated.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    return rows


if __name__ == "__main__":
    run()
