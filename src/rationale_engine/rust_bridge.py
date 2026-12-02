"""Compatibility shim re-exporting `rationale_engine.rust_core`."""

from __future__ import annotations

from .rust_core import (
    _close_rust_worker,
    _find_rust_binary,
    analyze_rationale_fast,
    analyze_rationale_python,
    analyze_rationale_rust,
    benchmark_backends,
    is_rust_available,
)

__all__ = [
    "_close_rust_worker",
    "_find_rust_binary",
    "analyze_rationale_fast",
    "analyze_rationale_python",
    "analyze_rationale_rust",
    "benchmark_backends",
    "is_rust_available",
]
