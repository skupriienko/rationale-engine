"""Unit tests for rationale_engine.rust_core snake_case parity and worker."""

from __future__ import annotations

from rationale_engine.rust_bridge import analyze_rationale_fast, is_rust_available


def test_snake_case_parity_and_default_backend() -> None:
    doc = "## Decision 1: Helpers\nUse just_once and todo_list helpers; rollback if p99 > 20 ms.\n"
    default_res = analyze_rationale_fast(doc)
    assert default_res["backend"] == "python"
    assert default_res["weasel_hits"] == 0
    assert default_res["todo_tbd_hits"] == 0

    if is_rust_available():
        rust_res = analyze_rationale_fast(doc, prefer_rust=True)
        assert rust_res["backend"] == "rust"
        assert rust_res["weasel_hits"] == default_res["weasel_hits"]
        assert rust_res["todo_tbd_hits"] == default_res["todo_tbd_hits"]
        assert rust_res["kill_criteria_hits"] == default_res["kill_criteria_hits"]
