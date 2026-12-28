# rationale-engine — Architecture

## 1. Architectural Overview

`rationale-engine` (`v2.0.5`) is a zero-dependency, dual-plane verification engine for Architecture Decision Records (ADRs), RFCs, product bets, security hardening memos, and scientific protocols. It separates high-throughput, byte-safe UTF-8 scanning in a Pure Safe Rust worker (`#![forbid(unsafe_code)]`) from block-level Markdown AST parsing, 42-rule epistemic auditing, +/-15% MCDA sensitivity analysis, 7-Law FSM verification, multi-format export, and stdio JSON-RPC 2.0 MCP serving in Python (`src/rationale_engine/`).

The engine operates strictly on explicit input documents with zero network calls, zero database state, and zero LLM API keys. Machine wire formats (`JSON-RPC`, `Protobuf`, `SQL DDL`) are bypassed automatically under `LAW_07` so automated pipelines never corrupt protocol payloads.

## 2. Dual-Plane Pipeline Diagram

```text
+-----------------------------------------------------------------------------+
|                         CONTROL PLANE (Python 3.10+)                        |
|                                                                             |
|  Proposal Markdown + Domain Profile (generic / software-engineering / ...)  |
|                                     |                                       |
|                                     v                                       |
|  [pipeline.py]  Wire-Format Bypass Gate (LAW_07: skip JSON-RPC/Proto/SQL)   |
|                                     |                                       |
|                                     v                                       |
|  [parser.py]    Block-AST Parser (multi-decision split + fence isolation)   |
|                                     |                                       |
|         +---------------------------+---------------------------+           |
|         v                                                       v           |
|  [rust_bridge.py] -> [rust_core / rationale-rs]         [advisor.py]        |
|  O(N) UTF-8 scanner (#![forbid(unsafe_code)])           8-audience rigor    |
|  (exact pure-Python fallback if unbuilt)                tier selection      |
|         |                                                       |           |
|         +---------------------------+---------------------------+           |
|                                     v                                       |
|  [epistemic_rules.py] 42 Epistemic Rules across 7 families                  |
|                       (incl. anti-sycophancy & ML baseline gates)           |
|                                     |                                       |
|         +---------------------------+---------------------------+           |
|         v                           v                           v           |
|  [auditor.py]                [mcda.py]                   [fsm.py]           |
|  5-layer completeness        Weighted MCDA +             7-Law Epistemic    |
|  & pre-mortem scoring        +/-15% flip check           FSM evaluation     |
|         |                           |                           |           |
|         +---------------------------+---------------------------+           |
|                                     v                                       |
|  [formats.py] 7 export formats (MADR 4.0, GitHub PR, Exec Memo, ...)        |
|  [svg.py]     Light-atelier SVG scorecard + SHA-256 verification receipt    |
|  [cli.py] / [mcp_server.py]  CLI binary + 12-tool Stdio MCP server          |
+-----------------------------------------------------------------------------+
```

## 3. Source Module Map (`src/rationale_engine/`)

| Module | Primary Responsibility | Key Contracts / Guarantees |
| :--- | :--- | :--- |
| `pipeline.py` | End-to-end 6-stage `run_rationale_chain()` orchestrator | Deterministic stage order; mints SHA-256 receipt |
| `parser.py` | Block-aware multi-decision Markdown AST parser | Isolates fenced code blocks so `TODO` inside code never trips rules |
| `rust_bridge.py` | Bridge to Pure Safe Rust UTF-8 worker (`rationale-rs`) | Automatic 1:1 parity fallback to pure Python |
| `rust_core/` | Packaged Rust core bindings & pure-Python parity layer | Zero `unsafe` code (`#![forbid(unsafe_code)]`) |
| `epistemic_rules.py` | 42 epistemic rules across 7 families | Covers anti-sycophancy, ML baselines, and CWE threat modeling |
| `auditor.py` | 5-layer completeness, pre-mortem, and door-type scoring | Produces deterministic `score` in `[0.0, 100.0]` |
| `mcda.py` | Weighted Multi-Criteria Decision Analysis | Perturbs weights by `+/-15%` to expose `fragile_flip_detected` |
| `fsm.py` | 7-Law Epistemic Finite State Machine | Enforces strict one-way door gates and wire-format bypass |
| `profiles.py` | 6 built-in domain profiles + `register_domain_profile()` | `generic`, `software-engineering`, `ai-ml-systems`, `product-business`, `security-governance`, `scientific-research` |
| `advisor.py` | Rigor-tier advisor across 8 audiences & AI stages | Recommends `bypass` through `strict_one_way_gate` |
| `formats.py` | 7 export formats (`export_rationale()`) | Renders 5-layer, MADR 4.0, GitHub PR, Executive Memo, etc. |
| `svg.py` | Light-atelier SVG scorecard renderer | Pure string generation; zero external plotting deps |
| `cli.py` | Command-line entrypoint (`rationale-engine`) | Subcommands: `template`, `verify`, `chain`, `export`, `mcp` |
| `mcp_server.py` | Stdio JSON-RPC 2.0 MCP server (12 tools) | Bounded line framing; never pollutes stdout with logs |

