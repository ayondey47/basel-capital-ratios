import pytest

from basel_capital import (
    CapitalInputs,
    check_compliance,
    compute_ratios,
    rwa_from_exposures,
)


def _well_capitalized(**ov):
    base = dict(cet1=120, additional_tier1=20, tier2=30, rwa=1000,
                total_exposure=2000)
    base.update(ov)
    return CapitalInputs(**base)


def test_tier_stacking():
    inp = _well_capitalized()
    assert inp.tier1_capital == 140        # 120 + 20
    assert inp.total_capital == 170        # 140 + 30


def test_ratio_math():
    r = compute_ratios(_well_capitalized())
    assert r.cet1_ratio == pytest.approx(0.12)
    assert r.tier1_ratio == pytest.approx(0.14)
    assert r.total_ratio == pytest.approx(0.17)
    assert r.leverage_ratio == pytest.approx(140 / 2000)


def test_leverage_uses_total_exposure_not_rwa():
    r = compute_ratios(_well_capitalized(total_exposure=4000))
    assert r.leverage_ratio == pytest.approx(140 / 4000)


def test_well_capitalized_passes_all():
    checks = check_compliance(_well_capitalized())
    assert all(c.passed for c in checks)
    cet1 = next(c for c in checks if c.name == "CET1")
    assert cet1.required == pytest.approx(0.07)   # 4.5% + 2.5% buffer


def test_thin_cet1_breaches_with_buffer():
    # CET1 ratio 5% clears the 4.5% hard minimum but fails the 7% buffered level.
    inp = _well_capitalized(cet1=50)             # 50/1000 = 5%
    checks = {c.name: c for c in check_compliance(inp)}
    assert not checks["CET1"].passed
    assert checks["CET1"].headroom < 0


def test_countercyclical_buffer_raises_requirement():
    base = check_compliance(_well_capitalized())
    with_ccb = check_compliance(_well_capitalized(countercyclical_buffer=0.01))
    base_req = next(c.required for c in base if c.name == "CET1")
    ccb_req = next(c.required for c in with_ccb if c.name == "CET1")
    assert ccb_req == pytest.approx(base_req + 0.01)


def test_total_capital_breach():
    inp = _well_capitalized(cet1=40, additional_tier1=10, tier2=10)  # total 60 -> 6%
    checks = {c.name: c for c in check_compliance(inp)}
    assert not checks["Total capital"].passed


def test_rwa_from_exposures():
    # 1000 sovereign @ 0%, 500 mortgage @ 35%, 800 corporate @ 100%.
    rwa = rwa_from_exposures([(1000, 0.0), (500, 0.35), (800, 1.0)])
    assert rwa == pytest.approx(0 + 175 + 800)


def test_validation():
    with pytest.raises(ValueError):
        CapitalInputs(cet1=100, additional_tier1=0, tier2=0, rwa=0, total_exposure=100)
    with pytest.raises(ValueError):
        CapitalInputs(cet1=-1, additional_tier1=0, tier2=0, rwa=100, total_exposure=100)
    with pytest.raises(ValueError):
        rwa_from_exposures([(100, -0.5)])
