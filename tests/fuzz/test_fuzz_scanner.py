"""Fuzz tests for rationale-engine scanner."""

from __future__ import annotations

import pytest

from rationale_engine.rust_core import analyze_rationale_fast


def test_scanner_fuzz_corpus() -> None:
    corpus = [
        "",
        "---\ntitle: x\n---\n",
        "```python\njust_once()\n```\njust_once todo_list",
        "## Decision 1: Test\nGreat idea! Rollback if p99 > 10 ms.",
    ]
    for item in corpus:
        py_res = analyze_rationale_fast(item, prefer_rust=False)
        rs_res = analyze_rationale_fast(item, prefer_rust=True)
        assert py_res["weasel_hits"] == rs_res["weasel_hits"]
        assert py_res["todo_tbd_hits"] == rs_res["todo_tbd_hits"]


@pytest.mark.fuzz_long
def test_atheris_entrypoint_importable() -> None:
    pytest.importorskip("atheris")

    def _one_input(data: bytes) -> None:
        analyze_rationale_fast(data.decode("utf-8", errors="ignore"), prefer_rust=False)

    _one_input(b"test")