## 4. Core Design Invariants

1. **Zero Runtime Dependencies**: `pyproject.toml` declares `dependencies = []`; the package installs and runs on Python 3.10+ stdlib alone.
2. **Fence & Wire-Format Isolation**: `parser.py` strips fenced code blocks prior to rule scanning, and `LAW_07` bypasses machine wire formats (`JSON-RPC`, `Protobuf`, `SQL DDL`).
3. **1:1 Rust/Python Parity**: Every metric returned by the Pure Safe Rust worker matches the pure-Python fallback deterministically; `rust_bridge.py` degrades transparently if the binary is absent.
4. **Mutation-Tested Core Math**: `pyproject.toml` configures `mutmut` targeting `src/rationale_engine/mcda.py` and `src/rationale_engine/fsm.py` to ensure sensitivity and state-transition invariants are genuinely exercised by tests.
5. **Reproducible Receipts**: Every `run_rationale_chain()` execution emits a deterministic SHA-256 receipt bound to input text, profile, and rule findings.

## 5. AIAG-VDA FMEA (Failure Mode and Effects Analysis)

| ID | Failure Mode | Potential Effect | S | O | D | RPN | Mitigation & Control |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| F1 | Rust scanner binary missing or unbuilt | Latency rises from `<80 µs` Rust path | 3 | 4 | 1 | 12 | `rust_bridge.py` falls back automatically to exact-parity pure Python |
| F2 | `TODO` or jargon inside fenced code snippet | False-positive failure on valid ADR | 5 | 3 | 2 | 30 | `parser.py` isolates code fences before running `epistemic_rules.py` |
| F3 | Machine wire payload (`JSON-RPC`/`SQL`) passed | Invalid rejection of non-human payload | 7 | 2 | 1 | 14 | `LAW_07` wire-format bypass gate in `pipeline.py` and `fsm.py` |
| F4 | Knife-edge MCDA weights mask fragile winner | Team commits to brittle irreversible bet | 8 | 3 | 2 | 48 | `mcda.py` runs `+/-15%` weight perturbation and flags `fragile_flip_detected` |
| F5 | Unbounded input or malformed MCP JSON-RPC line | Memory spike or hung stdio transport | 6 | 2 | 2 | 24 | Bounded JSON-RPC framing in `mcp_server.py` |
| F6 | RLHF sycophantic prose passes superficial length check | Weak proposal merged without kill criteria | 7 | 3 | 2 | 42 | Anti-sycophancy rules in `epistemic_rules.py` + `fsm.py` one-way door gate |

## 6. Verification & Quality Gates

- **Rust Safety & Unit Tests**: `cargo test --manifest-path rust/Cargo.toml --release`
- **Python Lint & Type Safety**: `ruff check src tests examples && mypy --strict src/rationale_engine`
- **Test Suite (Warnings as Errors)**: `pytest -W error` (with Hypothesis property-based tests configured)
- **Mutation Testing Targets**: `mcda.py` and `fsm.py` via `mutmut`
- **Related Specifications**: `docs/spec.md`, `docs/ARCHITECTURE_AND_RATIONALE.md`, `docs/SPECIFICATION_AND_LIMITATIONS.md`, `docs/COMPETITIVE_RESEARCH.md`

## 7. Domain Profiles & Rigor Advisor

`profiles.py` ships six built-in 5-layer domain profiles tailored to distinct decision classes:

- **`generic`**: First-principles laws, pre-mortem failure modes, alternatives matrix, operational owners, and kill criteria.
- **`software-engineering`**: CS/OS/protocol fundamentals, CWE/TOCTOU threat models, SemVer & *via negativa* trade-offs, stdlib/SDK symbols, and TDD kill gates.
- **`ai-ml-systems`**: Baseline comparisons, hallucination/drift failure modes, latency/cost trade-offs, evaluation harnesses, and rollback triggers.
- **`product-business`**: Unit economics, customer risk asymmetry, opportunity cost, launch owners, and falsifiable adoption metrics.
- **`security-governance`**: Trust boundaries, adversarial threat modeling, compliance controls, key/secret rotation, and incident cutoffs.
- **`scientific-research`**: Axioms/hypotheses, confounding factors, experimental controls, instrumentation, and preregistered stop rules.

Custom profiles can be registered at runtime with `register_domain_profile()`. `advisor.py` maps each audience and AI-workflow stage to a rigor tier (`bypass` through `strict_one_way_gate`).

## 8. Export Formats & Receipt Integrity

`formats.py` supports seven deterministic output formats rendered from the same verified AST:

- 5-layer structured Markdown blueprint
- **MADR 4.0** (Markdown Any Decision Records)
- GitHub Pull Request summary block
- Executive decision memo
- JSON verification report & SHA-256 receipt
- Light-atelier SVG scorecard (`svg.py`)
- Plain-text CI gate summary
