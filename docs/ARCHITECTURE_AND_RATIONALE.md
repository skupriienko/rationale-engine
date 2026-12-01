# Architecture and Design Rationale (`rationale-engine v2.0.0`)

**Decision (BLUF):** Pair a `#![forbid(unsafe_code)]`, zero-dependency pure safe Rust scanner (`rust/src/lib.rs` + `rationale-rs` CLI) with a zero-dependency Python control plane (`src/rationale_engine/`, `dependencies = []`), explicitly rejecting `C-ABI` / `ctypes` / `unsafe` raw-pointer boundaries.

---

## System Topology

```mermaid
flowchart LR
    subgraph RUST["Data Plane: rust/src/ (Pure Safe Rust, #![forbid(unsafe_code)])"]
        STRIP["Frontmatter + Fence + Inline Stripper"] --> SCAN["O(N) UTF-8 Scanner"]
        SCAN --> METRICS["19 RationaleMetrics JSON (rlib + rationale-rs)"]
    end

    subgraph PY["Control Plane: src/rationale_engine/ (0 Deps)"]
        BRIDGE["rust_bridge.py (Subprocess Bridge + 1:1 Python Engine)"]
        ADV["advisor.py (8 Audiences, 4 Rigor Tiers)"]
        PROF["profiles.py (6 Built-in + Custom SPI)"]
        PARSE["parser.py (Per-Decision Block AST)"]
        RULES["epistemic_rules.py (42 Rules / 7 Families)"]
        AUD["auditor.py (verify + template)"]
        MCDA["mcda.py (+/-15% Sensitivity)"]
        FMT["formats.py (7 Export Formats)"]
        FSM["fsm.py (7 Laws + 128-Run Fuzzer)"]
        PIPE["pipeline.py (6 Stages + SHA-256)"]
        IO["cli.py + mcp_server.py (12 Tools) + svg.py"]
    end

    METRICS --> BRIDGE --> AUD --> PIPE --> IO
    ADV --> IO
    PROF --> PARSE --> RULES --> AUD
    MCDA --> IO
    FMT --> IO
    FSM --> PIPE
```

---

## 5-Layer Engineering Rationale (General to Specific)

### 1. CS / OS / Protocol Fundamentals
Decision verification maps Markdown block structure onto a 5-stage monotonic epistemic partial order (`L1 Axioms -> L2 Failure Model -> L3 Trade-off & Door -> L4 Mechanism -> L5 Verification & Kill Criteria`). Single-pass $O(N)$ UTF-8 scanning in pure safe Rust (`#![forbid(unsafe_code)]`) guarantees memory safety and linear worst-case latency, while newline-delimited JSON-RPC 2.0 (`stdin`/`stdout`) exposes 12 tools universally to MCP clients.

### 2. Threat Model / Failure Mode
1. **C-ABI & Raw-Pointer Memory Hazards (`CWE-119`, `CWE-415`):** Exposing `extern "C"` `cdylib` symbols requires `unsafe` pointer/slice dereferences and manual `Box::into_raw` / `Box::from_raw` FFI lifetime management.
2. **Prose-Mention False Positives (`CWE-20`):** Naive substring checks across raw Markdown flag order inversions whenever Layer 1 prose mentions `"edge cases"` or `"trade-offs"`.
3. **Code-Span Blindness & Multi-Decision Blindness:** Checking raw text flags `` `TODO` `` inside code spans or misses broken `## Decision 2` blocks.
4. **RLHF Sycophancy & Silent Irreversibility:** Agreeable AI fluff and missing numeric kill criteria on One-Way Doors let teams ship without rollback triggers.

### 3. Engineering Trade-off & Design Choice
We explicitly reject `C-ABI` / `ctypes` shared libraries and external crate/pip dependencies in favor of **100% safe Rust (`#![forbid(unsafe_code)]`, `rlib` + `rationale-rs` binary)** paired with a **zero-dependency Python engine (`dependencies = []`)**. This eliminates every `unsafe` block and libc ABI coupling while keeping both a standalone Rust crate/CLI and an in-process sub-100µs Python runtime.

### 4. Language Runtime & Stdlib Implementation
`rust/src/lib.rs` and `rust/src/main.rs` enforce `#![forbid(unsafe_code)]` at crate root using only `std::env`, `std::fs`, and `std::io`. Python's `rust_bridge.py` invokes `rationale-rs` via `subprocess.run(..., shell=False, timeout=5.0)` when needed and provides a 1:1 in-process Python scanner (`@dataclass(frozen=True, slots=True)`, `hashlib.sha256`, `html.escape`, `random.Random(seed)`).

### 5. SDK, CLI, MCP & Multi-Domain Edge Cases
`parse_rationale_document()` strips YAML frontmatter, fenced blocks (` ``` ` and `~~~`), and inline backticks while matching layer headings strictly on structural Markdown headings, numbered bold leads, or bold label leads across every `## Decision k` block. Built-in profiles cover both `generic` (executive, product, policy) and `software-engineering` (OS, CWE, SemVer, stdlib) in English and Ukrainian, while `evaluate_tradeoff_matrix()` detects fragile winner flips under +/-15% criterion weight perturbations.

---

## When NOT to Use

Do **not** route machine-wire protocols (`JSON-RPC`, `Protobuf`, `SQL DDL`, binary frames, or cryptographic hashes) or trivial one-line bugfixes (typos, dependency bumps without behavioral change) through `rationale-engine`.
