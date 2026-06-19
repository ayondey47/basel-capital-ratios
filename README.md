# Basel III Capital Ratios

[![tests](https://github.com/ayondey47/basel-capital-ratios/actions/workflows/tests.yml/badge.svg)](https://github.com/ayondey47/basel-capital-ratios/actions/workflows/tests.yml)

Compute a bank's **Basel III capital adequacy** ratios — CET1, Tier 1, Total
capital, and the leverage ratio — and check them against regulatory minimums plus
the capital-conservation and countercyclical buffers. Pure stdlib.

```
Tier 1 = CET1 + Additional Tier 1
Total  = Tier 1 + Tier 2

CET1 ratio     = CET1   / RWA
Tier 1 ratio   = Tier 1 / RWA
Total ratio    = Total  / RWA
Leverage ratio = Tier 1 / total exposure   (unweighted)
```

| Requirement | Minimum |
|-------------|---------|
| CET1 | 4.5% (+2.5% conservation buffer → 7.0%) |
| Tier 1 | 6.0% |
| Total capital | 8.0% |
| Leverage | 3.0% |

## Use it

```bash
python cli.py --demo
python cli.py --cet1 120 --at1 20 --tier2 30 --rwa 1000 --exposure 2000 --ccb 0.01
```

```python
from basel_capital import CapitalInputs, compute_ratios, check_compliance, rwa_from_exposures

rwa = rwa_from_exposures([(1000, 0.0), (500, 0.35), (800, 1.0)])   # 975
inp = CapitalInputs(cet1=120, additional_tier1=20, tier2=30, rwa=1000,
                    total_exposure=2000, countercyclical_buffer=0.01)
compute_ratios(inp)            # CET1 12%, Tier1 14%, Total 17%, Leverage 7%
for c in check_compliance(inp):
    print(c.name, c.ratio, c.required, c.passed, c.headroom)
```

## Tests

```bash
pytest -q
```

Cover the tier stacking and ratio math, the leverage ratio using unweighted
exposure, a CET1 level that clears the 4.5% hard minimum but **fails the 7%
buffered requirement**, the countercyclical buffer raising the bar, a
total-capital breach, and RWA from risk-weighted exposures. Python
3.10 / 3.11 / 3.12. Stdlib only.

---

*Part of a banking-regulation portfolio by
[Ayon Dey](https://github.com/ayondey47). MIT licensed.*
