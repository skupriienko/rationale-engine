"""Export rationales into 5-layer, MADR 4.0, GitHub PR, or Executive Memo formats."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from rationale_engine.profiles import get_domain_profile

SUPPORTED_EXPORT_FORMATS: tuple[str, ...] = (
    "5-layer",
    "madr",
    "github-pr",
    "executive-memo",
    "y-statement",
    "ml-design-doc",
    "agent-handoff",
)


def export_rationale(
    title: str,
    *,
    profile: str = "generic",
    fmt: str = "5-layer",
    decision_summary: str = "",
    layers: Mapping[str, str] | None = None,
    door_type: str = "two_way",
    owner: str = "Engineering / Decision Owner",
) -> str:
    """Render a structured 5-layer rationale into the requested target surface format."""
    norm_fmt = fmt.strip().lower()
    if norm_fmt not in SUPPORTED_EXPORT_FORMATS:
        raise ValueError(f"Unsupported format '{fmt}'. Expected one of: {', '.join(SUPPORTED_EXPORT_FORMATS)}")

    resolved = get_domain_profile("generic" if profile == "auto" else profile)
    layer_map = dict(layers or {})
    door_label = "One-Way Door (Irreversible)" if door_type == "one_way" else "Two-Way Door (Reversible)"

    def _body(idx: int) -> str:
        spec = resolved.layers[idx]
        return (
            layer_map.get(spec.layer_id)
            or layer_map.get(f"layer_{spec.order}")
            or layer_map.get(spec.title)
            or spec.prompt
        ).strip()

    if norm_fmt == "5-layer":
        lines = [
            f"# Proposal Rationale: {title}",
            "",
            f"> **Profile:** `{resolved.slug}` | **Door:** `{door_label}` | **Owner:** {owner}",
            "",
            f"## Decision 1: {decision_summary or title}",
            "",
        ]
        for idx, spec in enumerate(resolved.layers):
            lines.append(f"### {spec.order}. {spec.title}")
            lines.append(_body(idx))
            lines.append("")
        return "\n".join(lines).rstrip() + "\n"

    if norm_fmt == "madr":
        lines = [
            f"# ADR: {title}",
            "",
            "- **Status:** proposed",
            f"- **Profile:** `{resolved.slug}`",
            f"- **Reversibility:** {door_label}",
            f"- **Deciders:** {owner}",
            "",
            "## Context and Problem Statement",
            "",
            f"### 1. {resolved.layers[0].title}",
            _body(0),
            "",
            f"### 2. {resolved.layers[1].title}",
            _body(1),
            "",
            "## Considered Options & Decision Outcome",
            "",
            f"**Chosen option:** {decision_summary or title}",
            "",
            f"### 3. {resolved.layers[2].title}",
            _body(2),
            "",
            "## Implementation & Consequences",
            "",
            f"### 4. {resolved.layers[3].title}",
            _body(3),
            "",
            f"### 5. {resolved.layers[4].title}",
            _body(4),
            "",
        ]
        return "\n".join(lines).rstrip() + "\n"

    if norm_fmt == "github-pr":
        lines = [
            f"## PR Rationale: {title}",
            "",
            f"- **Profile:** `{resolved.slug}` | **Door:** `{door_label}`",
            "",
            f"### 1. {resolved.layers[0].title}",
            _body(0),
            "",
            f"### 2. {resolved.layers[1].title}",
            _body(1),
            "",
            f"### 3. {resolved.layers[2].title}",
            _body(2),
            "",
            f"### 4. {resolved.layers[3].title}",
            _body(3),
            "",
            f"### 5. {resolved.layers[4].title}",
            _body(4),
            "",
            "### Verification Checklist",
            "- [x] 5-Layer General-to-Specific order verified",
            "- [ ] Regression tests / kill-criteria triggers active",
        ]
        return "\n".join(lines).rstrip() + "\n"

    if norm_fmt == "y-statement":
        return (
            f"### Y-Statement: {title}\n\n"
            f"In the context of **{_body(0)}**, facing **{_body(1)}**, "
            f"we decided for **{decision_summary or title}** ({_body(3)}) "
            f"and neglected alternatives ({_body(2)}), "
            f"accepting edge cases and kill criteria (**{_body(4)}**).\n"
        )

    if norm_fmt == "ml-design-doc":
        lines = [
            f"# ML / AI System Design Doc: {title}",
            "",
            f"- **Owner:** {owner} | **Door:** `{door_label}` | **Profile:** `{resolved.slug}`",
            "",
            "## 1. Problem Framing & Information/Compute Axioms",
            _body(0),
            "",
            "## 2. Failure Modes (Hallucination, Prompt Injection, Drift & Skew)",
            _body(1),
            "",
            "## 3. Baseline vs. Model/Agent Trade-Offs (Latency, Cost & Compatibility)",
            _body(2),
            "",
            "## 4. Pipeline, Guardrails & Tool/Serving Bindings",
            _body(3),
            "",
            "## 5. Disaggregated Evals, Fallbacks & Kill Criteria",
            _body(4),
            "",
        ]
        return "\n".join(lines).rstrip() + "\n"

    if norm_fmt == "agent-handoff":
        lines = [
            f"## Agent Causal Handoff: {title}",
            f"- **Decision:** {decision_summary or title} (`{door_label}`)",
            f"- **DO_NOT_SIMPLIFY_AWAY (L1 Invariant):** {_body(0)}",
            f"- **Failure Hazard (L2):** {_body(1)}",
            f"- **Rejected Path (L3):** {_body(2)}",
            f"- **Mechanism (L4):** {_body(3)}",
            f"- **Kill / Verify Gate (L5):** {_body(4)}",
        ]
        return "\n".join(lines).rstrip() + "\n"

    # executive-memo
    lines = [
        f"# Executive Decision Brief: {title}",
        "",
        f"**BLUF Decision:** {decision_summary or title}",
        f"**Owner:** {owner} | **Reversibility:** {door_label} | **Profile:** `{resolved.slug}`",
        "",
        f"### 1. {resolved.layers[0].title}",
        _body(0),
        "",
        f"### 2. {resolved.layers[1].title}",
        _body(1),
        "",
        f"### 3. {resolved.layers[2].title}",
        _body(2),
        "",
        f"### 4. {resolved.layers[3].title}",
        _body(3),
        "",
        f"### 5. {resolved.layers[4].title}",
        _body(4),
        "",
    ]
    return "\n".join(lines).rstrip() + "\n"


def list_export_formats() -> list[dict[str, Any]]:
    """Return supported export format metadata."""
    return [
        {"format": "5-layer", "description": "Canonical General-to-Specific 5-layer Markdown"},
        {"format": "madr", "description": "MADR 4.0 Architecture Decision Record"},
        {"format": "github-pr", "description": "Compact GitHub Pull Request rationale with checklist"},
        {"format": "executive-memo", "description": "BLUF-first 1-page executive decision brief"},
        {"format": "y-statement", "description": "Compact 1-paragraph Zimmermann/Zdun Y-statement ADR"},
        {"format": "ml-design-doc", "description": "Eugene Yan + Model Card 5-layer ML/LLM system spec"},
        {"format": "agent-handoff", "description": "Token-compact causal handoff with DO_NOT_SIMPLIFY_AWAY invariants"},
    ]
