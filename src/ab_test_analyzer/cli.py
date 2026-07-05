"""CLI for A/B test analysis."""

from __future__ import annotations

import argparse
import json
import sys

from ab_test_analyzer.analyzer import analyze


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Analyze two-variant conversion experiments."
    )
    parser.add_argument("--conversions-a", type=int, required=True, help="Conversions in variant A")
    parser.add_argument("--visitors-a", type=int, required=True, help="Visitors in variant A")
    parser.add_argument("--conversions-b", type=int, required=True, help="Conversions in variant B")
    parser.add_argument("--visitors-b", type=int, required=True, help="Visitors in variant B")
    parser.add_argument("--alpha", type=float, default=0.05, help="Significance level (default 0.05)")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    args = parser.parse_args(argv)

    try:
        result = analyze(
            args.conversions_a,
            args.visitors_a,
            args.conversions_b,
            args.visitors_b,
            alpha=args.alpha,
        )
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(
            json.dumps(
                {
                    "variant_a_rate": result.variant_a_rate,
                    "variant_b_rate": result.variant_b_rate,
                    "lift_pct": result.lift_pct,
                    "z_score": result.z_score,
                    "p_value": result.p_value,
                    "significant": result.significant,
                    "recommendation": result.recommendation,
                },
                indent=2,
            )
        )
    else:
        print(f"Variant A conversion rate: {result.variant_a_rate * 100:.2f}%")
        print(f"Variant B conversion rate: {result.variant_b_rate * 100:.2f}%")
        print(f"Relative lift (B vs A):      {result.lift_pct:+.2f}%")
        print(f"Z-score:                     {result.z_score:.4f}")
        print(f"P-value:                     {result.p_value:.4f}")
        print(f"Significant at {args.alpha}:       {'yes' if result.significant else 'no'}")
        print()
        print(result.recommendation)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
