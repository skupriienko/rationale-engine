"""12-tool Stdio JSON-RPC 2.0 MCP server for rationale-engine."""

from __future__ import annotations

import json
import sys
from typing import Any

from rationale_engine.advisor import advise_rationale_usage, list_audiences
from rationale_engine.auditor import render_rationale_template, verify_rationale
from rationale_engine.epistemic_rules import EPISTEMIC_RULE_CATALOG
from rationale_engine.formats import SUPPORTED_EXPORT_FORMATS, export_rationale
from rationale_engine.fsm import audit_rationale_fsm
from rationale_engine.mcda import evaluate_tradeoff_matrix
from rationale_engine.pipeline import run_rationale_chain
from rationale_engine.profiles import list_domain_profiles, register_domain_profile
from rationale_engine.rust_bridge import benchmark_backends
from rationale_engine.svg import render_rationale_svg

SUPPORTED_PROTOCOL_VERSIONS = ("2026-07-28", "2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
MAX_STDIN_LINE_BYTES = 4_194_304

MCP_TOOLS: tuple[dict[str, Any], ...] = (
    {
        "name": "rationale_template",
        "description": "Generate a structured 5-layer General-to-Specific blueprint for generic or software-engineering proposals.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "default": "Decision Proposal"},
                "profile": {"type": "string", "default": "generic"},
                "proposal_type": {"type": "string", "default": "decision"},
                "door_type": {"type": "string", "enum": ["two_way", "one_way"], "default": "two_way"},
                "decisions": {"type": "array", "items": {"type": "string"}},
            },
        },
    },
    {
        "name": "rationale_verify",
        "description": "Audit a Markdown proposal across all 5 General-to-Specific layers, per-decision blocks, and Pure Safe Rust metrics.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "profile": {"type": "string", "default": "auto"},
                "door_type": {"type": "string", "default": "auto"},
                "strict_order": {"type": "boolean", "default": True},
                "require_kill_criteria": {"type": "boolean", "default": False},
            },
            "required": ["text"],
        },
    },
    {
        "name": "rationale_chain",
        "description": "Run the 6-stage deterministic rationale pipeline (wire gate -> profile -> parser -> rules -> 7-Law FSM -> SVG + SHA-256 receipt).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "profile": {"type": "string", "default": "auto"},
                "door_type": {"type": "string", "default": "auto"},
                "require_kill_criteria": {"type": "boolean", "default": False},
            },
            "required": ["text"],
        },
    },
    {
        "name": "rationale_fsm",
        "description": "Evaluate a rationale document against the 7 Epistemic FSM Laws with machine-wire boundary gating.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "profile": {"type": "string", "default": "auto"},
                "is_machine_wire": {"type": "boolean", "default": False},
            },
            "required": ["text"],
        },
    },
    {
        "name": "rationale_mcda",
        "description": "Evaluate weighted Multi-Criteria Decision Analysis options and detect +/-15% sensitivity winner flips.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "options": {"type": "array", "items": {"type": "object"}},
                "weights": {"type": "object"},
                "perturbation": {"type": "number", "default": 0.15},
            },
            "required": ["options", "weights"],
        },
    },
    {
        "name": "rationale_export",
        "description": "Export a 5-layer rationale into 5-layer, MADR 4.0, GitHub PR, Executive Memo, Y-statement, ML Design Doc, or Agent Handoff format.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "profile": {"type": "string", "default": "generic"},
                "format": {"type": "string", "enum": list(SUPPORTED_EXPORT_FORMATS), "default": "5-layer"},
                "door_type": {"type": "string", "default": "two_way"},
                "decision_summary": {"type": "string", "default": ""},
                "layers": {"type": "object"},
            },
            "required": ["title"],
        },
    },
    {
        "name": "rationale_rules",
        "description": "List all 42 deterministic epistemic rules across 7 families.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "rationale_advise",
        "description": "Recommend whether, when, why, and at what rigor tier (bypass, compact_inline, standard_5_layer, strict_one_way_gate) to apply 5-layer rationale across 8 audiences and 6 AI/ML workflow stages.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "task_description": {"type": "string"},
                "audience": {"type": "string", "default": "staff_principal_engineer"},
                "ai_stage": {"type": "string", "default": "auto"},
                "door_type": {"type": "string", "default": "auto"},
                "is_machine_wire": {"type": "boolean", "default": False},
            },
            "required": ["task_description"],
        },
    },
    {
        "name": "rationale_svg",
        "description": "Render a zero-dependency light-atelier SVG scorecard from a rationale draft.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "profile": {"type": "string", "default": "auto"},
            },
            "required": ["text"],
        },
    },
    {
        "name": "rationale_profiles",
        "description": "List all built-in and custom 5-layer domain profiles (generic, software-engineering, product-business, ai-ml-systems, security-governance, scientific-research).",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "rationale_register_profile",
        "description": "Register a custom 5-layer domain profile at runtime.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "slug": {"type": "string"},
                "name": {"type": "string"},
                "description": {"type": "string"},
                "layer_titles": {"type": "array", "items": {"type": "string"}, "minItems": 5, "maxItems": 5},
                "default_door_type": {"type": "string", "enum": ["two_way", "one_way"], "default": "two_way"},
            },
            "required": ["slug", "name", "description", "layer_titles"],
        },
    },
    {
        "name": "rationale_benchmark",
        "description": "Benchmark Pure Safe Rust vs pure-Python scanner latency.",
        "inputSchema": {
            "type": "object",
            "properties": {"iterations": {"type": "integer", "default": 200}},
        },
    },
)


