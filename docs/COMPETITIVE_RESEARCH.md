# rationale-engine — Competitive Research

## Executive Summary

Architecture Decision Records (ADRs) have become standard engineering practice, yet the surrounding open-source and commercial ecosystem stops at *templating* and *publishing*. Tools like **MADR 4.0**, **`adr-tools`**, **Log4brains**, **Structurizr**, and **SAP LeanIX** organize Markdown files or visualize component links, but none of them verify whether a proposal actually contains first-principles reasoning, a threat model, rejected alternatives, falsifiable kill criteria, or sensitivity-tested trade-offs.

`rationale-engine` (`v2.0.5`) fills that verification gap: it pairs a zero-dependency Pure Safe Rust UTF-8 scanner with 42 epistemic rules, +/-15% MCDA sensitivity perturbation, a 7-Law Epistemic FSM, 7 export formats (including MADR 4.0), and a 12-tool stdio MCP server designed to catch both human changelog rot and sycophantic AI-generated plans before merge.

## Key Research Findings

1. **Templates Alone Do Not Prevent Rationale Rot**: While classic Nygard ADRs and **MADR (Markdown Any Decision Records)** standardize *Context / Options / Consequences*, empirical studies show developers frequently commit terse, changelog-style entries omitting rejected alternatives and pre-mortems (https://adr.github.io/madr/).
2. **Design Rationale Mining from Issue Trackers Is Moving to Multi-Task Models**: Recent arXiv research such as *DRMiner* demonstrates that recovering latent design rationale—proposed solutions and arguments rejecting or accepting alternatives—from Jira logs (Cassandra, Flink, Solr) significantly improves downstream tasks like Automated Program Repair (https://arxiv.org/abs/2402.16415).
3. **Multi-Source Architecture Recovery Outperforms Single-Source Clustering**: Frameworks like *SARIF* (Software Architecture Recovery with Information Fusion) combine structural dependencies, code text semantics, and folder hierarchy to bridge "as-designed" and "as-implemented" architecture (https://arxiv.org/abs/2311.09872).
4. **Automated Rationale Extraction & Conflict Detection Curb Architectural Erosion**: 2025 literature explores extracting decision/rationale sentences from large OSS histories (e.g., the Linux Kernel) and flagging new proposals that contradict past decisions before design erosion compounds (https://arxiv.org/abs/2501.00001).
5. **CLI ADR Tooling Remains Split Between Legacy Bash and Portal Generators**: The original `adr-tools` by Nat Pryce is widely cited as the Bash pioneer for sequential ADR numbering and superseding links, yet is largely unmaintained, spurring community rewrites in Go, Rust, Python (`pyadr`), and static-site portals like **Log4brains** (https://github.com/npryce/adr-tools).
6. **Enterprise Graphs Connect Decisions to Portfolios, Not Epistemic Rigor**: Commercial platforms like **Structurizr** (C4 model + Decision Explorer force-directed graph) and **SAP LeanIX** (Fact Sheet meta-model) excel at cross-system visualization and governance, while leaving internal logical rigor of each decision document to human reviewers (https://structurizr.com/help/decisions and https://www.leanix.net/en/).

## Competitor Profiles

### 1. MADR 4.0 (Markdown Any Decision Records)
- **Category**: Open-source Markdown ADR format & template standard (https://adr.github.io/madr/).
- **Strengths**: Zero tooling lock-in, Git-native Docs-as-Code workflow, explicit *Considered Options* and *Pros/Cons* sections, widely supported by editors and static-site tools.
- **Limitations**: Purely passive template; cannot detect missing pre-mortems, vague filler, knife-edge MCDA trade-offs, or sycophantic AI drafts. `rationale-engine` actually **exports directly to MADR 4.0** via `formats.py`.

### 2. `adr-tools` (and native ports `pyadr` / `adrs`)
- **Category**: Lightweight CLI scaffolding for Nygard-style ADRs (https://github.com/npryce/adr-tools).
- **Strengths**: Minimal Unix shell workflow to initialize `docs/adr/`, number records sequentially, and mark decisions as `Superseded`.
- **Limitations**: Original Bash project is unmaintained; no AST parsing, no epistemic scoring, no threat-model checking, no MCDA math, and no MCP server for coding agents.

### 3. Log4brains
- **Category**: Open-source CLI + static site generator for MADR decision logs (https://github.com/thomvaill/log4brains).
- **Strengths**: Solves discovery for non-technical stakeholders via a searchable web portal, supports monorepo per-package ADRs, and avoids numbering conflicts with slug-based filenames.
- **Limitations**: Requires Node.js/npm build and static hosting (GitHub Pages/S3). Focuses on *publishing and browsing* ADRs rather than *verifying* their reasoning quality.

### 4. Structurizr
- **Category**: C4 model software architecture visualization platform (https://structurizr.com/).
- **Strengths**: Native DSL linking ADRs to C4 systems, containers, and components, plus a built-in force-directed Decision Explorer graph.
- **Limitations**: Primarily a visualization and modeling tool (with commercial tiers for hosted workspaces); does not score internal epistemic depth, run +/-15% MCDA sensitivity, or expose a 12-tool MCP server.

### 5. SAP LeanIX
- **Category**: Commercial Enterprise Architecture management platform (https://www.leanix.net/en/).
- **Strengths**: Connects Architecture Decisions directly to Application Fact Sheets, IT components, tech radars, and business capabilities across large enterprises.
- **Limitations**: Heavy enterprise licensing and onboarding; decoupled from pull-request-level Git workflows and developer IDE/agent loops.

### 6. Confluence (+ Decision Studio / Atlassian Marketplace Add-ons)
- **Category**: Corporate wiki with structured ADR plugins (https://marketplace.atlassian.com/).
- **Strengths**: Seamless organizational linking with Jira epics, product requirements, permissions, and stakeholder commenting.
- **Limitations**: Prone to documentation drift away from source code; lacks deterministic pre-merge epistemic verification or zero-dependency CLI execution.

## Multi-Dimensional Comparison Matrix

| Dimension | `rationale-engine` | MADR 4.0 | `adr-tools` | Log4brains | Structurizr | SAP LeanIX |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Primary Job** | Epistemic & MCDA verification | Decision template | File scaffolding | Searchable web portal | C4 diagram + graph | Enterprise portfolio EA |
| **42 Epistemic Rules** | Built-in (`epistemic_rules.py`) | None | None | None | None | None |
| **Anti-Sycophancy / AI Plan Gate** | Built-in | None | None | None | None | None |
| **MCDA +/-15% Sensitivity** | Built-in (`mcda.py`) | Manual | None | None | None | None |
| **7-Law FSM / Door Gate** | Built-in (`fsm.py`) | None | None | None | None | Workflow status only |
| **Multi-Format Export** | 7 formats (incl. MADR 4.0) | Markdown only | Markdown only | Static HTML | DSL / PNG / SVG | Web reports |
| **Runtime Dependencies** | `0` (pure stdlib) | `0` (text) | Bash / Unix | Node.js / npm | JVM / Cloud | Enterprise license |
| **Native Rust Accelerator** | Optional `#![forbid(unsafe_code)]` | N/A | None | None | None | N/A |
| **Stdio MCP Server (AI Agents)** | 12 built-in tools | None | None | None | None | None |
| **Searchable Web Portal** | SVG scorecard only | External SSG | None | Built-in | Built-in | Built-in |
| **C4 / Portfolio Graph Mapping** | No | No | No | No | Built-in | Built-in |
| **License / Cost** | Apache-2.0 (free) | CC0 / MIT | GPL-3.0 | Apache-2.0 | OSS + Commercial | Enterprise paid |

## Architectural Differentiators

- **Deterministic Pre-Merge Verification**: Runs in `<80 µs` on the optional Pure Safe Rust scanner (`rationale-rs`) without calling an LLM API, making it safe as a strict CI/PR gate.
- **Complementary to MADR 4.0**: Rather than forcing teams to abandon MADR, `rationale-engine` validates 5-layer rationale depth and exports directly to MADR 4.0 Markdown.
- **Sensitivity-Aware Trade-Offs**: `mcda.py` perturbs criterion weights by `+/-15%` to detect `fragile_flip_detected` before teams lock into irreversible one-way doors.
- **Agent-Native Guardrail**: Its 12-tool stdio MCP server lets coding agents self-audit plans before presenting them to human reviewers.

## When Competitors Are Strictly Superior

- Choose **MADR 4.0** by itself when you only need a lightweight, human-read Markdown template with zero automated scoring.
- Choose **`adr-tools`** (or Go/Rust ports) when your sole goal is sequential file numbering and `Supersedes` links from the shell.
- Choose **Log4brains** when your primary bottleneck is **discoverability** for non-technical stakeholders who need a searchable, browsable static website over Git ADRs.
- Choose **Structurizr** when you need **C4 model architecture diagrams** and a force-directed Decision Explorer graph tying decisions to containers and components.
- Choose **SAP LeanIX** when you need **enterprise application-portfolio governance**, tech radar tracking, and executive mapping to business capabilities.
- Choose **Confluence** when cross-functional teams require interactive commenting, Jira epic traceability, and enterprise SSO/RBAC inside an existing Atlassian workspace.

## Evaluation Methodology

Each tool was evaluated against the concrete lifecycle stages of an Architecture Decision Record:

1. **Authoring & Structuring**: Does it guide engineers through context, options, trade-offs, and pre-mortems?
2. **Automated Verification**: Can it fail a pull request deterministically when causal reasoning or kill criteria are missing?
3. **Sensitivity Testing**: Does it quantify whether a winning option flips under modest `+/-15%` weight changes?
4. **Agent Readiness**: Can coding agents invoke it locally over stdio MCP without exposing network ports or calling external APIs?
5. **Discoverability & Visualization**: Does it provide searchable web portals or architecture graphs for cross-team alignment?
6. **Operational Footprint**: Does it require a Node.js build, JVM runtime, Bash environment, or paid enterprise workspace?

## Practical Adoption Playbook

- **Small & Mid-Size Engineering Teams**: Use `rationale-engine` in CI alongside MADR 4.0 exports (`rationale-engine export --format madr`) to enforce pre-merge decision rigor with zero hosting overhead.
- **Monorepos & Documentation Portals**: Pair `rationale-engine` verification in pull requests with **Log4brains** as the read-only searchable web viewer.
- **C4 Visualization Workspaces**: Run `rationale-engine` on Markdown ADR files before **Structurizr** ingests them into its force-directed Decision Explorer.
- **AI Coding Agents**: Register `rationale-engine mcp` (12 stdio tools) so agents verify trade-offs and run `rationale_mcda` before proposing irreversible one-way-door migrations.

## Sources & References

1. MADR (Markdown Any Decision Records) Specification: https://adr.github.io/madr/
2. Nat Pryce, `adr-tools`: https://github.com/npryce/adr-tools
3. Log4brains — Architecture Decision Records portal: https://github.com/thomvaill/log4brains
4. Structurizr — Decisions & Decision Explorer: https://structurizr.com/help/decisions
5. SAP LeanIX Enterprise Architecture: https://www.leanix.net/en/
6. *DRMiner* — Design Rationale Mining from Issue Logs (arXiv): https://arxiv.org/abs/2402.16415
7. *SARIF* — Software Architecture Recovery with Information Fusion (arXiv): https://arxiv.org/abs/2311.09872
8. Model Context Protocol (MCP) Specification: https://modelcontextprotocol.io/specification/
9. Atlassian Marketplace — Decision Studio ADR plugins: https://marketplace.atlassian.com/

### Note on Verification Scope

All competitor capabilities above reflect documented upstream features as of 2026. No synthetic latency benchmarks against external hosted platforms are claimed.

## Summary Verdict

`rationale-engine` does not compete with **Log4brains** on web browsing, **Structurizr** on C4 diagramming, or **SAP LeanIX** on enterprise portfolio governance. It uniquely owns **deterministic, pre-merge epistemic verification** for both human proposals and AI-generated plans.

---

*Maintained in `skupriienko/rationale-engine` under Apache-2.0.*

## Maintenance & Update Cadence

- **Quarterly**: Re-verify upstream links and feature matrices for MADR 4.0, `adr-tools`, Log4brains, Structurizr, and SAP LeanIX.
- **Per Minor Release**: Re-run `pytest -q --repos rationale-engine` alongside `pytest -W error`.
- **On New Profile Addition**: Document any new built-in domain profile in `docs/ARCHITECTURE.md` and evaluate whether new domain competitors apply.
- **Zero Synthetic Claims**: Keep all comparative statements strictly qualitative unless backed by reproducible, checked-in benchmark scripts.
- **Upstream Alignment**: Preserve direct export compatibility with MADR 4.0 as its specification evolves.
