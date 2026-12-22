# Changelog

All notable changes to `rationale-engine` are documented here.

## [2.0.5] - 2026-12-22

- Resolve rust/Cargo.toml version lag (2.0.3 -> 2.0.5) and synchronize pyproject.toml, rust/Cargo.toml, and package __version__ for v2.0.5.

## [2.0.3] - 2026-12-12

### Changed
- Standardized CI matrix, packaging floors, 5-tier smoke tests, and release hygiene.

## [2.0.2] - 2026-12-08

### Added & Fixed
- **Concise Technical Specification (`docs/spec.md`):** Added `docs/spec.md` covering the 5-layer domain profiles, 42 epistemic rules, MCDA `+/-15%` sensitivity, pure-safe-Rust worker, and 12-tool MCP server.
- **Worker, Profile & SVG Hardening (`rust_core/worker.py`, `profiles.py`, `mcp_server.py`, `svg.py`):** Hardened Rust worker lifecycle, domain profile parity, MCP error handling, and SVG scorecard output.
- **Documentation & Metadata:** Updated `README.md` with `v2.0.2` badge, `## Technical Architecture & Specialist Reference`, `## When NOT to Use`, `## Maintainer`, and pain-first `pyproject.toml` description.

## [2.0.0] - 2026-12-01

### Added
- `advisor.py`: `advise_rationale_usage()` + `AUDIENCE_CATALOG` (8 target audiences) + `AI_WORKFLOW_STAGES` (6 AI/LLM/ML/Agentic lifecycle stages) + 4 rigor tiers (`bypass`, `compact_inline`, `standard_5_layer`, `strict_one_way_gate`).
- Expanded epistemic rules from 36 to 42 across 7 families (`RAT-037`..`RAT-042`: RLHF sycophancy & hype detection, ML simple-baseline comparison, disaggregated eval/drift gate, SPADE single-threaded ownership, solution-first check, and quantified One-Way Door numeric kill thresholds).
- Rust `rationale_rs` & Python fallback 1:1 `sycophancy_hits` telemetry.
- Expanded export formats from 4 to 7 (`5-layer`, `madr`, `github-pr`, `executive-memo`, `y-statement`, `ml-design-doc`, `agent-handoff`).
- 12th MCP tool `rationale_advise` and CLI commands `advise` & `audiences`.
- `docs/AI_AGENTIC_USAGE_AND_BENCHMARK.md` covering scientific grounding, rigor tiers, and 8-audience calibration.

## [1.0.0] - 2026-12-01

### Added
- Zero-dependency Python control plane (`dependencies = []`) + `std`-only Pure Safe Rust (`#![forbid(unsafe_code)]`) scanner (`rationale_rs`).
- 6 built-in 5-layer domain profiles (`generic`, `software-engineering`, `product-business`, `ai-ml-systems`, `security-governance`, `scientific-research`) + `register_domain_profile()` SPI and bilingual EN/UK heading aliases.
- Block/fence-aware Markdown parser isolating YAML frontmatter, fenced code blocks, and inline backticks, with per-decision auditing across `## Decision k` blocks.
- 36 deterministic epistemic rules across 6 families (`RAT-001`..`RAT-036`), One-Way vs Two-Way Door reversibility checks, and falsifiable kill-criteria enforcement.
- Weighted MCDA trade-off evaluator with +/-15% weight-perturbation sensitivity flip detection and *Via Negativa* complexity penalty.
- 4 export formats (`5-layer`, `madr`, `github-pr`, `executive-memo`), 7-Law Rationale FSM + 128-run path fuzzer, 6-stage SHA-256 pipeline, SVG scorecard, CLI, and 11-tool Stdio JSON-RPC 2.0 MCP server.
