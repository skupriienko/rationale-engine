"""Tests for domain profiles, Ukrainian aliases, MCDA sensitivity, exports, CLI, and 11-tool MCP."""

from __future__ import annotations

import json

from rationale_engine import (
    evaluate_tradeoff_matrix,
    export_rationale,
    get_domain_profile,
    list_domain_profiles,
    register_domain_profile,
    verify_rationale,
)
from rationale_engine.cli import main as cli_main
from rationale_engine.mcp_server import MCP_TOOLS, handle_jsonrpc_request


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
    for fmt in ("5-layer", "madr", "github-pr", "executive-memo"):
        out = export_rationale("Adopt SQLite WAL", profile="software-engineering", fmt=fmt)
        assert "Adopt SQLite WAL" in out
        assert "1." in out and "5." in out


def test_cli_and_11_mcp_tools(capsys: object) -> None:
    assert cli_main(["profiles"]) == 0
    assert cli_main(["rules"]) == 0
    assert cli_main(["template", "--profile", "generic", "--title", "Pricing"]) == 0

    init = handle_jsonrpc_request(
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-11-25"}}
    )
    assert init is not None
    assert init["result"]["protocolVersion"] == "2025-11-25"

    tools_resp = handle_jsonrpc_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    assert tools_resp is not None
    assert len(tools_resp["result"]["tools"]) == 11
    assert len(MCP_TOOLS) == 11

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
    assert payload["count"] == 36
