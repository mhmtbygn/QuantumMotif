"""Boundary regression tests (finite and infinite thresholds, zero couplings, degenerate blocks).
These cover the boundary cases of Theorems 5.11 and 5.14 and of the verifier; they are separate from
the pipeline checks of run_all.py and are not added to that count."""
import os, sys, json
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from exact_arithmetic.core import add, tr, mm, zeros, eye, is_pos_def
from accretive_symmetrizer.threshold_exact import exact_threshold, bisect_threshold, S_of_q
from accretive_symmetrizer.theory import is_cas, symmetry_subspace
from accretive_symmetrizer.construct import staircase_Us, symmetriser
from certified_verification.certificate import certify
from certified_verification.verify_certificate import verify_text


def _blockdiag_family():
    """graded family without blocks below the diagonal: Theorem 5.11(c) gives q* = infinity"""
    H = {(0, 0): [[Fr(1), Fr(0)], [Fr(0), Fr(2)]], (1, 0): [[Fr(0), Fr(0)], [Fr(0), Fr(0)]],
         (1, 1): [[Fr(3), Fr(1)], [Fr(-1), Fr(1)]]}
    return H


def test_infinite_threshold_detected():
    th = exact_threshold(_blockdiag_family(), 2)
    assert th["finite"] is False and th["tau0_positive"]


def test_infinite_threshold_bisection_terminates():
    H = _blockdiag_family()
    assert bisect_threshold(H, 2, steps=5) is None
    assert all(is_pos_def(S_of_q(H, 2, Fr(10) ** k)) for k in range(0, 6))      # every q > 0 admissible


def test_finite_threshold_endpoint_singular():
    Us, Cs = staircase_Us([1, 1])
    S = symmetriser(Us, Cs=Cs)
    from accretive_symmetrizer.threshold_exact import blocks_from_staircase
    th = exact_threshold(blocks_from_staircase(S["Gs"]), 2)
    assert th["finite"] and th["ldl_ok"]
    lo, hi = bisect_threshold(blocks_from_staircase(S["Gs"]), 2, steps=20)
    assert lo <= th["lo"] and th["hi"] <= hi + Fr(1, 2 ** 40)


def test_zero_coupling_in_family():
    """Theorem 5.14(b): a zero coupling matrix stays zero and does not obstruct a symmetriser"""
    M1 = [[Fr(1), Fr(1)], [Fr(0), Fr(1)]]
    Z = zeros(2)
    W = mm([[Fr(1), Fr(-1)], [Fr(0), Fr(1)]], [[Fr(1), Fr(0)], [Fr(0), Fr(2)]])      # J^-1 diag(1, 2)
    assert is_cas([M1, Z], W) and is_cas([M1], W)
    L = symmetry_subspace([M1, Z])
    assert len(L) == len(symmetry_subspace([M1]))
    dW = [[x / 10 ** 6 for x in r] for r in L[0]]
    assert is_cas([M1, Z], add(W, dW))


def test_verifier_rejects_nan_and_infinity():
    c = certify(dict(H0=[-1, -1], z=0, V=[[2, 0], [0, 1]], a=[1, 1], b=[1, -8]))
    txt = json.dumps(c)
    assert verify_text(txt)
    for bad in ("NaN", "Infinity", "-Infinity"):
        assert not verify_text(txt.replace('"mstar": ', f'"mstar": {bad}, "y": ', 1))
