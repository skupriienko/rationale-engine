# Technical Specification (`rationale-engine v2.0.2`)

**Scope:** Normative specification for 5-layer first-principles proposal verification, 6 built-in domain profiles, 42 epistemic rules (`RAT-001`–`RAT-042`), MCDA `+/-15%` weight-perturbation sensitivity, 7 export formats, 8-audience rigor advisor, 7-Law Rationale FSM, 6-stage pipeline, and 12-tool JSON-RPC 2.0 MCP server.

---

## 1. 5-Layer Domain Profiles (`profiles.py`)

`get_domain_profile()` and `register_domain_profile()` support 6 built-in profiles (`generic`, `software-engineering`, `ai-ml-systems`, `product-business`, `security-governance`, `scientific-research`) with bilingual EN/UK heading aliases:

| Layer | Purpose (`generic` / `software-engineering`) |
| :---: | :--- |
| **1** | First-Principles Laws & Domain Axioms / CS, OS & Protocol Fundamentals |
| **2** | Pre-Mortem Failure Modes, Risks & Asymmetry / Threat Model (`CWE-*`, `TOCTOU`) |
| **3** | Alternatives Matrix, *Via Negativa* & Door Type / Trade-offs & `SemVer` |
| **4** | Operational Mechanism & Named Owners / Language Runtime, Stdlib & SDK Symbols |
| **5** | Stress Edge Cases & Falsifiable Kill Criteria / Production Topologies & TDD/Kill Gates |

---

## 2. Pure-Safe-Rust Scanner & Block-AST Parser (`rust/src/lib.rs`, `parser.py`, `auditor.py`)

`parse_rationale_document()` isolates YAML frontmatter, fenced code blocks, and inline backticks, splitting multi-decision proposals into `## Decision k` blocks. `analyze_rationale_fast()` dispatches to `rationale-rs --worker` (`#![forbid(unsafe_code)]`) or a 1:1 Python fallback (`rust_bridge.py`) to compute structural and `sycophancy_hits` telemetry.

`verify_rationale()` evaluates 42 deterministic epistemic rules (`RAT-001`–`RAT-042`, including RLHF sycophancy/hype detection, ML simple-baseline gates, SPADE single-threaded ownership, and quantified One-Way Door kill thresholds).

---

## 3. MCDA Sensitivity & Exports (`mcda.py`, `formats.py`, `advisor.py`)

`evaluate_tradeoff_matrix()` computes weighted scores with a *Via Negativa* complexity penalty and perturbs weights by `+/-15%` to detect `fragile_flip_detected`. `export_rationale()` renders 7 formats (`5-layer`, `madr`, `github-pr`, `executive-memo`, `y-statement`, `ml-design-doc`, `agent-handoff`). `advise_rationale_usage()` calibrates rigor tiers (`bypass`, `compact_inline`, `standard_5_layer`, `strict_one_way_gate`) across 8 audiences and 6 AI workflow stages.

---

## 4. 7-Law Rationale FSM, 6-Stage Pipeline & 12-Tool MCP (`fsm.py`, `pipeline.py`, `mcp_server.py`)

`audit_rationale_fsm()` verifies 7 epistemic laws (`LAW_01`–`LAW_07`, including wire-format bypass). `run_rationale_chain()` executes the 6-stage pipeline, renders an SVG scorecard (`svg.py`), and mints a canonical `sha256` receipt.

Stdio JSON-RPC 2.0 MCP server (`rationale-engine mcp`) exposes 12 tools: `rationale_template`, `rationale_verify`, `rationale_chain`, `rationale_fsm`, `rationale_mcda`, `rationale_export`, `rationale_advise`, `rationale_rules`, `rationale_svg`, `rationale_profiles`, `rationale_register_profile`, and `rationale_benchmark`.

---

## 5. Fundamental Limitations

- Never run on machine wire formats (`JSON-RPC`, `Protobuf`, `SQL DDL`).
- Deterministic rules check epistemic structure, kill thresholds, and sycophancy markers; they do not verify empirical truth of claims.
