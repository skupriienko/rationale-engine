# Architecture and Design Rationale (`rationale-engine v1.0.0`)

**Decision (BLUF):** Separate single-pass UTF-8 lexical telemetry (`rust/src/lib.rs`, `std`-only `cdylib`) from block-aware multi-decision parsing, 36 deterministic epistemic rules, MCDA sensitivity analysis, and 7-Law FSM checking (`src/rationale_engine/`) with zero external Python runtime dependencies (`dependencies = []`).

---

## System Topology

```mermaid
flowchart LR
    subgraph RUST["Data Plane: rust/src/lib.rs (cdylib)"]
        STRIP["Frontmatter + Fence + Inline Stripper"] --> SCAN["O(N) UTF-8 Scanner"]
        SCAN --> METRICS["18 RationaleMetrics JSON"]
    end

    subgraph PY["Control Plane: src/rationale_engine/ (0 Deps)"]
        BRIDGE["rust_bridge.py (ctypes + 1:1 Python Fallback)"]
        PROF["profiles.py (6 Built-in + Custom SPI)"]
        PARSE["parser.py (Per-Decision Block AST)"]
        RULES["epistemic_rules.py (36 Rules / 6 Families)"]
        AUD["auditor.py (verify + template)"]
        MCDA["mcda.py (+/-15% Sensitivity)"]
        FMT["formats.py (5-layer, MADR, PR, Memo)"]
        FSM["fsm.py (7 Laws + 128-Run Fuzzer)"]
        PIPE["pipeline.py (6 Stages + SHA-256)"]
        IO["cli.py + mcp_server.py + svg.py"]
    end

    METRICS --> BRIDGE --> AUD --> PIPE --> IO
    PROF --> PARSE --> RULES --> AUD
    MCDA --> IO
    FMT --> IO
    FSM --> PIPE
```

---

## 5-Layer Engineering Rationale (General to Specific)

### 1. CS / OS / Protocol Fundamentals
Decision verification maps Markdown block structure onto a 5-stage monotonic epistemic partial order (`L1 Axioms -> L2 Failure Model -> L3 Trade-off & Door -> L4 Mechanism -> L5 Verification & Kill Criteria`). Single-pass $O(N)$ UTF-8 scanning across C-ABI (`*const u8, usize`) guarantees linear worst-case latency without regex backtracking, while newline-delimited JSON-RPC 2.0 (`stdin`/`stdout`) exposes 11 tools universally to MCP clients.

### 2. Threat Model / Failure Mode
1. **Prose-Mention False Positives (`CWE-20`):** Naive substring checks across raw Markdown flag order inversions whenever Layer 1 prose mentions `"edge cases"` or `"trade-offs"`.
2. **Code-Span Blindness:** Checking raw text for `TODO` or `TBD` rejects valid proposals that document `` `TODO` `` tokens inside inline code or fenced examples.
3. **Multi-Decision Blindness:** Evaluating only the first heading match hides missing layers in `## Decision 2` and `## Decision 3`.
4. **Silent Irreversibility:** Treating One-Way Door bets (schema drops, public API breaks) identically to reversible Two-Way Doors lets teams ship without rollback triggers.

### 3. Engineering Trade-off & Design Choice
We reject heavyweight LLM-as-a-judge linters and external Markdown AST dependencies in favor of `dependencies = []` plus an optional `std`-only Rust `cdylib`. This trades deep semantic comprehension for sub-100 microsecond local execution, zero supply-chain CVEs, and deterministic CI pass/fail receipts. All 6 domain profiles share one core parser and rule engine, avoiding duplicated validation paths.

### 4. Language Runtime & Stdlib Implementation
Rust allocates the JSON output buffer via `Box::into_raw` (`rationale_analyze_utf8`) and reclaims it via `Box::from_raw` (`rationale_free_buf`). Python invokes both symbols through `ctypes.CDLL` inside `try/finally` blocks to guarantee zero heap leaks. Core Python structures use `@dataclass(frozen=True, slots=True)`, `hashlib.sha256`, `html.escape`, and `random.Random(seed)` for reproducible FSM path fuzzing.

### 5. SDK, CLI, MCP & Multi-Domain Edge Cases
`parse_rationale_document()` strips YAML frontmatter, fenced blocks (` ``` ` and `~~~`), and inline backticks while matching layer headings strictly on structural Markdown headings, numbered bold leads, or bold label leads across every `## Decision k` block. Built-in profiles cover both `generic` (executive, product, policy) and `software-engineering` (OS, CWE, SemVer, stdlib) in English and Ukrainian, while `evaluate_tradeoff_matrix()` detects fragile winner flips under +/-15% criterion weight perturbations.

---

## When NOT to Use

Do **not** route machine-wire protocols (`JSON-RPC`, `Protobuf`, `SQL DDL`, binary frames, or cryptographic hashes) or trivial one-line bugfixes (typos, dependency bumps without behavioral change) through `rationale-engine`.
