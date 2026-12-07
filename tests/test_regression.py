"""Regression tests: every check module must report only passed checks. Run with  python -m pytest tests"""
import importlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest
from run_all import MODULES


@pytest.mark.parametrize("name", MODULES)
def test_module(name):
    rows = importlib.import_module(name).run()
    failed = [r["test"] for r in rows if not r["passed"]]
    assert not failed, failed
