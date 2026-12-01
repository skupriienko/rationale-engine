"""6-stage deterministic rationale verification pipeline with SHA-256 receipt."""

from __future__ import annotations

import hashlib
import json
import re
from typing import Any

from rationale_engine.auditor import verify_rationale
from rationale_engine.fsm import audit_rationale_fsm
from rationale_engine.profiles import infer_domain_profile
from rationale_engine.svg import render_rationale_svg

_WIRE_RE = re.compile(r"^\s*(?:\{\s*\"jsonrpc\"|SYNTAX\s+=\s*\"proto[23]\"|CREATE\s+TABLE\s+)", re.IGNORECASE)


def run_rationale_chain(
    markdown_text: str,
    *,
    profile: str = "auto",
    proposal_type: str = "general",
    door_type: str = "auto",
    strict_order: bool = True,
    require_kill_criteria: bool = False,
) -> dict[str, Any]:
    """Execute the 6-stage deterministic pipeline and mint a canonical SHA-256 receipt."""
    stages: list[str] = ["wire_boundary_gate"]
    if _WIRE_RE.match(markdown_text):
        return {
            "bypassed": True,
            "passed": True,
            "stages_executed": stages,
            "reason": "Machine-wire payload bypassed prose rationale pipeline.",
            "receipt_sha256": hashlib.sha256(markdown_text.encode("utf-8")).hexdigest(),
        }

    stages.append("resolve_domain_profile")
    resolved = infer_domain_profile(markdown_text, profile)

    stages.append("block_ast_and_rust_scan")
    report = verify_rationale(
        markdown_text,
        profile=resolved.slug,
        proposal_type=proposal_type,
        strict_order=strict_order,
        door_type=door_type,
        require_kill_criteria=require_kill_criteria,
    )

    stages.append("epistemic_rules_audit")
    stages.append("rationale_7_law_fsm")
    fsm = audit_rationale_fsm(markdown_text, profile=resolved.slug)

    stages.append("svg_and_sha256_receipt")
    svg = render_rationale_svg(report.to_dict())

    receipt_payload = json.dumps(
        {
            "profile": resolved.slug,
            "passed": report.passed and fsm["passed"],
            "score": report.score,
            "fsm_score": fsm["score"],
            "decisions": report.decisions_evaluated,
            "present_layers": report.present_layers,
            "text_sha256": hashlib.sha256(markdown_text.encode("utf-8")).hexdigest(),
        },
        sort_keys=True,
    )
    receipt_sha256 = hashlib.sha256(receipt_payload.encode("utf-8")).hexdigest()

    return {
        "bypassed": False,
        "passed": report.passed and fsm["passed"],
        "stages_executed": stages,
        "profile": resolved.slug,
        "report": report.to_dict(),
        "fsm": fsm,
        "svg": svg,
        "receipt_sha256": receipt_sha256,
    }
