"""Real-world pipeline: MCDA +/-15% sensitivity + multi-format export."""

from __future__ import annotations

from rationale_engine import evaluate_tradeoff_matrix, export_rationale


def main() -> None:
    options = [
        {"name": "SQLite WAL", "latency": 0.9, "ops_simplicity": 0.95, "complexity": 0.15},
        {"name": "Postgres Cluster", "latency": 0.75, "ops_simplicity": 0.45, "complexity": 0.65},
    ]
    weights = {"latency": 0.5, "ops_simplicity": 0.5}
    mcda = evaluate_tradeoff_matrix(options, weights, perturbation=0.15)
    doc = export_rationale("Adopt SQLite WAL", profile="software-engineering", fmt="madr")
    print("MCDA winner:", mcda["winner"], "Fragile:", mcda["fragile_flip_detected"])
    print("MADR bytes :", len(doc))


if __name__ == "__main__":
    main()
