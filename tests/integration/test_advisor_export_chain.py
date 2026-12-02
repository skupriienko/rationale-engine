"""Integration tests for rigor advisor, chain, and multi-format export."""

from __future__ import annotations

from rationale_engine import advise_rationale_usage, export_rationale, run_rationale_chain


def test_advisor_and_export_integration() -> None:
    advice = advise_rationale_usage(
        "Drop legacy table",
        door_type="one_way",
        audience="ceo_board_investor",
    )
    assert advice["rigor_tier"] == "strict_one_way_gate"
    for fmt in ("5-layer", "madr", "github-pr", "executive-memo", "y-statement", "ml-design-doc", "agent-handoff"):
        rendered = export_rationale("Adopt SQLite WAL", profile="software-engineering", fmt=fmt)
        assert "SQLite WAL" in rendered

    doc = export_rationale("Adopt SQLite WAL", profile="software-engineering", fmt="5-layer")
    chain = run_rationale_chain(doc, profile="software-engineering")
    assert "score" in chain["report"]
