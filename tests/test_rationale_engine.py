"""Core TDD regression tests for parser isolation, Rust/Python parity, and multi-decision checks."""

from __future__ import annotations

from pathlib import Path

from rationale_engine import (
    analyze_rationale_fast,
    audit_rationale_fsm,
    fuzz_rationale_fsm,
    run_rationale_chain,
    verify_rationale,
)
from rationale_engine.rust_bridge import analyze_rationale_python, analyze_rationale_rust

SE_VALID_WITH_PROSE_MENTIONS = """---
title: POSIX Attachment Streaming
---
# Engineering Rationale: POSIX FD Streaming

## Decision 1: Descriptor-Pinned Streaming

### 1. CS / OS / Protocol Fundamentals
POSIX path strings are mutable directory-tree lookups, whereas an open file descriptor binds permanently to an inode. Even when intro prose mentions edge cases or trade-offs, only structural headings mark layers.

### 2. Threat Model / Failure Mode
Checking `Path.exists()` before `open()` creates a TOCTOU race window (CWE-367) where an attacker swaps a file for a symlink or FIFO (`CWE-400`).

### 3. Engineering Trade-off & Design Choice
Compare full-file RAM buffering vs kernel-enforced `O_NOFOLLOW` + `fstat`. Via Negativa: remove path-string heuristics while preserving `1.x` SemVer signatures (Two-Way Door).

### 4. Language Runtime & Stdlib Implementation
`encode_file()` calls `os.open(..., os.O_RDONLY | os.O_NOFOLLOW)`, checks `stat.S_ISREG(os.fstat(fd).st_mode)`, and streams via `os.fdopen(fd, "rb")`.

### 5. SDK / Package Use Cases & Edge Cases
Handles `TODO` tokens inside inline code and fenced blocks:
```python
# TODO: sample comment inside code fence should not fail audit
```
Shared temp volumes stay safe against symlink swaps, FIFOs, and `chunk_size=1`, with immediate rollback via feature flag.
"""


def test_prose_mentions_and_code_fences_do_not_trigger_false_positives() -> None:
    report = verify_rationale(SE_VALID_WITH_PROSE_MENTIONS, profile="auto")
    assert report.profile == "software-engineering"
    assert report.passed is True, report.summary()
    assert report.score == 100.0
    assert report.order_preserved is True
    assert report.order_violations == []
    assert report.shallow_warnings == []


def test_bare_todo_outside_code_fails() -> None:
    bad = SE_VALID_WITH_PROSE_MENTIONS + "\nTODO: finish rollout plan later.\n"
    report = verify_rationale(bad, profile="software-engineering")
    assert report.passed is False
    assert any(f["rule_id"] == "RAT-033" for f in report.findings)


def test_multi_decision_catches_second_broken_decision() -> None:
    multi = (
        SE_VALID_WITH_PROSE_MENTIONS
        + "\n## Decision 2: Cache Eviction\n\n### 1. CS / OS / Protocol Fundamentals\nLRU bounds memory.\n"
    )
    report = verify_rationale(multi, profile="software-engineering")
    assert report.decisions_evaluated == 2
    assert report.passed is False
    assert len(report.missing_layers) == 4


def test_one_way_door_requires_kill_criteria() -> None:
    no_kill = """# Proposal: Irreversible Schema Drop

## Decision 1: Drop Legacy Ledger Table

### 1. First-Principles Laws & Domain Axioms
Normalized append-only ledgers prevent double-entry drift across distributed workers.

### 2. Pre-Mortem Failure Modes, Risks & Asymmetry
Dropping the table is a One-Way Door: unmigrated tenants lose historical audit lines permanently.

### 3. Alternatives Matrix, Via Negativa & Reversibility Door
Compare immediate drop vs 90-day read-only archive view (One-Way Door).

### 4. Concrete Operational Mechanism & Ownership Bindings
Database Lead executes migration after 100% tenant sign-off and cold Parquet snapshot.

### 5. Stress Edge Cases, Metrics & Falsifiable Kill Criteria
Monitor query latency and zero-row mismatches across all active shards for 30 days.
"""
    report = verify_rationale(no_kill, profile="generic")
    assert report.passed is False
    assert any(f["rule_id"] == "RAT-032" for f in report.findings)


def test_rust_and_python_scanner_parity() -> None:
    py_res = analyze_rationale_python(SE_VALID_WITH_PROSE_MENTIONS)
    rust_res = analyze_rationale_rust(SE_VALID_WITH_PROSE_MENTIONS)
    assert rust_res is not None
    assert rust_res["backend"] == "rust"
    for key in (
        "words",
        "headings",
        "decision_blocks",
        "code_blocks",
        "todo_tbd_hits",
        "cwe_rfc_iso_tokens",
        "kill_criteria_hits",
        "sycophancy_hits",
    ):
        assert rust_res[key] == py_res[key], f"Mismatch on {key}: rust={rust_res[key]} py={py_res[key]}"

    fast_res = analyze_rationale_fast(SE_VALID_WITH_PROSE_MENTIONS)
    assert fast_res["backend"] == "python"


def test_zero_unsafe_and_zero_c_abi_invariant() -> None:
    root = Path(__file__).resolve().parent.parent
    lib_rs = (root / "rust" / "src" / "lib.rs").read_text(encoding="utf-8")
    main_rs = (root / "rust" / "src" / "main.rs").read_text(encoding="utf-8")
    cargo_toml = (root / "rust" / "Cargo.toml").read_text(encoding="utf-8")
    bridge_py = (root / "src" / "rationale_engine" / "rust_bridge.py").read_text(encoding="utf-8")
    rust_core_files = list((root / "src" / "rationale_engine" / "rust_core").glob("*.py"))

    assert "#![forbid(unsafe_code)]" in lib_rs
    assert "#![forbid(unsafe_code)]" in main_rs
    for forbidden in ("unsafe ", "unsafe{", 'extern "C"', "cdylib", "ctypes"):
        assert forbidden not in lib_rs
        assert forbidden not in main_rs
        assert forbidden not in cargo_toml
        assert forbidden not in bridge_py
        for rcf in rust_core_files:
            assert forbidden not in rcf.read_text(encoding="utf-8")


def test_7_law_fsm_fuzzer_and_wire_guard() -> None:
    fuzz = fuzz_rationale_fsm(trials=128, seed=42)
    assert fuzz["passed"] is True
    assert fuzz["completed"] == 128

    wire = audit_rationale_fsm('{"jsonrpc": "2.0", "method": "ping"}')
    assert wire["passed"] is False
    assert wire["wire_bypassed"] is True

    chain = run_rationale_chain(SE_VALID_WITH_PROSE_MENTIONS, profile="software-engineering")
    assert chain["passed"] is True
    assert len(chain["receipt_sha256"]) == 64
    assert "<svg" in chain["svg"]
