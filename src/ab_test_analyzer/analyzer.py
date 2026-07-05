"""Two-proportion z-test for A/B conversion experiments."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class ABTestResult:
    variant_a_rate: float
    variant_b_rate: float
    lift_pct: float
    z_score: float
    p_value: float
    significant: bool
    recommendation: str


def _normal_cdf(x: float) -> float:
    """Standard normal CDF via error function."""
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _two_tailed_p_value(z: float) -> float:
    return 2.0 * (1.0 - _normal_cdf(abs(z)))


def analyze(
    conversions_a: int,
    visitors_a: int,
    conversions_b: int,
    visitors_b: int,
    alpha: float = 0.05,
) -> ABTestResult:
    """Compare two conversion rates and return stats plus a plain-English verdict."""
    if visitors_a <= 0 or visitors_b <= 0:
        raise ValueError("visitor counts must be positive")
    if not (0 <= conversions_a <= visitors_a):
        raise ValueError("variant A conversions must be between 0 and visitors")
    if not (0 <= conversions_b <= visitors_b):
        raise ValueError("variant B conversions must be between 0 and visitors")
    if not 0 < alpha < 1:
        raise ValueError("alpha must be between 0 and 1")

    rate_a = conversions_a / visitors_a
    rate_b = conversions_b / visitors_b
    pooled = (conversions_a + conversions_b) / (visitors_a + visitors_b)
    se = math.sqrt(pooled * (1.0 - pooled) * (1.0 / visitors_a + 1.0 / visitors_b))

    if se == 0:
        z = 0.0
        p_value = 1.0
    else:
        z = (rate_b - rate_a) / se
        p_value = _two_tailed_p_value(z)

    lift_pct = ((rate_b - rate_a) / rate_a * 100.0) if rate_a > 0 else (100.0 if rate_b > 0 else 0.0)
    significant = p_value < alpha
    recommendation = _recommendation(rate_a, rate_b, lift_pct, p_value, alpha, significant)

    return ABTestResult(
        variant_a_rate=rate_a,
        variant_b_rate=rate_b,
        lift_pct=lift_pct,
        z_score=z,
        p_value=p_value,
        significant=significant,
        recommendation=recommendation,
    )


def _recommendation(
    rate_a: float,
    rate_b: float,
    lift_pct: float,
    p_value: float,
    alpha: float,
    significant: bool,
) -> str:
    a_pct = rate_a * 100
    b_pct = rate_b * 100

    if not significant:
        return (
            f"No clear winner yet. Variant A converts at {a_pct:.2f}%, "
            f"Variant B at {b_pct:.2f}% (lift {lift_pct:+.1f}%). "
            f"The difference is not statistically significant (p={p_value:.4f}, "
            f"threshold {alpha}). Keep the test running or ship the safer default."
        )

    winner = "B" if rate_b > rate_a else "A"
    loser = "A" if winner == "B" else "B"
    winner_rate = max(rate_a, rate_b)
    return (
        f"Ship Variant {winner}. It converts at {winner_rate * 100:.2f}% vs "
        f"Variant {loser} at {min(rate_a, rate_b) * 100:.2f}% "
        f"({abs(lift_pct):.1f}% relative lift, p={p_value:.4f}). "
        f"The result is significant at the {alpha} level."
    )
