# AI, LLM, ML & Agentic AI Usage Guide (`rationale-engine v2.0.0`)

**Decision (BLUF):** Run `rationale-engine` before and after LLM generation on non-trivial architectural, ML, and strategic decisions. This defeats RLHF sycophancy, blocks post-hoc Chain-of-Thought rationalizations, and enforces deterministic `LLM-Modulo` verification across 8 target audiences—while skipping trivial two-way edits automatically.

---

## 1. Why LLMs & AI Agents Need 5-Layer First-Principles Rationale

Peer-reviewed ML and architecture research exposes five recurring failure modes when AI systems plan without an external verifier:

1. **RLHF Sycophancy (Sharma et al., ICLR 2024):** Preference-tuned models agree with flawed user premises. `rationale-engine` flags sycophantic hype (`RAT-037`) and forces `>= 2` rejected alternatives (`RAT-019`).

2. **Unfaithful Post-Hoc Rationalization (Turpin et al., NeurIPS 2023):** Models fabricate plausible Chain-of-Thought reasons after picking a biased answer. Enforcing **Layer 1 Invariants before Layer 4 Mechanism** (`Zheng et al., ICLR 2024`) forces deductive grounding first.

3. **LLM-Modulo Verification Gap (Kambhampati et al., ICML 2024):** Autoregressive models cannot reliably self-verify state transitions. `rationale-engine` provides a deterministic Pure Safe Rust + 7-Law FSM gate outside the LLM loop.

4. **Multi-Agent Compaction "Why-Loss":** Long agentic runs lose design intent when context compacts. Exporting `fmt="agent-handoff"` seals `DO_NOT_SIMPLIFY_AWAY` invariants across subagents.

5. **ML Baseline & Eval Blindness (Mitchell et al., 2019; Yan, 2021):** Teams jump straight to RAG or fine-tuning without testing simple baselines (`RAT-038`) or defining slice evals and drift fallbacks (`RAT-039`).

---

## 2. When to Use vs. When NOT to Use (4 Rigor Tiers)

Call `advise_rationale_usage(task_description, audience=...)` to route tasks automatically:

| Rigor Tier | When to Trigger | When NOT to Trigger | Format |
| :--- | :--- | :--- | :--- |
| **`bypass`** | — | Typos, formatting, CSS tweaks, wire payloads | None |
| **`compact_inline`** | Small reversible 2-way PRs or subagent handoffs | Cross-team RFCs or irreversible bets | `y-statement` / `agent-handoff` |
| **`standard_5_layer`** | RFCs/ADRs, RAG/LLM pipelines, pricing & product bets | Trivial patches | `madr` / `ml-design-doc` / `5-layer` |
| **`strict_one_way_gate`** | Irreversible **One-Way Doors** (DB drops, `v(N+1)` breaks, M&A) | Reversible experiments | `5-layer` + MCDA + numeric kill (`RAT-042`) |

---

## 3. Target Audience Matrix (8 Archetypes)

| Audience Slug | Primary Focus | Profile | Export |
| :--- | :--- | :--- | :--- |
| `autonomous_ai_agent` | Multi-agent handoffs & compaction survival | `software-engineering` | `agent-handoff` |
| `staff_principal_engineer` | RFCs, ADRs, OS/CWE/SemVer rigor | `software-engineering` | `madr` |
| `ml_ai_systems_engineer` | Baseline vs LLM, slice evals, drift/fallback | `ai-ml-systems` | `ml-design-doc` |
| `security_appsec_auditor` | Trust boundaries, CWEs, key revocation | `security-governance` | `5-layer` |
| `cto_vp_engineering` | Build-vs-buy, SemVer blast radius | `software-engineering` | `executive-memo` |
| `ceo_board_investor` | Unit economics, tail risk, One-Way Doors | `generic` | `executive-memo` |
| `product_ops_lead` | Pricing, *Via Negativa*, SPADE ownership | `product-business` | `5-layer` |
| `scientific_reviewer` | Causal assumptions, confounders, falsification | `scientific-research` | `5-layer` |

---

## 4. Competitive Comparison Against Industry Standards

| Capability | `rationale-engine v2.0.0` | `MADR v4.0` | `obra/superpowers` | `GitHub spec-kit` | `Eugene Yan ML Doc` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Strict `L1 -> L5` General-to-Specific Order** | **Yes (FSM + Rust)** | No | No | Partial | Partial |
| **Generic + SE + ML Profiles** | **6 Built-in + SPI** | SE Only | SE Only | SE Only | ML Only |
| **Anti-Sycophancy & ML Baseline Rules** | **42 Rules (`RAT-037..042`)** | No | No | No | Manual |
| **MCDA $\pm 15\%$ Sensitivity Check** | **Yes** | No | No | No | No |
| **7 Export Formats + 12-Tool MCP** | **Yes (`0` Deps)** | MADR Only | Prompt Only | CLI Only | Doc Only |