def handle_tool_call(name: str, args: dict[str, Any]) -> dict[str, Any]:
    """Dispatch an MCP tool invocation cleanly and return structured JSON."""
    if name == "rationale_template":
        md = render_rationale_template(
            title=str(args.get("title", "Decision Proposal")),
            profile=str(args.get("profile", "generic")),
            proposal_type=str(args.get("proposal_type", "decision")),
            door_type=str(args.get("door_type", "two_way")),
            decisions=args.get("decisions"),
        )
        return {"markdown": md}
    if name == "rationale_verify":
        return verify_rationale(
            str(args["text"]),
            profile=str(args.get("profile", "auto")),
            door_type=str(args.get("door_type", "auto")),
            strict_order=bool(args.get("strict_order", True)),
            require_kill_criteria=bool(args.get("require_kill_criteria", False)),
        ).to_dict()
    if name == "rationale_chain":
        return run_rationale_chain(
            str(args["text"]),
            profile=str(args.get("profile", "auto")),
            door_type=str(args.get("door_type", "auto")),
            require_kill_criteria=bool(args.get("require_kill_criteria", False)),
        )
    if name == "rationale_fsm":
        return audit_rationale_fsm(
            str(args["text"]),
            profile=str(args.get("profile", "auto")),
            is_machine_wire=bool(args.get("is_machine_wire", False)),
        )
    if name == "rationale_mcda":
        return evaluate_tradeoff_matrix(
            args["options"],
            args["weights"],
            perturbation=float(args.get("perturbation", 0.15)),
        )
    if name == "rationale_export":
        md = export_rationale(
            str(args["title"]),
            profile=str(args.get("profile", "generic")),
            fmt=str(args.get("format", "5-layer")),
            door_type=str(args.get("door_type", "two_way")),
            decision_summary=str(args.get("decision_summary", "")),
            layers=args.get("layers"),
        )
        return {"markdown": md}
    if name == "rationale_rules":
        return {"count": len(EPISTEMIC_RULE_CATALOG), "rules": [r.to_dict() for r in EPISTEMIC_RULE_CATALOG]}
    if name == "rationale_svg":
        rep = verify_rationale(str(args["text"]), profile=str(args.get("profile", "auto")))
        return {"svg": render_rationale_svg(rep.to_dict()), "passed": rep.passed, "score": rep.score}
    if name == "rationale_profiles":
        profs = list_domain_profiles()
        return {"count": len(profs), "profiles": profs}
    if name == "rationale_register_profile":
        titles = tuple(str(x) for x in args["layer_titles"])
        if len(titles) != 5:
            raise ValueError("layer_titles must have exactly 5 entries.")
        prof = register_domain_profile(
            str(args["slug"]),
            name=str(args["name"]),
            description=str(args["description"]),
            layer_titles=(titles[0], titles[1], titles[2], titles[3], titles[4]),
            default_door_type=str(args.get("default_door_type", "two_way")),
        )
        return prof.to_dict()
    if name == "rationale_advise":
        return {
            **advise_rationale_usage(
                str(args["task_description"]),
                audience=str(args.get("audience", "staff_principal_engineer")),
                ai_stage=str(args.get("ai_stage", "auto")),
                door_type=str(args.get("door_type", "auto")),
                is_machine_wire=bool(args.get("is_machine_wire", False)),
            ),
            "audiences_available": [a["slug"] for a in list_audiences()],
        }
    if name == "rationale_benchmark":
        sample = render_rationale_template("Benchmark", profile="software-engineering")
        return benchmark_backends(sample, iterations=int(args.get("iterations", 200)))
    raise KeyError(f"Unknown tool: {name}")


def handle_jsonrpc_request(req: dict[str, Any]) -> dict[str, Any] | None:
    """Process a single JSON-RPC 2.0 request object."""
    req_id = req.get("id")
    method = str(req.get("method", ""))
    params = req.get("params") or {}

    if method.startswith("notifications/"):
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "initialize":
        client_ver = str(params.get("protocolVersion", SUPPORTED_PROTOCOL_VERSIONS[0]))
        chosen = client_ver if client_ver in SUPPORTED_PROTOCOL_VERSIONS else SUPPORTED_PROTOCOL_VERSIONS[0]
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": chosen,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": "rationale-engine", "version": "2.0.1"},
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": list(MCP_TOOLS)}}
    if method == "tools/call":
        tool_name = str(params.get("name", ""))
        tool_args = dict(params.get("arguments") or {})
        try:
            res = handle_tool_call(tool_name, tool_args)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(res, ensure_ascii=False)}],
                    "isError": False,
                },
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"error": str(exc)})}],
                    "isError": True,
                },
            }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def serve_mcp_stdio() -> None:
    """Run newline-delimited JSON-RPC 2.0 MCP server over stdin/stdout."""
    read_limit = MAX_STDIN_LINE_BYTES + 2
    while True:
        raw_line = sys.stdin.readline(read_limit)
        if not raw_line:
            break
        oversized = len(raw_line) == read_limit and not raw_line.endswith("\n")
        if oversized:
            while True:
                tail = sys.stdin.readline(read_limit)
                if not tail or tail.endswith("\n"):
                    break
        elif len(raw_line.rstrip("\r\n").encode("utf-8")) > MAX_STDIN_LINE_BYTES:
            oversized = True
        if oversized:
            err = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {
                    "code": -32600,
                    "message": f"Request line exceeds maximum length of {MAX_STDIN_LINE_BYTES} bytes",
                },
            }
            sys.stdout.write(json.dumps(err) + "\n")
            sys.stdout.flush()
            continue
        line = raw_line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            err = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
            sys.stdout.write(json.dumps(err) + "\n")
            sys.stdout.flush()
            continue
        resp = handle_jsonrpc_request(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()
