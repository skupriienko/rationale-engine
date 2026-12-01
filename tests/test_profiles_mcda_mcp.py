"""Tests for domain profiles, Ukrainian aliases, MCDA sensitivity, exports, CLI, and 11-tool MCP."""

from __future__ import annotations

import json

from rationale_engine import (
    advise_rationale_usage,
    evaluate_tradeoff_matrix,
    export_rationale,
    get_domain_profile,
    list_audiences,
    list_domain_profiles,
    register_domain_profile,
    verify_rationale,
)
from rationale_engine.cli import main as cli_main
from rationale_engine.mcp_server import MCP_TOOLS, handle_jsonrpc_request
from rationale_engine.rust_bridge import analyze_rationale_python, analyze_rationale_rust


def test_generic_ukrainian_headings_pass() -> None:
    uk_doc = """# Обґрунтування рішення: Оптимізація логістики

## Рішення 1: Консолідація складів

### 1. Першопринципи та фундаментальні закони
Витрати на страховий запас зростають пропорційно кореню з кількості незалежних вузлів.

### 2. Пре-мортем та модель відмов
Страйк перевізника на єдиному хабі зупиняє 100% відвантажень на 48 годин (асиметричний ризик).

### 3. Альтернативи, Via Negativa та двері рішень
Порівняння 3 складів проти 1 хаба (One-Way Door); Via Negativa: прибрати 30% неліквідних позицій.

### 4. Операційний механізм та відповідальні
Операційний директор контролює SLA 98.5% і резервні контракти з двома перевізниками.

### 5. Граничні випадки та критерії зупинки
Стрес-тест пікового попиту 2.5x; критерії зупинки та відкат на 3PL-партнера при SLA < 97%.
"""
    report = verify_rationale(uk_doc, profile="generic")
    assert report.passed is True, report.summary()
    assert report.score == 100.0


def test_custom_domain_profile_registration() -> None:
    register_domain_profile(
        "clinical-trial",
        name="Clinical Trial Protocol",
        description="5-layer rationale for clinical safety & efficacy protocols.",
        layer_titles=(
            "Biological & Pharmacokinetic Axioms",
            "Adverse Event Failure Model",
            "Cohort Design Trade-off",
            "Dosing Protocol & Biomarkers",
            "Stopping Rules & Edge Cases",
        ),
        default_door_type="one_way",
    )
    prof = get_domain_profile("clinical-trial")
    assert prof.default_door_type == "one_way"
    assert len(list_domain_profiles()) >= 7


def test_mcda_sensitivity_detects_fragile_flip() -> None:
    res = evaluate_tradeoff_matrix(
        options=[
            {"name": "Option A", "scores": {"safety": 9.0, "speed": 5.0}},
            {"name": "Option B", "scores": {"safety": 5.2, "speed": 9.0}},
        ],
        weights={"safety": 0.51, "speed": 0.49},
        perturbation=0.15,
    )
    assert res["winner"] == "Option B"
    assert res["fragile_flip_detected"] is True
    assert len(res["sensitivity_flips"]) >= 1


def test_export_formats_all_render() -> None:
    for fmt in ("5-layer", "madr", "github-pr", "executive-memo", "y-statement", "ml-design-doc", "agent-handoff"):
        out = export_rationale("Adopt SQLite WAL", profile="software-engineering", fmt=fmt)
        assert "Adopt SQLite WAL" in out


def test_advisor_and_v2_ai_sycophancy_rules() -> None:
    assert len(list_audiences()) == 8
    bypass = advise_rationale_usage("Fix typo in README", audience="staff_principal_engineer")
    assert bypass["should_activate"] is False
    assert bypass["rigor_tier"] == "bypass"

    ml_adv = advise_rationale_usage(
        "Irreversible vector index migration for RAG pipeline",
        audience="ml_ai_systems_engineer",
    )
    assert ml_adv["should_activate"] is True
    assert ml_adv["rigor_tier"] == "strict_one_way_gate"
    assert ml_adv["recommended_profile"] == "ai-ml-systems"

    syc_doc = """# Proposal: AI Router

## Decision 1: Add LLM Router

### 1. Information-Theoretic & Compute Fundamentals
Great idea! Token budgets bound multi-hop agent latency.

### 2. Hallucination, Prompt-Injection & Cost Failure Mode
Unbounded RAG retries cause 40M-token cost spikes and prompt injection drift.

### 3. Model/Deterministic Trade-off & Compatibility
Compare a frontier LLM router against a multi-agent workflow (One-Way Door).

### 4. Runtime Pipeline, Guardrails & Tool Bindings
Route calls through `router.py` with a 20s timeout and schema guard.

### 5. Adversarial Edge Cases, Evals & Kill Criteria
Monitor drift and rollback if needed.
"""
    py_m = analyze_rationale_python(syc_doc)
    rs_m = analyze_rationale_rust(syc_doc)
    assert rs_m is not None
    assert rs_m["sycophancy_hits"] == py_m["sycophancy_hits"] == 1

    rep = verify_rationale(syc_doc, profile="ai-ml-systems")
    rule_ids = {f["rule_id"] for f in rep.findings}
    assert "RAT-037" in rule_ids
    assert "RAT-038" in rule_ids
    assert "RAT-042" in rule_ids


def test_cli_and_12_mcp_tools(capsys: object) -> None:
    assert cli_main(["profiles"]) == 0
    assert cli_main(["rules"]) == 0
    assert cli_main(["audiences"]) == 0
    assert cli_main(["advise", "--task", "Fix typo in docs"]) == 0
    assert cli_main(["template", "--profile", "generic", "--title", "Pricing"]) == 0

    init = handle_jsonrpc_request(
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-11-25"}}
    )
    assert init is not None
    assert init["result"]["protocolVersion"] == "2025-11-25"

    tools_resp = handle_jsonrpc_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    assert tools_resp is not None
    assert len(tools_resp["result"]["tools"]) == 12
    assert len(MCP_TOOLS) == 12

    call_resp = handle_jsonrpc_request(
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "rationale_rules", "arguments": {}},
        }
    )
    assert call_resp is not None
    assert call_resp["result"]["isError"] is False
    payload = json.loads(call_resp["result"]["content"][0]["text"])
    assert payload["count"] == 42

    adv_resp = handle_jsonrpc_request(
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {
                "name": "rationale_advise",
                "arguments": {"task_description": "Migrate RAG pipeline", "audience": "ml_ai_systems_engineer"},
            },
        }
    )
    assert adv_resp is not None
    assert adv_resp["result"]["isError"] is False
