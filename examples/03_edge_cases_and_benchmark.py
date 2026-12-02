"""Edge cases & benchmark: Rust vs Python parity on snake_case tokens."""

from __future__ import annotations

from rationale_engine.rust_core import (
    analyze_rationale_fast,
    benchmark_backends,
    is_rust_available,
)


def main() -> None:
    sample = "## Decision 1: Helpers\nUse `just_once` and todo_list helpers; rollback if p99 > 20 ms.\n"
    py_res = analyze_rationale_fast(sample, prefer_rust=False)
    rs_res = analyze_rationale_fast(sample, prefer_rust=True)
    if py_res["weasel_hits"] != rs_res["weasel_hits"]:
        raise RuntimeError("weasel_hits parity mismatch")
    if py_res["todo_tbd_hits"] != rs_res["todo_tbd_hits"]:
        raise RuntimeError("todo_tbd_hits parity mismatch")
    bench = benchmark_backends(sample, iterations=50)
    print("Rust available:", is_rust_available(), "Bench:", bench)


if __name__ == "__main__":
    main()
