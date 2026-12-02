"""Targeted mutation-killing tests for MCDA and rigor advisor."""

from __future__ import annotations

from rationale_engine.advisor import advise_rationale_usage
from rationale_engine.mcda import evaluate_tradeoff_matrix


def test_mcda_scoring_and_sensitivity() -> None:
    options = [
        {"name": "A", "speed": 0.9, "cost": 0.8, "complexity": 0.1},
        {"name": "B", "speed": 0.4, "cost": 0.5, "complexity": 0.6},
    ]
    res = evaluate_tradeoff_matrix(options, {"speed": 0.5, "cost": 0.5}, perturbation=0.15)
    assert res["winner"] == "A"
    assert res["fragile_flip_detected"] is False


def test_advisor_bypass_vs_strict() -> None:
    trivial = advise_rationale_usage("Fix typo in README", door_type="two_way")
    assert trivial["rigor_tier"] == "bypass"
    strict = advise_rationale_usage("Irreversible schema drop", door_type="one_way")
    assert strict["rigor_tier"] == "strict_one_way_gate"
