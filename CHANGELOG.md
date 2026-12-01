# Changelog

All notable changes to `rationale-engine` are documented here.

## [1.0.0] - 2026-12-01

### Added
- Zero-dependency Python control plane (`dependencies = []`) + `std`-only Rust C-ABI scanner (`rationale_rs`).
- 6 built-in 5-layer domain profiles (`generic`, `software-engineering`, `product-business`, `ai-ml-systems`, `security-governance`, `scientific-research`) + `register_domain_profile()` SPI and bilingual EN/UK heading aliases.
- Block/fence-aware Markdown parser isolating YAML frontmatter, fenced code blocks, and inline backticks, with per-decision auditing across `## Decision k` blocks.
- 36 deterministic epistemic rules across 6 families (`RAT-001`..`RAT-036`), One-Way vs Two-Way Door reversibility checks, and falsifiable kill-criteria enforcement.
- Weighted MCDA trade-off evaluator with +/-15% weight-perturbation sensitivity flip detection and *Via Negativa* complexity penalty.
- 4 export formats (`5-layer`, `madr`, `github-pr`, `executive-memo`), 7-Law Rationale FSM + 128-run path fuzzer, 6-stage SHA-256 pipeline, SVG scorecard, CLI, and 11-tool Stdio JSON-RPC 2.0 MCP server.
