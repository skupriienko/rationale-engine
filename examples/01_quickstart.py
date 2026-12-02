"""Quickstart: advise rigor and verify a 5-layer proposal."""

from __future__ import annotations

from rationale_engine import advise_rationale_usage, run_rationale_chain

SAMPLE = """## Decision 1: Bounded In-Memory Cache
### 1. CS / OS / Protocol Fundamentals
Bounded RAM LRU lookup trades memory for O(1) read latency over network I/O.
### 2. Threat Model / Failure Mode
Unbounded keys risk OOM (CWE-400) and thundering herd on cold start.
### 3. Engineering Trade-off & Reversibility Door
In-process LRU vs Redis cluster; Two-Way Door reversible via feature flag, N.x safe.
### 4. Language Runtime & Stdlib Implementation
`functools.lru_cache(maxsize=4096)` guarded by `threading.RLock` with 60s TTL.
### 5. Edge Cases & Kill Criteria
Empty cache cold-start capped at 50 req/s; rollback if p99 > 40 ms or RSS > 256 MB.
"""


def main() -> None:
    advice = advise_rationale_usage(
        "Adopt bounded LRU cache for hot metadata",
        door_type="two_way",
        audience="staff_principal_engineer",
    )
    res = run_rationale_chain(SAMPLE, profile="software-engineering")
    print("Rigor tier:", advice["rigor_tier"], "Passed:", res["passed"], "Score:", res["report"]["score"])


if __name__ == "__main__":
    main()
