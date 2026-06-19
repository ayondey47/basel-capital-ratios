"""Basel III capital ratio calculations.

Capital tiers stack: **Tier 1 = CET1 + Additional Tier 1**, **Total capital =
Tier 1 + Tier 2**. The risk-based ratios divide each tier by **risk-weighted
assets (RWA)**; the **leverage ratio** divides Tier 1 by total (unweighted)
exposure.

Regulatory minimums (Basel III):

    CET1            >= 4.5%   (+ 2.5% capital-conservation buffer => 7.0%)
    Tier 1          >= 6.0%
    Total capital   >= 8.0%
    Leverage        >= 3.0%

A countercyclical buffer (0-2.5%, jurisdiction-set) adds to the CET1 requirement.
"""
from __future__ import annotations

from dataclasses import dataclass

MINIMUMS = {
    "cet1": 0.045,
    "tier1": 0.060,
    "total": 0.080,
    "leverage": 0.030,
}
CONSERVATION_BUFFER = 0.025


@dataclass
class CapitalInputs:
    cet1: float                 # Common Equity Tier 1 capital
    additional_tier1: float     # AT1 capital
    tier2: float                # Tier 2 capital
    rwa: float                  # risk-weighted assets
    total_exposure: float       # leverage-ratio denominator (unweighted)
    countercyclical_buffer: float = 0.0

    def __post_init__(self):
        if self.rwa <= 0:
            raise ValueError("rwa must be positive")
        if self.total_exposure <= 0:
            raise ValueError("total_exposure must be positive")
        if min(self.cet1, self.additional_tier1, self.tier2) < 0:
            raise ValueError("capital amounts must be non-negative")

    @property
    def tier1_capital(self) -> float:
        return self.cet1 + self.additional_tier1

    @property
    def total_capital(self) -> float:
        return self.tier1_capital + self.tier2


@dataclass
class CapitalRatios:
    cet1_ratio: float
    tier1_ratio: float
    total_ratio: float
    leverage_ratio: float


def compute_ratios(inp: CapitalInputs) -> CapitalRatios:
    return CapitalRatios(
        cet1_ratio=inp.cet1 / inp.rwa,
        tier1_ratio=inp.tier1_capital / inp.rwa,
        total_ratio=inp.total_capital / inp.rwa,
        leverage_ratio=inp.tier1_capital / inp.total_exposure,
    )


@dataclass
class ComplianceCheck:
    name: str
    ratio: float
    required: float
    passed: bool
    headroom: float             # ratio - required (signed, in ratio terms)


def check_compliance(inp: CapitalInputs) -> list[ComplianceCheck]:
    """Check each ratio against its minimum (CET1 includes the buffers)."""
    r = compute_ratios(inp)
    cet1_required = MINIMUMS["cet1"] + CONSERVATION_BUFFER + inp.countercyclical_buffer
    checks = [
        ("CET1", r.cet1_ratio, cet1_required),
        ("Tier 1", r.tier1_ratio, MINIMUMS["tier1"]),
        ("Total capital", r.total_ratio, MINIMUMS["total"]),
        ("Leverage", r.leverage_ratio, MINIMUMS["leverage"]),
    ]
    return [
        ComplianceCheck(name=n, ratio=val, required=req,
                        passed=val >= req, headroom=val - req)
        for n, val, req in checks
    ]


def rwa_from_exposures(exposures: list[tuple[float, float]]) -> float:
    """Risk-weighted assets from (exposure_amount, risk_weight) pairs."""
    total = 0.0
    for amount, weight in exposures:
        if amount < 0 or weight < 0:
            raise ValueError("exposure and risk weight must be non-negative")
        total += amount * weight
    return total
