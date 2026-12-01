---
name: rationale-engine
description: Universal First-Principles 5-Layer Proposal Rationale, Pre-Mortem, MCDA Sensitivity, 7-Law FSM & 11-Tool MCP Engine (Python + Rust C-ABI) for both Generic Strategy and Software Engineering decisions.
tags: [rationale, adr, first-principles, decision-making, mcda, fsm, rust, mcp]
version: "1.0.0"
---

# Rationale Engine (`v1.0.0`)

Use `rationale_engine` (Python API, CLI, or 11-tool stdio MCP server) whenever an AI workflow or engineering team proposes a non-trivial decision, RFC, ADR, migration, refactoring, or executive strategy memo.

```mermaid
flowchart LR
    A["1. Wire Gate"] --> B["2. Domain Profile (Generic / SE)"]
    B --> C["3. Block-AST + Rust C-ABI Scan"]
    C --> D["4. 36 Epistemic Rules + Door Check"]
    D --> E["5. 7-Law FSM + SVG + SHA-256 Receipt"]
```

## Quick Commands

- **Template (Generic):** `rationale-engine template --profile generic --title "Regional Hub Strategy"`
- **Template (Software Engineering):** `rationale-engine template --profile software-engineering --title "POSIX FD Streaming"`
- **Verify:** `rationale-engine verify --file proposal.md --profile auto --json`
- **6-Stage Chain:** `rationale-engine chain --file proposal.md --profile auto --json`
- **Export MADR/PR:** `rationale-engine export --title "Adopt SQLite WAL" --profile software-engineering --format madr`
- **MCP (`11` tools):** `rationale-engine mcp` (`rationale_template`, `rationale_verify`, `rationale_chain`, `rationale_fsm`, `rationale_mcda`, `rationale_export`, `rationale_rules`, `rationale_svg`, `rationale_profiles`, `rationale_register_profile`, `rationale_benchmark`)
