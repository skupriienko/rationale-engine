"""Multi-Criteria Decision Analysis (MCDA) with +/-15% weight-perturbation sensitivity."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class OptionScore:
    """Weighted score and Via Negativa complexity penalty for one option."""

    option: str
    raw_weighted_score: float
    net_score: float
    complexity_penalty: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "option": self.option,
            "raw_weighted_score": round(self.raw_weighted_score, 4),
            "net_score": round(self.net_score, 4),
            "complexity_penalty": round(self.complexity_penalty, 4),
        }


def evaluate_tradeoff_matrix(
    options: Sequence[Mapping[str, Any]],
    weights: Mapping[str, float],
    *,
    perturbation: float = 0.15,
    complexity_weight: float = 0.10,
) -> dict[str, Any]:
    """Rank decision alternatives and test whether +/-15% weight shifts flip the winner.

    Each entry in `options` should provide:
      - `name`: str
      - `scores`: dict[criterion, float in 0..10]
      - optional `complexity`: float in 0..10 (Via Negativa penalty; default 0)
    """
    if not options:
        raise ValueError("At least one option is required for MCDA evaluation.")
    if not weights:
        raise ValueError("At least one criterion weight is required.")
    total_w = sum(float(v) for v in weights.values())
    if total_w <= 0:
        raise ValueError("Sum of criterion weights must be positive.")

    norm_weights = {str(k): float(v) / total_w for k, v in weights.items()}
    pct = max(0.01, min(float(perturbation), 0.50))

    def _score_all(w_map: dict[str, float]) -> list[OptionScore]:
        ranked: list[OptionScore] = []
        for opt in options:
            name = str(opt.get("name", "Unnamed Option"))
            scores = opt.get("scores", {})
            if not isinstance(scores, Mapping):
                raise ValueError(f"Option '{name}' scores must be a mapping.")
            raw = sum(w_map[c] * float(scores.get(c, 0.0)) for c in w_map)
            comp = float(opt.get("complexity", 0.0)) * complexity_weight
            ranked.append(
                OptionScore(option=name, raw_weighted_score=raw, net_score=raw - comp, complexity_penalty=comp)
            )
        ranked.sort(key=lambda item: item.net_score, reverse=True)
        return ranked

    baseline = _score_all(norm_weights)
    winner = baseline[0].option
    margin = (
        round(baseline[0].net_score - baseline[1].net_score, 4)
        if len(baseline) > 1
        else round(baseline[0].net_score, 4)
    )

    flips: list[dict[str, Any]] = []
    if len(baseline) > 1:
        for crit in norm_weights:
            for factor, direction in ((1.0 + pct, f"+{int(pct * 100)}%"), (1.0 - pct, f"-{int(pct * 100)}%")):
                perturbed = dict(norm_weights)
                perturbed[crit] = max(0.0001, perturbed[crit] * factor)
                p_sum = sum(perturbed.values())
                perturbed = {k: v / p_sum for k, v in perturbed.items()}
                p_ranked = _score_all(perturbed)
                if p_ranked[0].option != winner:
                    flips.append(
                        {
                            "criterion": crit,
                            "perturbation": direction,
                            "new_winner": p_ranked[0].option,
                            "new_margin": round(p_ranked[0].net_score - p_ranked[1].net_score, 4),
                        }
                    )

    return {
        "winner": winner,
        "margin": margin,
        "fragile_flip_detected": len(flips) > 0,
        "sensitivity_flips": flips,
        "perturbation_pct": round(pct * 100.0, 1),
        "normalized_weights": {k: round(v, 4) for k, v in norm_weights.items()},
        "ranking": [item.to_dict() for item in baseline],
    }
