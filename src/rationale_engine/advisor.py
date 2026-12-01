"""When, Why, and For Which Audience advisor for AI/LLM/ML/Agentic and Executive workflows."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class AudienceSpec:
    """Calibration profile for one target human or agentic audience."""

    slug: str
    title: str
    recommended_profile: str
    recommended_format: str
    layer_emphasis: tuple[str, str]
    max_words_budget: int
    why_it_matters: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "slug": self.slug,
            "title": self.title,
            "recommended_profile": self.recommended_profile,
            "recommended_format": self.recommended_format,
            "layer_emphasis": list(self.layer_emphasis),
            "max_words_budget": self.max_words_budget,
            "why_it_matters": self.why_it_matters,
        }


AUDIENCE_CATALOG: dict[str, AudienceSpec] = {
    "autonomous_ai_agent": AudienceSpec(
        slug="autonomous_ai_agent",
        title="Autonomous AI Agent / Subagent",
        recommended_profile="software-engineering",
        recommended_format="agent-handoff",
        layer_emphasis=("layer_1_axioms", "layer_5_verification_kill"),
        max_words_budget=250,
        why_it_matters="Preserves causal intent and DO_NOT_SIMPLIFY_AWAY invariants across context compaction.",
    ),
    "staff_principal_engineer": AudienceSpec(
        slug="staff_principal_engineer",
        title="Staff / Principal Systems Engineer",
        recommended_profile="software-engineering",
        recommended_format="madr",
        layer_emphasis=("layer_2_failure_model", "layer_4_mechanism"),
        max_words_budget=1200,
        why_it_matters="Enforces OS/protocol invariants, CWE threat models, SemVer compatibility, and symbol bindings.",
    ),
    "ml_ai_systems_engineer": AudienceSpec(
        slug="ml_ai_systems_engineer",
        title="ML / AI Systems Engineer",
        recommended_profile="ai-ml-systems",
        recommended_format="ml-design-doc",
        layer_emphasis=("layer_3_tradeoffs_door", "layer_5_verification_kill"),
        max_words_budget=1500,
        why_it_matters="Blocks LLM/RAG hype without simple baselines and enforces drift, eval, and fallback gates.",
    ),
    "security_appsec_auditor": AudienceSpec(
        slug="security_appsec_auditor",
        title="Security / AppSec Auditor",
        recommended_profile="security-governance",
        recommended_format="5-layer",
        layer_emphasis=("layer_2_failure_model", "layer_5_verification_kill"),
        max_words_budget=1200,
        why_it_matters="Maps trust boundaries, CWE blast radius, One-Way Door controls, and emergency revocation.",
    ),
    "cto_vp_engineering": AudienceSpec(
        slug="cto_vp_engineering",
        title="CTO / VP Engineering",
        recommended_profile="software-engineering",
        recommended_format="executive-memo",
        layer_emphasis=("layer_3_tradeoffs_door", "layer_5_verification_kill"),
        max_words_budget=600,
        why_it_matters="Surfaces build-vs-buy trade-offs, SemVer blast radius, and rollback triggers without diff noise.",
    ),
    "ceo_board_investor": AudienceSpec(
        slug="ceo_board_investor",
        title="CEO / Executive Board / Investor",
        recommended_profile="generic",
        recommended_format="executive-memo",
        layer_emphasis=("layer_1_axioms", "layer_3_tradeoffs_door"),
        max_words_budget=500,
        why_it_matters="Exposes unit-economic axioms, pre-mortem tail risk, One-Way Doors, and numeric kill criteria.",
    ),
    "product_ops_lead": AudienceSpec(
        slug="product_ops_lead",
        title="Product & Operations Lead",
        recommended_profile="product-business",
        recommended_format="5-layer",
        layer_emphasis=("layer_3_tradeoffs_door", "layer_4_mechanism"),
        max_words_budget=800,
        why_it_matters="Combines Via Negativa scope cuts, SPADE single-threaded ownership, and cohort stop-losses.",
    ),
    "scientific_reviewer": AudienceSpec(
        slug="scientific_reviewer",
        title="Scientific Reviewer / Principal Researcher",
        recommended_profile="scientific-research",
        recommended_format="5-layer",
        layer_emphasis=("layer_2_failure_model", "layer_5_verification_kill"),
        max_words_budget=1800,
        why_it_matters="Verifies causal assumptions, confounders, reproducible instruments, and falsification rules.",
    ),
}

AI_WORKFLOW_STAGES: dict[str, dict[str, str]] = {
    "pre_generation_conditioning": {
        "when": "Before an LLM generates code, architecture, or strategy on a non-trivial task",
        "why": "Evokes first-principles abstraction before concrete detail (Step-Back + Unfaithful-CoT defense).",
        "scientific_basis": "Zheng et al. (ICLR 2024), Turpin et al. (NeurIPS 2023)",
    },
    "anti_sycophancy_challenger": {
        "when": "When a user or PM proposes a single preferred solution ('should we just use X?')",
        "why": "Counters RLHF sycophancy by forcing >= 2 rejected options, pre-mortem risks, and MCDA checks.",
        "scientific_basis": "Sharma et al. (ICLR 2024), Klein (HBR 2007)",
    },
    "multi_agent_handoff_seal": {
        "when": "Before context compaction or subagent delegation in agentic pipelines",
        "why": "Prevents 'Why-Loss' where diffs survive but architectural invariants are silently stripped.",
        "scientific_basis": "Kambhampati et al. LLM-Modulo (ICML 2024)",
    },
    "ml_model_and_rag_gate": {
        "when": "When choosing between deterministic heuristics, embeddings, RAG, fine-tuning, or frontier LLMs",
        "why": "Enforces baseline comparison, disaggregated slice evals, latency budgets, and fallback triggers.",
        "scientific_basis": "Mitchell et al. Model Cards (2019), Gebru et al. (2021), Yan (2021)",
    },
    "vibe_code_pr_audit": {
        "when": "Reviewing AI-generated PRs, migrations, or refactors before merge",
        "why": "Separates real architectural reasoning from plausible-sounding changelog fluff in < 80 us.",
        "scientific_basis": "Dhar et al. (ICSA 2024 / 2025), Zhou et al. (2025)",
    },
    "skip_trivial_two_way": {
        "when": "Typos, formatting, CSS tweaks, single-symbol renames, or machine wire payloads",
        "why": "Applies Via Negativa to avoid 5-layer bureaucracy on zero-risk reversible edits.",
        "scientific_basis": "Bezos Two-Way Door + YAGNI",
    },
}

_TRIVIAL_RE = re.compile(
    r"\b(?:typo|whitespace|formatting|lint fix|rename variable|bump patch|css tweak|docstring typo)\b",
    re.IGNORECASE,
)
_ONE_WAY_TASK_RE = re.compile(
    r"\b(?:one-way|irreversible|drop table|schema migration|breaking change|v\d+\.0|public api removal|m&a|acquisition|security policy|key rotation)\b",
    re.IGNORECASE,
)
_ML_TASK_RE = re.compile(
    r"\b(?:llm|rag|fine-tun|embedding|agentic|prompt|model routing|classifier|ml pipeline|inference)\b",
    re.IGNORECASE,
)
_GENERIC_TASK_RE = re.compile(
    r"\b(?:pricing|warehouse|hiring|budget|strategy|market entry|vendor|board|policy|contract)\b",
    re.IGNORECASE,
)


def list_audiences() -> list[dict[str, Any]]:
    """Return metadata for all 8 supported target audiences."""
    return [a.to_dict() for a in AUDIENCE_CATALOG.values()]


def advise_rationale_usage(
    task_description: str,
    *,
    audience: str = "staff_principal_engineer",
    ai_stage: str = "auto",
    door_type: str = "auto",
    is_machine_wire: bool = False,
) -> dict[str, Any]:
    """Recommend whether, when, why, and at what rigor tier to apply 5-layer rationale."""
    norm_aud = audience.strip().lower().replace("-", "_")
    aud_spec = AUDIENCE_CATALOG.get(norm_aud, AUDIENCE_CATALOG["staff_principal_engineer"])

    if is_machine_wire or _TRIVIAL_RE.search(task_description):
        return {
            "should_activate": False,
            "rigor_tier": "bypass",
            "ai_stage": "skip_trivial_two_way",
            "audience": aud_spec.slug,
            "recommended_profile": aud_spec.recommended_profile,
            "recommended_format": "y-statement",
            "reason": AI_WORKFLOW_STAGES["skip_trivial_two_way"]["why"],
            "stage_metadata": AI_WORKFLOW_STAGES["skip_trivial_two_way"],
        }

    eff_door = door_type.strip().lower()
    if eff_door in {"", "auto"}:
        eff_door = "one_way" if _ONE_WAY_TASK_RE.search(task_description) else "two_way"

    eff_stage = ai_stage.strip().lower()
    if eff_stage in {"", "auto"}:
        if _ML_TASK_RE.search(task_description):
            eff_stage = "ml_model_and_rag_gate"
        elif "handoff" in task_description.lower() or "compact" in task_description.lower():
            eff_stage = "multi_agent_handoff_seal"
        elif "pr" in task_description.lower() or "review" in task_description.lower():
            eff_stage = "vibe_code_pr_audit"
        else:
            eff_stage = "pre_generation_conditioning"

    profile = aud_spec.recommended_profile
    if _ML_TASK_RE.search(task_description) and norm_aud == "staff_principal_engineer":
        profile = "ai-ml-systems"
    elif _GENERIC_TASK_RE.search(task_description) and norm_aud not in {"ceo_board_investor", "product_ops_lead"}:
        profile = "generic"

    if eff_door == "one_way":
        rigor_tier = "strict_one_way_gate"
    elif eff_stage == "multi_agent_handoff_seal" or len(task_description.split()) <= 6:
        rigor_tier = "compact_inline"
    else:
        rigor_tier = "standard_5_layer"

    return {
        "should_activate": True,
        "rigor_tier": rigor_tier,
        "door_type": eff_door,
        "ai_stage": eff_stage,
        "audience": aud_spec.to_dict(),
        "recommended_profile": profile,
        "recommended_format": aud_spec.recommended_format,
        "require_kill_criteria": eff_door == "one_way",
        "require_mcda_sensitivity": eff_door == "one_way",
        "stage_metadata": AI_WORKFLOW_STAGES.get(eff_stage, AI_WORKFLOW_STAGES["pre_generation_conditioning"]),
    }
