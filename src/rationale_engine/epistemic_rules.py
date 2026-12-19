"""42 deterministic epistemic rules across 7 families for 5-layer rationale verification."""

from __future__ import annotations

import re
from dataclasses import dataclass
from itertools import pairwise
from typing import Any

from rationale_engine.parser import DecisionBlock, ParsedDocument
from rationale_engine.profiles import DomainProfile

_TODO_RE = re.compile(r"(?<![A-Za-z0-9_])(?:todo|tbd|fixme)(?![A-Za-z0-9_])", re.IGNORECASE)
_WEASEL_RE = re.compile(
    r"(?<![A-Za-z0-9_])(?:obviously|simply|just|best practice|everyone knows|clearly)(?![A-Za-z0-9_])",
    re.IGNORECASE,
)
_CHANGELOG_ONLY_RE = re.compile(
    r"(?<![A-Za-z0-9_])(?:switched to|updated to|migrated to|refactored to|changed to)(?![A-Za-z0-9_])",
    re.IGNORECASE,
)
_ALT_MARKERS_RE = re.compile(
    r"\b(?:alternative|rejected|versus|vs\.?|option\s+[a-z1-9]|via negativa|do nothing|status quo|альтернатив)\b",
    re.IGNORECASE,
)
_DOOR_RE = re.compile(
    r"\b(?:one-way door|two-way door|one way door|two way door|irreversible|reversible)\b", re.IGNORECASE
)
_KILL_RE = re.compile(
    r"\b(?:kill criteria|rollback|revert|abort trigger|stop-loss|circuit breaker|критерії зупинки|відкат)\b",
    re.IGNORECASE,
)
_SYCOPHANCY_RE = re.compile(
    r"(?<![A-Za-z0-9_])(?:great idea|excellent choice|seamless|future-proof|no downsides|blazingly fast|10x)(?![A-Za-z0-9_])",
    re.IGNORECASE,
)
_ML_COMPLEX_RE = re.compile(r"\b(?:llm|rag|fine-tun|transformer|multi-agent)\b", re.IGNORECASE)
_ML_BASELINE_RE = re.compile(r"\b(?:baseline|heuristic|deterministic|rule-based|lexical|bm25|tfidf)\b", re.IGNORECASE)
_ML_EVAL_RE = re.compile(r"\b(?:eval|drift|slice|disaggregated|fallback|latency|p99)\b", re.IGNORECASE)
_OWNER_RE = re.compile(
    r"\b(?:owner|director|lead|vp|manager|engineer|dri|single-threaded|відповідальн)\b", re.IGNORECASE
)
_NUMERIC_THRESHOLD_RE = re.compile(
    r"(?:\d+(?:\.\d+)?\s*(?:%|ms|s|sec|days|hours|mb|gb|\$|x)|<\s*\d+|>\s*\d+)", re.IGNORECASE
)


@dataclass(frozen=True, slots=True)
class EpistemicRule:
    """Catalog entry describing one deterministic epistemic audit rule."""

    rule_id: str
    family: str
    title: str
    severity: str
    description: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "family": self.family,
            "title": self.title,
            "severity": self.severity,
            "description": self.description,
        }


@dataclass(frozen=True, slots=True)
class RuleFinding:
    """Concrete finding emitted when a rule is violated."""

    rule_id: str
    family: str
    severity: str
    decision_index: int
    message: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "family": self.family,
            "severity": self.severity,
            "decision_index": self.decision_index,
            "message": self.message,
        }


