"""Regression test for Theorem 7.2(b): the phase factor of the complex phase-chain realisation depends on the
sign of the imaginary part of the energy. For eta > 0 the array is (-i)^|n| Q(n); for eta < 0, obtained by complex
conjugation of all data, it is i^|n| Q(n). Both arrays have the zero set of Q. Exact Gaussian-rational arithmetic."""
import os, sys
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from realisation.chain import realise, separable_factorisation, monomial_to_binomial_1d
from realisation.checks import symmetriser_ok
from complex_regime.rational import build_general, coeffs
from exact_arithmetic.gauss import G, is_hermitian, hermitian_psd

MINUS_I_POW = [G(1), G(0, -1), G(-1), G(0, 1)]   # (-i)^k, k mod 4
PLUS_I_POW = [G(1), G(0, 1), G(-1), G(0, -1)]    # i^k, k mod 4


def _cm(M):
    return [[v.conj() for v in row] for row in M]


def _cv(v):
    return [u.conj() for u in v]


def test_phase_chain_phase_factor_in_both_half_planes():
    f1, f2 = monomial_to_binomial_1d([-1, 0, 1]), monomial_to_binomial_1d([0, 0, -2])
    R = realise(separable_factorisation([f1, f2]))
    ok, W, q = symmetriser_ok(R)
    assert ok and R["D"] == 7
    out = build_general(R["Xs"], W, R["x"], R["y"], Fr(1, 3), Fr(1))
    assert out["z"].im > 0
    shape = (8, 6)
    Fp = coeffs(out["H0"], out["Vs"], out["z"], out["a"], out["b"], shape)
    # energy with negative imaginary part: conjugate all data
    H0m, Vm, zm, am, bm = _cm(out["H0"]), [_cm(V) for V in out["Vs"]], out["z"].conj(), _cv(out["a"]), _cv(out["b"])
    assert zm.im < 0
    assert is_hermitian(H0m) and all(is_hermitian(V) and hermitian_psd(V) for V in Vm)
    Fm = coeffs(H0m, Vm, zm, am, bm, shape)
    mismatch_minus_i = 0
    for n in Fp:
        Q = G(n[0] ** 2 - 2 * n[1] ** 2 - 1)
        k = sum(n) % 4
        assert Fp[n] == MINUS_I_POW[k] * Q
        assert Fm[n] == PLUS_I_POW[k] * Q
        assert (Fp[n] == 0) == (Fm[n] == 0) == (Q == 0)
        mismatch_minus_i += Fm[n] != MINUS_I_POW[k] * Q
    # the factor (-i)^|n| is not valid for eta < 0
    assert mismatch_minus_i > 0
