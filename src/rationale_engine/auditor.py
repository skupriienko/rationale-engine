"""Core 5-layer rationale verification and blueprint rendering."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import asdict, dataclass, field
from typing import Any

from rationale_engine.epistemic_rules import evaluate_epistemic_rules
from rationale_engine.parser import parse_rationale_document
from rationale_engine.profiles import infer_domain_profile
from rationale_engine.rust_bridge import analyze_rationale_fast


@dataclass(frozen=True, slots=True)
class RationaleReport:
    """Structured verification report for a 5-layer proposal rationale."""

    passed: bool
    score: float
    profile: str
    proposal_type: str
    decisions_evaluated: int
    present_layers: list[str] = field(default_factory=list)
    missing_layers: list[str] = field(default_factory=list)
    order_preserved: bool = True
    order_violations: list[str] = field(default_factory=list)
    shallow_warnings: list[str] = field(default_factory=list)
    findings: list[dict[str, Any]] = field(default_factory=list)
    metrics: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def summary(self) -> str:
        status = "PASS" if self.passed else "NEEDS_RATIONALE"
        lines = [
            f"Proposal Rationale Status: {status} (Score: {self.score:.1f}/100.0, Profile: {self.profile})",
            f"Decisions Evaluated: {self.decisions_evaluated} | Present Layers ({len(self.present_layers)}/5): {', '.join(self.present_layers) or 'None'}",
        ]
        if self.missing_layers:
            lines.append(f"Missing Layers: {', '.join(self.missing_layers)}")
        if self.order_violations:
            lines.append("Order Violations:")
            for v in self.order_violations:
                lines.append(f"  - {v}")
        if self.shallow_warnings:
            lines.append("Shallow Content Warnings:")
            for w in self.shallow_warnings:
                lines.append(f"  - {w}")
        return "\n".join(lines)


def verify_rationale(
    markdown_text: str,
    *,
    profile: str = "auto",
    proposal_type: str = "general",
    strict_order: bool = True,
    door_type: str = "auto",
    require_kill_criteria: bool = False,
    prefer_rust: bool = True,
) -> RationaleReport:
    """Verify Markdown against the 5-layer General-to-Specific First-Principles standard."""
    resolved_profile = infer_domain_profile(markdown_text, profile)
    stripped = markdown_text.strip()
    if not stripped:
        return RationaleReport(
            passed=False,
            score=0.0,
            profile=resolved_profile.slug,
            proposal_type=proposal_type,
            decisions_evaluated=0,
            present_layers=[],
            missing_layers=[layer.title for layer in resolved_profile.layers],
            order_preserved=True,
            shallow_warnings=["Empty proposal rationale document."],
            findings=[
                {
                    "rule_id": "RAT-001",
                    "family": "order_integrity",
                    "severity": "critical",
                    "decision_index": 0,
                    "message": "Empty proposal rationale document.",
                }
            ],
            metrics=analyze_rationale_fast("", prefer_rust=prefer_rust),
        )

    metrics = analyze_rationale_fast(markdown_text, prefer_rust=prefer_rust)
    parsed = parse_rationale_document(markdown_text, resolved_profile)
    (
        findings,
        present_layers,
        missing_layers,
        order_violations,
        shallow_warnings,
        order_preserved,
    ) = evaluate_epistemic_rules(
        parsed,
        resolved_profile,
        strict_order=strict_order,
        door_type=door_type,
        require_kill_criteria=require_kill_criteria,
    )

    blocking_findings = [f for f in findings if f.severity in {"critical", "high"}]
    medium_findings = [f for f in findings if f.severity == "medium"]
    raw_score = (
        len(present_layers) * 20.0
        - len(order_violations) * 10.0
        - len(shallow_warnings) * 8.0
        - len(blocking_findings) * 8.0
        - len(medium_findings) * 4.0
    )
    # Cap penalty from missing_layers already reflected in present_layers < 5
    if (
        not missing_layers
        and not order_violations
        and not shallow_warnings
        and not blocking_findings
        and not medium_findings
    ):
        raw_score = 100.0
    score = round(max(0.0, min(100.0, raw_score)), 1)

    passed = (
        len(missing_layers) == 0
        and (order_preserved or not strict_order)
        and len(shallow_warnings) == 0
        and len(blocking_findings) == 0
    )

    return RationaleReport(
        passed=passed,
        score=score,
        profile=resolved_profile.slug,
        proposal_type=proposal_type,
        decisions_evaluated=len(parsed.decisions),
        present_layers=present_layers,
        missing_layers=missing_layers,
        order_preserved=order_preserved,
        order_violations=order_violations,
        shallow_warnings=shallow_warnings,
        findings=[f.to_dict() for f in findings],
        metrics=metrics,
    )


def render_rationale_template(
    title: str = "Decision Proposal",
    *,
    profile: str = "generic",
    proposal_type: str = "decision",
    decisions: Sequence[str] | None = None,
    door_type: str = "two_way",
) -> str:
    """Render a structured 5-layer General-to-Specific Markdown blueprint."""
    resolved = infer_domain_profile("", "generic" if profile == "auto" else profile)
    decision_list = [str(d).strip() for d in decisions if str(d).strip()] if decisions else ["Primary Decision"]
    door_label = "One-Way Door (Irreversible)" if door_type == "one_way" else "Two-Way Door (Reversible)"
    lines = [
        f"# Proposal Rationale: {title}",
        "",
        f"> **Profile:** `{resolved.slug}` | **Proposal Type:** `{proposal_type}` | **Door:** `{door_label}`",
        "",
    ]
    for idx, decision in enumerate(decision_list, start=1):
        lines.append(f"## Decision {idx}: {decision}")
        lines.append("")
        for layer in resolved.layers:
            lines.append(f"### {layer.order}. {layer.title}")
            lines.append(f"- {layer.prompt}")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"