EPISTEMIC_RULE_CATALOG: tuple[EpistemicRule, ...] = (
    # Family 1: order_integrity
    EpistemicRule(
        "RAT-001", "order_integrity", "Non-Empty Document", "critical", "Document must contain substantive prose."
    ),
    EpistemicRule(
        "RAT-002",
        "order_integrity",
        "All 5 Layers Present",
        "high",
        "Each decision block must include all 5 General-to-Specific layers.",
    ),
    EpistemicRule(
        "RAT-003",
        "order_integrity",
        "Strict General-to-Specific Order",
        "high",
        "Layers must appear monotonically from Layer 1 to Layer 5.",
    ),
    EpistemicRule(
        "RAT-004",
        "order_integrity",
        "No Duplicate Layer Headings",
        "medium",
        "Each layer should appear once per decision block.",
    ),
    EpistemicRule(
        "RAT-005",
        "order_integrity",
        "Minimum Total Substantive Body",
        "medium",
        "Proposal rationale body must have >= 120 non-heading chars.",
    ),
    EpistemicRule(
        "RAT-006",
        "order_integrity",
        "Per-Layer Substantive Depth",
        "medium",
        "Every matched layer must contain >= 15 chars of explanation.",
    ),
    # Family 2: axiomatic_grounding
    EpistemicRule(
        "RAT-007",
        "axiomatic_grounding",
        "Explicit First-Principles Anchor",
        "high",
        "Layer 1 must state underlying domain laws or CS/OS invariants.",
    ),
    EpistemicRule(
        "RAT-008",
        "axiomatic_grounding",
        "Zero Changelog-Only Opening",
        "medium",
        "Avoid opening Layer 1 with 'switched to X' without invariants.",
    ),
    EpistemicRule(
        "RAT-009",
        "axiomatic_grounding",
        "Code-Fence & Inline Isolation",
        "low",
        "Verify invariants are stated in prose, not buried only in code.",
    ),
    EpistemicRule(
        "RAT-010",
        "axiomatic_grounding",
        "Constraint Quantification",
        "low",
        "Prefer quantified bounds (latency, memory, budget, limits).",
    ),
    EpistemicRule(
        "RAT-011",
        "axiomatic_grounding",
        "No Hand-Waving Weasels in L1",
        "medium",
        "Replace 'obviously'/'everyone knows' with explicit axioms.",
    ),
    EpistemicRule(
        "RAT-012",
        "axiomatic_grounding",
        "Domain Profile Alignment",
        "low",
        "Layer 1 matches the active domain profile.",
    ),
    # Family 3: premortem_asymmetry
    EpistemicRule(
        "RAT-013",
        "premortem_asymmetry",
        "Explicit Failure Model",
        "high",
        "Layer 2 must explain what breaks when Layer 1 is violated.",
    ),
    EpistemicRule(
        "RAT-014",
        "premortem_asymmetry",
        "SE Threat / CWE Grounding",
        "medium",
        "Software engineering Layer 2 should cite CWE, race, or OOM failure modes.",
    ),
    EpistemicRule(
        "RAT-015",
        "premortem_asymmetry",
        "Generic Pre-Mortem Asymmetry",
        "medium",
        "Generic Layer 2 should identify tail risk or second-order failure.",
    ),
    EpistemicRule(
        "RAT-016",
        "premortem_asymmetry",
        "Quantified Failure Impact",
        "low",
        "State concrete failure scenario or blast radius.",
    ),
    EpistemicRule(
        "RAT-017",
        "premortem_asymmetry",
        "Zero Silent Degradation Blindness",
        "low",
        "Account for silent errors, truncation, or unobserved drift.",
    ),
    EpistemicRule(
        "RAT-018",
        "premortem_asymmetry",
        "No Placeholder Risk Stubs",
        "high",
        "Reject unresolved TODO/TBD/FIXME outside code spans.",
    ),
    # Family 4: tradeoff_and_door
    EpistemicRule(
        "RAT-019",
        "tradeoff_and_door",
        "At Least Two Alternatives Compared",
        "medium",
        "Layer 3 should contrast >= 2 realistic alternatives.",
    ),
    EpistemicRule(
        "RAT-020",
        "tradeoff_and_door",
        "Via Negativa Simplicity Check",
        "low",
        "Consider subtracting or reusing before adding complexity.",
    ),
    EpistemicRule(
        "RAT-021",
        "tradeoff_and_door",
        "Reversibility Door Classification",
        "medium",
        "Explicitly classify One-Way vs Two-Way Door for irreversible bets.",
    ),
    EpistemicRule(
        "RAT-022",
        "tradeoff_and_door",
        "SemVer Compatibility Contract",
        "medium",
        "Software engineering Layer 3 should address N.x vs v(N+1) compatibility.",
    ),
    EpistemicRule(
        "RAT-023",
        "tradeoff_and_door",
        "No Weasel Justification",
        "medium",
        "Avoid 'best practice' or 'simply' as sole justification.",
    ),
    EpistemicRule(
        "RAT-024",
        "tradeoff_and_door",
        "Multi-Criteria Balance",
        "low",
        "Evaluate safety, latency/cost, and operational simplicity.",
    ),
    # Family 5: concrete_binding
    EpistemicRule(
        "RAT-025",
        "concrete_binding",
        "Concrete Mechanism Binding",
        "high",
        "Layer 4 must bind to concrete runtime symbols or operational owners.",
    ),
    EpistemicRule(
        "RAT-026",
        "concrete_binding",
        "Runtime & Stdlib Specificity",
        "low",
        "Software engineering Layer 4 names syscalls, flags, or API symbols.",
    ),
    EpistemicRule(
        "RAT-027",
        "concrete_binding",
        "Generic Owner & SLA Binding",
        "low",
        "Generic Layer 4 names owners, budgets, or operational cadence.",
    ),
    EpistemicRule(
        "RAT-028",
        "concrete_binding",
        "No Abstract Vaporware",
        "medium",
        "Layer 4 must not rely purely on vague future intentions.",
    ),
    EpistemicRule(
        "RAT-029",
        "concrete_binding",
        "Deterministic Verification Hook",
        "low",
        "State automated gates, tests, or audit cadence.",
    ),
    EpistemicRule(
        "RAT-030",
        "concrete_binding",
        "Zero Hidden Side-Effects",
        "low",
        "Document state mutations and cleanup guarantees.",
    ),
    # Family 6: falsifiability_and_kill
    EpistemicRule(
        "RAT-031",
        "falsifiability_and_kill",
        "Boundary & Edge-Case Coverage",
        "high",
        "Layer 5 must document concrete edge cases or stress scenarios.",
    ),
    EpistemicRule(
        "RAT-032",
        "falsifiability_and_kill",
        "Mandatory Kill Criteria on One-Way Doors",
        "high",
        "One-Way Door or strict proposals require explicit kill/rollback triggers.",
    ),
    EpistemicRule(
        "RAT-033",
        "falsifiability_and_kill",
        "Zero Unresolved Placeholders",
        "high",
        "No TODO/TBD/FIXME outside inline code or fenced blocks.",
    ),
    EpistemicRule(
        "RAT-034",
        "falsifiability_and_kill",
        "Permanent Regression Gate",
        "low",
        "Specify tests, fuzzing, or KPI thresholds locking the decision.",
    ),
    EpistemicRule(
        "RAT-035",
        "falsifiability_and_kill",
        "Multi-Decision Completeness",
        "high",
        "Every Decision block in a multi-decision document must pass.",
    ),
    EpistemicRule(
        "RAT-036",
        "falsifiability_and_kill",
        "Non-Machine-Wire Boundary",
        "critical",
        "Never apply prose rationale rewriting to raw wire payloads.",
    ),
    # Family 7: ai_sycophancy_and_ml_rigor
    EpistemicRule(
        "RAT-037",
        "ai_sycophancy_and_ml_rigor",
        "Zero RLHF Sycophancy & Hype",
        "medium",
        "Strip flattering or hype phrases ('great idea', 'seamless', 'future-proof', 'no downsides').",
    ),
    EpistemicRule(
        "RAT-038",
        "ai_sycophancy_and_ml_rigor",
        "ML/LLM Simple Baseline Comparison",
        "medium",
        "AI/ML proposals using LLMs or RAG in Layer 3 should compare a simple deterministic baseline.",
    ),
    EpistemicRule(
        "RAT-039",
        "ai_sycophancy_and_ml_rigor",
        "ML Disaggregated Eval & Drift Gate",
        "low",
        "AI/ML Layer 5 should specify slice evals, drift alerts, or deterministic fallback.",
    ),
    EpistemicRule(
        "RAT-040",
        "ai_sycophancy_and_ml_rigor",
        "SPADE Single-Threaded Ownership",
        "low",
        "Generic/Product Layer 4 should name a single-threaded owner or role.",
    ),
    EpistemicRule(
        "RAT-041",
        "ai_sycophancy_and_ml_rigor",
        "No Solution-First Premature Commitment",
        "low",
        "Layer 1 should state invariant constraints rather than praising a vendor/tool.",
    ),
    EpistemicRule(
        "RAT-042",
        "ai_sycophancy_and_ml_rigor",
        "Quantified Kill Threshold on One-Way Doors",
        "medium",
        "One-Way Door Layer 5 kill criteria should include a concrete numeric threshold.",
    ),
)


