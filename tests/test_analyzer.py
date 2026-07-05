import math

import pytest

from ab_test_analyzer.analyzer import analyze


def test_clear_winner_b():
    result = analyze(conversions_a=100, visitors_a=10_000, conversions_b=150, visitors_b=10_000)
    assert result.variant_b_rate > result.variant_a_rate
    assert result.significant
    assert "Ship Variant B" in result.recommendation


def test_no_significant_difference():
    result = analyze(conversions_a=50, visitors_a=1_000, conversions_b=52, visitors_b=1_000)
    assert not result.significant
    assert "No clear winner" in result.recommendation


def test_variant_a_wins():
    result = analyze(conversions_a=200, visitors_a=5_000, conversions_b=120, visitors_b=5_000)
    assert result.variant_a_rate > result.variant_b_rate
    assert result.significant
    assert "Ship Variant A" in result.recommendation


def test_p_value_bounds():
    result = analyze(conversions_a=0, visitors_a=1_000, conversions_b=0, visitors_b=1_000)
    assert result.p_value == pytest.approx(1.0)
    assert not result.significant


def test_invalid_inputs():
    with pytest.raises(ValueError):
        analyze(conversions_a=10, visitors_a=0, conversions_b=5, visitors_b=100)
    with pytest.raises(ValueError):
        analyze(conversions_a=200, visitors_a=100, conversions_b=5, visitors_b=100)


def test_z_score_direction():
    result = analyze(conversions_a=10, visitors_a=1_000, conversions_b=30, visitors_b=1_000)
    assert result.z_score > 0
    assert 0 <= result.p_value <= 1


def test_cli_json(capsys):
    from ab_test_analyzer.cli import main

    code = main(
        [
            "--conversions-a",
            "100",
            "--visitors-a",
            "10000",
            "--conversions-b",
            "120",
            "--visitors-b",
            "10000",
            "--json",
        ]
    )
    assert code == 0
    out = capsys.readouterr().out
    assert '"p_value"' in out
