"""Fast unit tests of the new constructions (exact arithmetic). Run with  python -m pytest tests"""
import json, os, sys
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from accretive_symmetrizer.construct import staircase_Us, symmetriser
from accretive_symmetrizer.threshold_exact import blocks_from_staircase, exact_threshold, simplest_between
from realisation.chain import realise, array, separable_factorisation, monomial_to_binomial_1d
from certified_verification.certificate import certify
from certified_verification.verify_certificate import verify_text


def test_threshold_two_blocks_quadratic():
    Us, Cs = staircase_Us([1, 1])
    th = exact_threshold(blocks_from_staircase(symmetriser(Us, Cs=Cs)["Gs"]), 2)
    assert th["ldl_ok"] and len(th["minpoly"]) == 3
    assert th["minpoly"] == [Fr(256, 25), Fr(-112, 5), Fr(1)]          # q^2 - 112 q/5 + 256/25


def test_pell_chain_dimension_seven():
    R = realise(separable_factorisation([monomial_to_binomial_1d([-1, 0, 1]), monomial_to_binomial_1d([0, 0, -2])]))
    F = array(R["Xs"], R["x"], R["y"], (18, 13))
    assert R["D"] == 7 and sorted(n for n in F if F[n] == 0) == [(1, 0), (3, 2), (17, 12)]


def test_verifier_rejects_duplicate_keys_and_floats():
    c = certify(dict(H0=[-1, -1], z=0, V=[[2, 0], [0, 1]], a=[1, 1], b=[1, -8]))
    txt = json.dumps(c)
    assert verify_text(txt) and c["zero_set"] == [3]
    assert not verify_text('{"zero_set": [], ' + txt[1:])
    assert not verify_text(txt.replace('"mstar": ', '"mstar": 0.5, "y": ', 1))


def test_simplest_between():
    assert simplest_between(Fr(1, 4), Fr(1, 3)) == Fr(2, 7)
