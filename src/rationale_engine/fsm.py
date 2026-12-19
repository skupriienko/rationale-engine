"""7-Law Rationale Finite State Machine (FSM) and deterministic path fuzzer."""

from __future__ import annotations

import random
import re
from typing import Any

from rationale_engine.auditor import verify_rationale

RATIONALE_FSM_STATES: tuple[str, ...] = (
    "CONTEXT_BLUF",
    "L1_AXIOMS",
    "L2_FAILURE_MODEL",
    "L3_TRADEOFF_DOOR",
    "L4_MECHANISM",
    "L5_KILL_CRITERIA",
    "SEALED_DECISION",
)

RATIONALE_FSM_TRANSITIONS: dict[str, tuple[str, ...]] = {
    "CONTEXT_BLUF": ("L1_AXIOMS",),
    "L1_AXIOMS": ("L2_FAILURE_MODEL",),
    "L2_FAILURE_MODEL": ("L3_TRADEOFF_DOOR",),
    "L3_TRADEOFF_DOOR": ("L4_MECHANISM",),
    "L4_MECHANISM": ("L5_KILL_CRITERIA",),
    "L5_KILL_CRITERIA": ("SEALED_DECISION",),
    "SEALED_DECISION": (),
}

_WIRE_PAYLOAD_RE = re.compile(r"^\s*(?:\{\s*\"jsonrpc\"|SYNTAX\s+=\s*\"proto[23]\"|CREATE\s+TABLE\s+)", re.IGNORECASE)


def audit_rationale_fsm(
    markdown_text: str,
    *,
    profile: str = "auto",
    is_machine_wire: bool = False,
) -> dict[str, Any]:
    """Verify a rationale document against the 7 Epistemic FSM Laws."""
    if is_machine_wire or _WIRE_PAYLOAD_RE.match(markdown_text):
        return {
            "passed": False,
            "score": 0.0,
            "wire_bypassed": True,
            "states_reached": ["CONTEXT_BLUF"],
            "laws": [
                {
                    "id": "LAW_07_WIRE_BOUNDARY_GUARD",
                    "passed": False,
                    "detail": "Machine-wire payload detected; never apply prose rationale gates to wire formats.",
                }
            ],
        }

    report = verify_rationale(markdown_text, profile=profile, strict_order=True)
    present_count = len(report.present_layers)
    findings_ids = {f["rule_id"] for f in report.findings}
    metrics = report.metrics

    laws = [
        {
            "id": "LAW_01_AXIOMATIC_ANCHOR",
            "passed": present_count >= 1 and "RAT-008" not in findings_ids,
            "detail": "Layer 1 establishes first-principles axioms rather than changelog-only diffs.",
        },
        {
            "id": "LAW_02_PREMORTEM_FAILURE",
            "passed": present_count >= 2
            and len(report.missing_layers) == 0
            or "Threat Model / Failure Mode" not in report.missing_layers,
            "detail": "Layer 2 identifies concrete failure modes, CWEs, or downside asymmetry.",
        },
        {
            "id": "LAW_03_MONOTONIC_ORDER",
            "passed": report.order_preserved,
            "detail": "Layers progress strictly from General (L1) to Specific (L5).",
        },
        {
            "id": "LAW_04_TRADEOFF_CONTRAST",
            "passed": "RAT-023" not in findings_ids and len(report.missing_layers) == 0,
            "detail": "Layer 3 contrasts alternatives with Via Negativa / SemVer / Door clarity.",
        },
        {
            "id": "LAW_05_CONCRETE_MECHANISM",
            "passed": present_count >= 4 and len(report.shallow_warnings) == 0,
            "detail": "Layer 4 binds to concrete runtime symbols or operational owners.",
        },
        {
            "id": "LAW_06_FALSIFIABLE_BOUNDARY",
            "passed": "RAT-032" not in findings_ids
            and "RAT-033" not in findings_ids
            and metrics.get("todo_tbd_hits", 0) == 0,
            "detail": "Layer 5 defines falsifiable edge cases/kill criteria with zero unresolved TODO/TBD.",
        },
        {
            "id": "LAW_07_WIRE_BOUNDARY_GUARD",
            "passed": True,
            "detail": "Human-readable proposal separated from machine wire payloads.",
        },
    ]

    states_reached = ["CONTEXT_BLUF"]
    state_map = ("L1_AXIOMS", "L2_FAILURE_MODEL", "L3_TRADEOFF_DOOR", "L4_MECHANISM", "L5_KILL_CRITERIA")
    for idx in range(min(present_count, 5)):
        states_reached.append(state_map[idx])
    if all(law["passed"] for law in laws):
        states_reached.append("SEALED_DECISION")

    passed_laws = sum(1 for law in laws if law["passed"])
    score = round((passed_laws / len(laws)) * 100.0, 1)
    return {
        "passed": passed_laws == len(laws),
        "score": score,
        "wire_bypassed": False,
        "states_reached": states_reached,
        "laws": laws,
        "report": report.to_dict(),
    }


def fuzz_rationale_fsm(*, trials: int = 128, seed: int = 42) -> dict[str, Any]:
    """Deterministically fuzz the 7-state Rationale FSM for reachability and zero deadlocks."""
    rng = random.Random(seed)  # noqa: S311  # nosec B311
    completed = 0
    for _ in range(max(1, trials)):
        curr = "CONTEXT_BLUF"
        steps = 0
        while curr != "SEALED_DECISION":
            options = RATIONALE_FSM_TRANSITIONS[curr]
            if not options or steps > len(RATIONALE_FSM_STATES) * 2:
                return {"passed": False, "trials": trials, "completed": completed, "stuck_at": curr}
            curr = rng.choice(options)
            steps += 1
        completed += 1
    return {
        "passed": True,
        "trials": trials,
        "completed": completed,
        "seed": seed,
        "states": list(RATIONALE_FSM_STATES),
    }
