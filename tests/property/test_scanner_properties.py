"""Property-based tests for Rust/Python scanner parity."""

from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st

from rationale_engine.rust_core import analyze_rationale_fast, is_rust_available


@given(st.text(alphabet="abcdefghijklmnopqrstuvwxyz_0123456789 \n#-`", max_size=120))
@settings(max_examples=40, deadline=None)
def test_scanner_rust_python_parity(sample: str) -> None:
    py_res = analyze_rationale_fast(sample, prefer_rust=False)
    if is_rust_available():
        rs_res = analyze_rationale_fast(sample, prefer_rust=True)
        assert rs_res["weasel_hits"] == py_res["weasel_hits"]
        assert rs_res["todo_tbd_hits"] == py_res["todo_tbd_hits"]
        assert rs_res["kill_criteria_hits"] == py_res["kill_criteria_hits"]
