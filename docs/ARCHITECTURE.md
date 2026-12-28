# Architecture — `rationale-engine`

`rationale-engine` pairs a zero-dependency Pure Safe Rust (`#![forbid(unsafe_code)]`) UTF-8 scanner with a block-aware multi-decision Markdown parser, 42 epistemic rules across 7 families, MCDA +/-15% sensitivity analysis, and a 12-tool Stdio MCP server.

## Dual-Plane Pipeline

```text
Proposal Markdown + Domain Profile
  -> Machine Wire-Format Gate (LAW_07 bypass: JSON-RPC / Protobuf / SQL)
  -> Block-AST Parser (per-decision isolation + fenced code preservation)
  -> Pure Safe Rust Scanner (`rationale-rs`, O(N) UTF-8) / Python Fallback
  -> 42 Epistemic Rules + One-Way Door Gate + +/-15% MCDA Sensitivity
  -> 7-Law Rationale FSM + SVG Scorecard + SHA-256 Receipt
```

## Components

- `rust/` — Zero-crate Pure Safe Rust (`#![forbid(unsafe_code)]`) scanner.
- `src/rationale_engine/` — 6 domain profiles (`generic`, `software-engineering`, `ai-ml-systems`, `product-business`, `security-governance`, `scientific-research`), 7 export formats (including MADR 4.0), CLI (`rationale-engine`), and 12-tool Stdio MCP server.
- Existing deep references: [docs/spec.md](spec.md), [docs/ARCHITECTURE_AND_RATIONALE.md](ARCHITECTURE_AND_RATIONALE.md), [docs/USAGE_AND_EXAMPLES.md](USAGE_AND_EXAMPLES.md), and [docs/SPECIFICATION_AND_LIMITATIONS.md](SPECIFICATION_AND_LIMITATIONS.md).

## Safety & Verification Invariants

1. Zero runtime dependencies (`dependencies = []`, Python 3.10+).
2. Verification gate: `cargo test --manifest-path rust/Cargo.toml --release && ruff check src tests examples && mypy --strict src/rationale_engine && pytest -W error`.

# Architecture: rationale-engine

This document defines the dual-plane architecture, data flow, parity contract, operational invariants, and AIAG-VDA Failure Mode and Effects Analysis (FMEA) for `rationale-engine`.

## 1. System Overview

`rationale-engine` separates deterministic control-plane orchestration (zero-runtime-dependency Python `>=3.10`) from optional hot-path data-plane execution (Pure Safe Rust `#![forbid(unsafe_code)]` with exact pure-Python fallback).

## 2. End-to-End Pipeline

```text
  Caller (CLI / Python API / Stdio MCP)
                 |
                 v
  [Stage 1] Input Validation & Canonical Normalization
                 |     - Strict type/schema validation
                 |     - Control-byte & path-traversal guards
                 v
  [Stage 2] Deterministic Core Engine
                 |---> Optional Pure Safe Rust Worker (#![forbid(unsafe_code)])
                 |---> Pure-Python Reference Fallback (1:1 parity)
                 v
  [Stage 3] Structured Output & Verification Receipt
                 |     - Deterministic JSON ordering
                 |     - Reproducible exit codes (0 pass / non-zero fail)
                 v
  Downstream CI/CD Gate, Agent Harness, or Operator
```

## 3. Dual-Plane Parity Contract

1. **Zero mandatory runtime dependencies:** `pyproject.toml` keeps `dependencies = []` on the Python control plane.
2. **Bit-for-bit fallback parity:** Whenever a Rust worker binary is absent or disabled, the pure-Python fallback returns semantically identical results for shared golden fixtures.
3. **Fail-closed safety:** Invalid inputs, malformed payloads, or out-of-range parameters raise explicit typed errors or return non-zero exit codes rather than silently degrading.

## 4. Verification Pyramid

| Tier | Scope | Guarantee |
| :--- | :--- | :--- |
| Unit | Core functions, parsers, validators | Deterministic edge-case correctness |
| Integration | CLI, API, MCP, and fallback paths | End-to-end contract parity |
| Property | Randomized valid/invalid inputs | Idempotence & invariant preservation |
| Security / Fuzz | Malformed / hostile inputs | Zero unhandled crashes or injections |
| Documentation | `README.md` + `docs/*.md` | Reader-first accuracy & zero drift |

## 5. AIAG-VDA Failure Mode & Effects Analysis (FMEA)

| Failure Mode | Potential Effect | Root Cause | Severity | Mitigation | Verification |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Malformed input payload | Incorrect verdict or crash | Missing boundary check | High | Strict schema & type validation | Unit + fuzz tests |
| Rust/Python plane drift | Divergent outputs | Unsynced edit in one plane | High | Shared golden-fixture parity tests | CI parity gate |
| Worker binary missing | Slightly higher latency | Release crate not built | Low | Automatic pure-Python fallback | Fallback test |
| Unbounded input size | Memory/CPU exhaustion | No ceiling on input | High | Explicit size limits & timeouts | Stress/edge test |
| Non-deterministic ordering | Flaky CI receipts | Unsorted dicts/sets | Medium | Canonical sorted-key serialization | Property test |
| Doc/API drift | Operator misuse | Undocumented flag change | Medium | Automated doc quality audit | `audit_doc_quality.py` |

## 6. Operational Constraints

- Local-first, offline-safe execution with no mandatory external SaaS calls.
- Explicit exit codes and JSON output modes for CI/CD integration.
- No `unsafe` Rust blocks and no hidden global mutable state.

## 7. Related Documentation

- [README](../README.md)
- [Competitive Research](COMPETITIVE_RESEARCH.md)
