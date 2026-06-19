"""Basel III capital ratios CLI.

    python cli.py --demo
    python cli.py --cet1 120 --at1 20 --tier2 30 --rwa 1000 --exposure 2000 --ccb 0.01
"""
from __future__ import annotations

import argparse

from basel_capital import CapitalInputs, check_compliance, compute_ratios


def _print(inp):
    r = compute_ratios(inp)
    print("=== Basel III capital ratios ===")
    print(f"  CET1 ratio:      {r.cet1_ratio:7.2%}")
    print(f"  Tier 1 ratio:    {r.tier1_ratio:7.2%}")
    print(f"  Total ratio:     {r.total_ratio:7.2%}")
    print(f"  Leverage ratio:  {r.leverage_ratio:7.2%}")
    print("\n=== Compliance ===")
    for c in check_compliance(inp):
        mark = "PASS" if c.passed else "FAIL"
        print(f"  [{mark}] {c.name:14} {c.ratio:6.2%} vs {c.required:6.2%}  "
              f"headroom {c.headroom:+.2%}")
    print()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Basel III capital ratios")
    parser.add_argument("--cet1", type=float)
    parser.add_argument("--at1", type=float, default=0.0)
    parser.add_argument("--tier2", type=float, default=0.0)
    parser.add_argument("--rwa", type=float)
    parser.add_argument("--exposure", type=float)
    parser.add_argument("--ccb", type=float, default=0.0, help="countercyclical buffer")
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args(argv)

    if args.demo:
        _print(CapitalInputs(cet1=120, additional_tier1=20, tier2=30, rwa=1000,
                             total_exposure=2000, countercyclical_buffer=0.01))
        return
    if args.cet1 is not None and args.rwa and args.exposure:
        _print(CapitalInputs(cet1=args.cet1, additional_tier1=args.at1, tier2=args.tier2,
                             rwa=args.rwa, total_exposure=args.exposure,
                             countercyclical_buffer=args.ccb))
        return
    parser.print_help()


if __name__ == "__main__":
    main()
