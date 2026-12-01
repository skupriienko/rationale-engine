"""CLI entrypoint for rationale-engine."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path

from rationale_engine.advisor import advise_rationale_usage, list_audiences
from rationale_engine.auditor import render_rationale_template, verify_rationale
from rationale_engine.epistemic_rules import EPISTEMIC_RULE_CATALOG
from rationale_engine.formats import export_rationale
from rationale_engine.fsm import audit_rationale_fsm
from rationale_engine.mcda import evaluate_tradeoff_matrix
from rationale_engine.mcp_server import serve_mcp_stdio
from rationale_engine.pipeline import run_rationale_chain
from rationale_engine.profiles import list_domain_profiles
from rationale_engine.rust_bridge import benchmark_backends
from rationale_engine.svg import render_rationale_svg


def _read_text(file_path: str | None, inline_text: str | None) -> str:
    if inline_text is not None:
        return inline_text
    if file_path:
        return Path(file_path).read_text(encoding="utf-8")
    if not sys.stdin.isatty():
        return sys.stdin.read()
    raise ValueError("Provide --file, --text, or pipe Markdown via stdin.")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="rationale-engine",
        description="First-Principles 5-Layer Proposal Rationale Engine (Generic & Software Engineering).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_tpl = sub.add_parser("template", help="Render a 5-layer rationale blueprint.")
    p_tpl.add_argument("--title", default="Decision Proposal")
    p_tpl.add_argument("--profile", default="generic")
    p_tpl.add_argument("--type", dest="proposal_type", default="decision")
    p_tpl.add_argument("--door", dest="door_type", choices=["two_way", "one_way"], default="two_way")
    p_tpl.add_argument("--decisions", default="")

    for cmd in ("verify", "chain", "fsm", "svg"):
        p_cmd = sub.add_parser(cmd, help=f"Run {cmd} on a rationale Markdown file.")
        p_cmd.add_argument("--file", default=None)
        p_cmd.add_argument("--text", default=None)
        p_cmd.add_argument("--profile", default="auto")
        if cmd in {"verify", "chain"}:
            p_cmd.add_argument("--door", dest="door_type", default="auto")
            p_cmd.add_argument("--require-kill-criteria", action="store_true")
            p_cmd.add_argument("--no-strict-order", action="store_true")
        if cmd in {"verify", "chain", "fsm"}:
            p_cmd.add_argument("--json", action="store_true")

    p_mcda = sub.add_parser("mcda", help="Evaluate MCDA trade-offs with +/-15 percent weight sensitivity.")
    p_mcda.add_argument("--file", required=True, help="JSON file with 'options' and 'weights'.")

    p_exp = sub.add_parser("export", help="Export rationale into 5-layer, madr, github-pr, or executive-memo.")
    p_exp.add_argument("--title", required=True)
    p_exp.add_argument("--profile", default="generic")
    p_exp.add_argument("--format", dest="fmt", default="madr")
    p_exp.add_argument("--door", dest="door_type", default="two_way")
    p_exp.add_argument("--summary", default="")

    sub.add_parser("rules", help="List all 42 epistemic audit rules.")
    sub.add_parser("profiles", help="List all built-in and custom domain profiles.")
    sub.add_parser("audiences", help="List all 8 supported target audiences.")

    p_adv = sub.add_parser("advise", help="Recommend rigor tier, profile, and format for a task & audience.")
    p_adv.add_argument("--task", required=True)
    p_adv.add_argument("--audience", default="staff_principal_engineer")
    p_adv.add_argument("--stage", default="auto")
    p_adv.add_argument("--door", default="auto")

    p_bench = sub.add_parser("benchmark", help="Benchmark Pure Safe Rust vs Python scanner.")
    p_bench.add_argument("--iterations", type=int, default=200)

    sub.add_parser("mcp", help="Run the 12-tool Stdio JSON-RPC 2.0 MCP server.")

    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.command == "mcp":
        serve_mcp_stdio()
        return 0

    if args.command == "profiles":
        print(json.dumps(list_domain_profiles(), indent=2))
        return 0

    if args.command == "rules":
        print(json.dumps([r.to_dict() for r in EPISTEMIC_RULE_CATALOG], indent=2))
        return 0

    if args.command == "audiences":
        print(json.dumps(list_audiences(), indent=2))
        return 0

    if args.command == "advise":
        res = advise_rationale_usage(
            args.task,
            audience=args.audience,
            ai_stage=args.stage,
            door_type=args.door,
        )
        print(json.dumps(res, indent=2))
        return 0

    if args.command == "benchmark":
        sample = render_rationale_template("Benchmark", profile="software-engineering")
        print(json.dumps(benchmark_backends(sample, iterations=args.iterations), indent=2))
        return 0

    if args.command == "template":
        decs = [d.strip() for d in args.decisions.split(",") if d.strip()] if args.decisions else None
        print(
            render_rationale_template(
                title=args.title,
                profile=args.profile,
                proposal_type=args.proposal_type,
                decisions=decs,
                door_type=args.door_type,
            )
        )
        return 0

    if args.command == "export":
        print(
            export_rationale(
                args.title,
                profile=args.profile,
                fmt=args.fmt,
                decision_summary=args.summary,
                door_type=args.door_type,
            )
        )
        return 0

    if args.command == "mcda":
        payload = json.loads(Path(args.file).read_text(encoding="utf-8"))
        res = evaluate_tradeoff_matrix(payload["options"], payload["weights"])
        print(json.dumps(res, indent=2))
        return 0

    text = _read_text(args.file, args.text)

    if args.command == "verify":
        report = verify_rationale(
            text,
            profile=args.profile,
            strict_order=not args.no_strict_order,
            door_type=args.door_type,
            require_kill_criteria=args.require_kill_criteria,
        )
        if args.json:
            print(json.dumps(report.to_dict(), indent=2))
        else:
            print(report.summary())
        return 0 if report.passed else 1

    if args.command == "chain":
        res = run_rationale_chain(
            text,
            profile=args.profile,
            strict_order=not args.no_strict_order,
            door_type=args.door_type,
            require_kill_criteria=args.require_kill_criteria,
        )
        if args.json:
            print(json.dumps(res, indent=2))
        else:
            print(f"CHAIN {'PASS' if res['passed'] else 'FAIL'} | Receipt: {res['receipt_sha256'][:16]}")
        return 0 if res["passed"] else 1

    if args.command == "fsm":
        res = audit_rationale_fsm(text, profile=args.profile)
        print(json.dumps(res, indent=2))
        return 0 if res["passed"] else 1

    if args.command == "svg":
        report = verify_rationale(text, profile=args.profile)
        print(render_rationale_svg(report.to_dict()))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
