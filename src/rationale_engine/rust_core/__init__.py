"""Pure Safe Rust scanner bridge with 1:1 Python fallback."""

from __future__ import annotations

from typing import Any

from .fallback import analyze_rationale_python
from .worker import (
    _close_rust_worker,
    _find_rust_binary,
    analyze_rationale_rust,
    benchmark_backends,
    is_rust_available,
)


def analyze_rationale_fast(text: str, *, prefer_rust: bool = False) -> dict[str, Any]:
    """Scan rationale Markdown in-process (Python) or via the safe `rationale-rs` binary when requested."""
    if prefer_rust:
        rust_out = analyze_rationale_rust(text)
        if rust_out is not None:
            return rust_out
    return analyze_rationale_python(text)


__all__ = [
    "_close_rust_worker",
    "_find_rust_binary",
    "analyze_rationale_fast",
    "analyze_rationale_python",
    "analyze_rationale_rust",
    "benchmark_backends",
    "is_rust_available",
]
