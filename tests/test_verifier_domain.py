from certified_verification.boundary_checks import run


def test_domain_and_resource_regressions():
    rows = run()
    assert all(r["passed"] for r in rows), [r for r in rows if not r["passed"]]