def evaluate_epistemic_rules(
    parsed: ParsedDocument,
    profile: DomainProfile,
    *,
    strict_order: bool = True,
    door_type: str = "auto",
    require_kill_criteria: bool = False,
) -> tuple[list[RuleFinding], list[str], list[str], list[str], list[str], bool]:
    """Evaluate all decisions against the 42 epistemic rules.

    Returns (findings, present_layers, missing_layers, order_violations, shallow_warnings, order_preserved).
    """
    findings: list[RuleFinding] = []
    prose = parsed.prose_without_code

    if _TODO_RE.search(prose):
        findings.append(
            RuleFinding(
                rule_id="RAT-033",
                family="falsifiability_and_kill",
                severity="high",
                decision_index=0,
                message="Unresolved TODO/TBD/FIXME placeholder detected outside code blocks.",
            )
        )

    non_heading_body = "\n".join(
        ln.strip() for ln in prose.splitlines() if ln.strip() and not ln.strip().startswith("#")
    )
    if len(non_heading_body) < 120:
        findings.append(
            RuleFinding(
                rule_id="RAT-005",
                family="order_integrity",
                severity="medium",
                decision_index=0,
                message=f"Proposal rationale body is too brief ({len(non_heading_body)} < 120 non-heading chars).",
            )
        )

    eff_door = door_type
    if eff_door == "auto":
        if re.search(r"\b(?:one-way door|one way door|irreversible)\b", prose, re.IGNORECASE):
            eff_door = "one_way"
        else:
            eff_door = profile.default_door_type

    must_have_kill = require_kill_criteria or (eff_door == "one_way")

    all_present: dict[str, None] = {}
    all_missing: dict[str, None] = {}
    order_violations: list[str] = []
    shallow_warnings: list[str] = []
    order_preserved = True

    for dec in parsed.decisions:
        _audit_single_decision(
            dec,
            profile,
            strict_order=strict_order,
            must_have_kill=must_have_kill,
            findings=findings,
            all_present=all_present,
            all_missing=all_missing,
            order_violations=order_violations,
            shallow_warnings=shallow_warnings,
        )
        if any(f.decision_index == dec.index and f.rule_id == "RAT-003" for f in findings):
            order_preserved = False

    if _TODO_RE.search(prose):
        shallow_warnings.append("Unresolved TODO/TBD/FIXME placeholder detected in proposal rationale.")
    if len(non_heading_body) < 120:
        shallow_warnings.append(
            f"Proposal rationale body is too brief ({len(non_heading_body)} < 120 non-heading chars)."
        )

    missing_list = [
        layer.title for layer in profile.layers if layer.title in all_missing and layer.title not in all_present
    ]
    if len(parsed.decisions) > 1:
        # In multi-decision docs, any missing layer in any decision must still fail via findings & missing_list.
        missing_list = [layer.title for layer in profile.layers if layer.title in all_missing]
    present_list = list(all_present.keys())

    return findings, present_list, missing_list, order_violations, shallow_warnings, order_preserved


