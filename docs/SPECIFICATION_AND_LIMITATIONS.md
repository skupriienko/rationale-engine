# Specification and Fundamental Limitations (`rationale-engine v2.0.0`)

**Scope:** Normative specification for the 5-layer General-to-Specific standard, 6 domain profiles, block-aware multi-decision parser, 42 epistemic rules, MCDA sensitivity evaluator, 7 export formats, 7-Law FSM, 6-stage pipeline, and 12-tool JSON-RPC 2.0 MCP server.

---

## 1. The 5 Ordered Layers (Generic vs. Software Engineering)

Every non-trivial decision progresses monotonically from **General (Layer 1)** to **Specific (Layer 5)**:

| Layer | Generic Profile (`generic`) | Software Engineering Profile (`software-engineering`) |
| :---: | :--- | :--- |
| **1** | First-Principles Laws & Domain Axioms | CS / OS / Protocol Fundamentals |
| **2** | Pre-Mortem Failure Modes, Risks & Asymmetry | Threat Model / Failure Mode (`CWE-*`, `TOCTOU`, `OOM`) |
| **3** | Alternatives Matrix, *Via Negativa* & Reversibility Door | Engineering Trade-off, *Via Negativa* & `SemVer` Contract |
| **4** | Concrete Operational Mechanism & Ownership Bindings | Language Runtime, Stdlib Primitives & SDK Symbols |
| **5** | Stress Edge Cases, Metrics & Falsifiable Kill Criteria | Production Topologies, Concurrency Edge Cases & TDD/Kill Gates |

Built-in profiles: `generic`, `software-engineering`, `product-business`, `ai-ml-systems`, `security-governance`, `scientific-research`, plus runtime `register_domain_profile()`.

---

## 2. 42 Epistemic Rules & Scoring (`epistemic_rules.py`, `auditor.py`)

Rules span 7 families (`RAT-001`..`RAT-042`): `order_integrity`, `axiomatic_grounding`, `premortem_asymmetry`, `tradeoff_and_door`, `concrete_binding`, `falsifiability_and_kill`, and `ai_sycophancy_and_ml_rigor`.

- Score starts at `20.0 * len(present_layers)` (100.0 when all 5 layers are present with zero violations).
- Subtracts `10.0` per order inversion, `8.0` per shallow warning or critical/high finding, and `4.0` per medium finding.
- Pass condition: `missing_layers == []`, `order_preserved` (when `strict_order=True`), `shallow_warnings == []`, and zero `critical`/`high` findings.

---

## 3. MCDA Sensitivity & Export Formats (`mcda.py`, `formats.py`)

- `evaluate_tradeoff_matrix(options, weights, perturbation=0.15)` computes normalized weighted scores minus `complexity * 0.10` (*Via Negativa* penalty), then perturbs each criterion by `+15%` and `-15%` to detect fragile winner flips.
- `export_rationale()` emits `5-layer`, `madr` (MADR 4.0), `github-pr`, `executive-memo`, `y-statement`, `ml-design-doc`, or `agent-handoff`.

---

## 4. 7-Law FSM & 12-Tool MCP Server (`fsm.py`, `mcp_server.py`)

- `audit_rationale_fsm()` checks `LAW_01_AXIOMATIC_ANCHOR` through `LAW_07_WIRE_BOUNDARY_GUARD`. `fuzz_rationale_fsm(trials=128, seed=42)` verifies zero deadlocks.
- MCP tools: `rationale_advise`, `rationale_template`, `rationale_verify`, `rationale_chain`, `rationale_fsm`, `rationale_mcda`, `rationale_export`, `rationale_rules`, `rationale_svg`, `rationale_profiles`, `rationale_register_profile`, `rationale_benchmark`.

---

## 5. Fundamental Limitations (`When NOT to Use`)

1. **Structural vs. Factual Truth:** Deterministic rules verify epistemic completeness, ordering, and falsifiability markers; domain experts must still verify empirical numbers.
2. **Trivial Changes:** Do not enforce 5-layer blueprints on typo fixes or routine formatting commits.
3. **Machine Wire Payloads:** Bypassed automatically by `LAW_07_WIRE_BOUNDARY_GUARD`.
