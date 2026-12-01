"""Quickstart demonstrating Generic + Software Engineering rationales, MCDA, Export, and Chain."""

from __future__ import annotations

from rationale_engine import (
    evaluate_tradeoff_matrix,
    export_rationale,
    render_rationale_template,
    run_rationale_chain,
    verify_rationale,
)

GENERIC_DECISION = """# Proposal Rationale: Regional Hub Consolidation

## Decision 1: Consolidate 3 Regional Warehouses into 1 Automated Hub

### 1. First-Principles Laws & Domain Axioms
Inventory holding cost scales with square-root safety stock across independent nodes, while fixed lease overhead is linear per site.

### 2. Pre-Mortem Failure Modes, Risks & Asymmetry
If a regional carrier strike blocks the single hub, 100% of same-day deliveries stall (downside tail risk) versus 33% under 3 sites.

### 3. Alternatives Matrix, Via Negativa & Reversibility Door
Compare 3-site status quo, 2-hub partial merge, and 1-hub consolidation (One-Way Door on 5-year lease). Via Negativa: drop 40% slow-moving SKUs before expanding square footage.

### 4. Concrete Operational Mechanism & Ownership Bindings
Operations Director owns the 90-day transition SLA, dual-carrier failover contracts, and weekly unit-cost variance tracking.

### 5. Stress Edge Cases, Metrics & Falsifiable Kill Criteria
Stress-test peak holiday volume at 2.5x baseline; kill criteria / abort trigger: if on-time delivery drops below 97.5% for 14 days, activate regional 3PL overflow.
"""


def main() -> None:
    report = verify_rationale(GENERIC_DECISION, profile="generic")
    print("Generic Report:", report.passed, report.score)

    chain = run_rationale_chain(GENERIC_DECISION, profile="generic")
    print("Chain Receipt:", chain["receipt_sha256"][:16], "FSM:", chain["fsm"]["score"])

    mcda = evaluate_tradeoff_matrix(
        options=[
            {"name": "1-Hub Consolidated", "scores": {"cost": 9.0, "resilience": 5.5, "speed": 7.5}, "complexity": 4.0},
            {"name": "2-Hub Regional", "scores": {"cost": 7.0, "resilience": 8.0, "speed": 8.0}, "complexity": 3.0},
        ],
        weights={"cost": 0.45, "resilience": 0.35, "speed": 0.20},
    )
    print("MCDA Winner:", mcda["winner"], "Fragile:", mcda["fragile_flip_detected"])

    se_template = render_rationale_template("POSIX FD Streaming", profile="software-engineering")
    print("SE Template chars:", len(se_template))
    madr = export_rationale("POSIX FD Streaming", profile="software-engineering", fmt="madr")
    print("MADR lines:", len(madr.splitlines()))


if __name__ == "__main__":
    main()
