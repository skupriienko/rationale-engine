"""rationale-engine: First-Principles 5-Layer Proposal Rationale, MCDA, FSM & MCP Engine."""

from rationale_engine.advisor import (
    AI_WORKFLOW_STAGES,
    AUDIENCE_CATALOG,
    AudienceSpec,
    advise_rationale_usage,
    list_audiences,
)
from rationale_engine.auditor import RationaleReport, render_rationale_template, verify_rationale
from rationale_engine.epistemic_rules import EPISTEMIC_RULE_CATALOG, EpistemicRule, RuleFinding
from rationale_engine.formats import SUPPORTED_EXPORT_FORMATS, export_rationale, list_export_formats
from rationale_engine.fsm import RATIONALE_FSM_STATES, audit_rationale_fsm, fuzz_rationale_fsm
from rationale_engine.mcda import evaluate_tradeoff_matrix
from rationale_engine.parser import DecisionBlock, LayerMatch, ParsedDocument, parse_rationale_document
from rationale_engine.pipeline import run_rationale_chain
from rationale_engine.profiles import (
    DomainProfile,
    LayerSpec,
    get_domain_profile,
    infer_domain_profile,
    list_domain_profiles,
    register_domain_profile,
)
from rationale_engine.rust_bridge import analyze_rationale_fast, benchmark_backends
from rationale_engine.svg import render_rationale_svg

__version__ = "2.0.0"

__all__ = [
    "AI_WORKFLOW_STAGES",
    "AUDIENCE_CATALOG",
    "AudienceSpec",
    "EPISTEMIC_RULE_CATALOG",
    "RATIONALE_FSM_STATES",
    "SUPPORTED_EXPORT_FORMATS",
    "DecisionBlock",
    "DomainProfile",
    "EpistemicRule",
    "LayerMatch",
    "LayerSpec",
    "ParsedDocument",
    "RationaleReport",
    "RuleFinding",
    "__version__",
    "advise_rationale_usage",
    "analyze_rationale_fast",
    "audit_rationale_fsm",
    "benchmark_backends",
    "evaluate_tradeoff_matrix",
    "export_rationale",
    "fuzz_rationale_fsm",
    "get_domain_profile",
    "infer_domain_profile",
    "list_audiences",
    "list_domain_profiles",
    "list_export_formats",
    "parse_rationale_document",
    "register_domain_profile",
    "render_rationale_svg",
    "render_rationale_template",
    "run_rationale_chain",
    "verify_rationale",
]