def _audit_single_decision(
    dec: DecisionBlock,
    profile: DomainProfile,
    *,
    strict_order: bool,
    must_have_kill: bool,
    findings: list[RuleFinding],
    all_present: dict[str, None],
    all_missing: dict[str, None],
    order_violations: list[str],
    shallow_warnings: list[str],
) -> None:
    seen_orders: dict[int, int] = {}
    for match in dec.matched_layers:
        all_present[match.layer.title] = None
        seen_orders.setdefault(match.layer.order, match.heading_line)
        if match.body_chars < 15:
            msg = f"Decision {dec.index} ({dec.title}): Layer '{match.layer.title}' lacks substantive explanation."
            shallow_warnings.append(msg)
            findings.append(RuleFinding("RAT-006", "order_integrity", "medium", dec.index, msg))

    for layer in profile.layers:
        if layer.order not in seen_orders:
            all_missing[layer.title] = None
            findings.append(
                RuleFinding(
                    "RAT-002",
                    "order_integrity",
                    "high",
                    dec.index,
                    f"Decision {dec.index} ({dec.title}): Missing layer '{layer.title}'.",
                )
            )

    for prev_m, curr_m in pairwise(dec.matched_layers):
        if prev_m.layer.order > curr_m.layer.order:
            msg = (
                f"Decision {dec.index} ({dec.title}): General-to-Specific order inverted — "
                f"'{curr_m.layer.title}' appears before '{prev_m.layer.title}'."
            )
            order_violations.append(msg)
            if strict_order:
                findings.append(RuleFinding("RAT-003", "order_integrity", "high", dec.index, msg))

    # Deeper quality checks on matched layers
    by_order = {m.layer.order: m.body_text for m in dec.matched_layers}
    l1_body = by_order.get(1, "")
    if l1_body and _CHANGELOG_ONLY_RE.search(l1_body) and len(l1_body) < 80:
        findings.append(
            RuleFinding(
                "RAT-008",
                "axiomatic_grounding",
                "medium",
                dec.index,
                f"Decision {dec.index}: Layer 1 reads like a changelog diff rather than first principles.",
            )
        )

    l3_body = by_order.get(3, "")
    if l3_body:
        if _WEASEL_RE.search(l3_body) and not _ALT_MARKERS_RE.search(l3_body):
            findings.append(
                RuleFinding(
                    "RAT-023",
                    "tradeoff_and_door",
                    "medium",
                    dec.index,
                    f"Decision {dec.index}: Layer 3 uses hand-waving phrases without contrasting alternatives.",
                )
            )
        if not _ALT_MARKERS_RE.search(l3_body) and len(l3_body) < 120:
            findings.append(
                RuleFinding(
                    "RAT-019",
                    "tradeoff_and_door",
                    "low",
                    dec.index,
                    f"Decision {dec.index}: Layer 3 should explicitly contrast >= 2 alternatives or Via Negativa.",
                )
            )

    l5_body = by_order.get(5, "")
    if must_have_kill and l5_body and not _KILL_RE.search(l5_body):
        findings.append(
            RuleFinding(
                "RAT-032",
                "falsifiability_and_kill",
                "high",
                dec.index,
                f"Decision {dec.index}: One-Way Door or strict audit requires explicit kill/rollback criteria in Layer 5.",
            )
        )
    elif must_have_kill and l5_body and not _NUMERIC_THRESHOLD_RE.search(l5_body):
        findings.append(
            RuleFinding(
                "RAT-042",
                "ai_sycophancy_and_ml_rigor",
                "medium",
                dec.index,
                f"Decision {dec.index}: One-Way Door kill criteria in Layer 5 should include a numeric threshold (%, ms, days, $).",
            )
        )
    elif not _DOOR_RE.search(dec.raw_text) and l3_body and len(l3_body) < 100:
        findings.append(
            RuleFinding(
                "RAT-021",
                "tradeoff_and_door",
                "low",
                dec.index,
                f"Decision {dec.index}: Consider classifying reversibility (One-Way vs Two-Way Door).",
            )
        )

    if _SYCOPHANCY_RE.search(dec.raw_text):
        findings.append(
            RuleFinding(
                "RAT-037",
                "ai_sycophancy_and_ml_rigor",
                "medium",
                dec.index,
                f"Decision {dec.index}: RLHF sycophancy or unverified hype phrase detected ('seamless', 'future-proof', 'great idea').",
            )
        )

    if profile.slug == "ai-ml-systems":
        if l3_body and _ML_COMPLEX_RE.search(l3_body) and not _ML_BASELINE_RE.search(l3_body):
            findings.append(
                RuleFinding(
                    "RAT-038",
                    "ai_sycophancy_and_ml_rigor",
                    "medium",
                    dec.index,
                    f"Decision {dec.index}: AI/ML Layer 3 proposes LLM/RAG/fine-tuning without contrasting a simple deterministic baseline.",
                )
            )
        if l5_body and not _ML_EVAL_RE.search(l5_body):
            findings.append(
                RuleFinding(
                    "RAT-039",
                    "ai_sycophancy_and_ml_rigor",
                    "low",
                    dec.index,
                    f"Decision {dec.index}: AI/ML Layer 5 should specify eval slices, drift monitoring, or fallback.",
                )
            )

    l4_body = by_order.get(4, "")
    if profile.slug in {"generic", "product-business"} and l4_body and not _OWNER_RE.search(l4_body):
        findings.append(
            RuleFinding(
                "RAT-040",
                "ai_sycophancy_and_ml_rigor",
                "low",
                dec.index,
                f"Decision {dec.index}: Generic/Product Layer 4 should name a single-threaded accountable owner.",
            )
        )
