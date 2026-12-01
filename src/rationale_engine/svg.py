"""Zero-dependency HTML-escaped light-atelier SVG scorecard for rationale audits."""

from __future__ import annotations

import html
from collections.abc import Mapping
from typing import Any


def render_rationale_svg(report: Mapping[str, Any]) -> str:
    """Render a deterministic SVG scorecard from a RationaleReport dict."""
    passed = bool(report.get("passed", False))
    score = float(report.get("score", 0.0))
    profile = html.escape(str(report.get("profile", "generic")))
    decisions = int(report.get("decisions_evaluated", 0))
    present = len(report.get("present_layers", []))
    backend = html.escape(str(report.get("metrics", {}).get("backend", "python")))

    badge_bg = "#15803d" if passed else "#b91c1c"
    badge_txt = "PASS" if passed else "FAIL"
    bar_w = max(0, min(320, int(round((score / 100.0) * 320))))

    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="520" height="170" viewBox="0 0 520 170" '
        'role="img" aria-label="Rationale Audit Scorecard">\n'
        '  <rect width="520" height="170" rx="10" fill="#faf9f6" stroke="#d6d3cd" stroke-width="1.5"/>\n'
        f'  <text x="20" y="32" font-family="ui-sans-serif,system-ui,sans-serif" font-size="15" font-weight="700" fill="#1c1917">'
        f"Rationale Audit · {profile}</text>\n"
        f'  <rect x="380" y="14" width="120" height="24" rx="12" fill="{badge_bg}"/>\n'
        f'  <text x="440" y="30" text-anchor="middle" font-family="ui-monospace,monospace" font-size="11" font-weight="700" fill="#ffffff">'
        f"{badge_txt}</text>\n"
        f'  <text x="20" y="68" font-family="ui-monospace,monospace" font-size="24" font-weight="700" fill="#1c1917">'
        f"{score:.1f}/100</text>\n"
        '  <rect x="160" y="50" width="320" height="14" rx="7" fill="#e7e5e4"/>\n'
        f'  <rect x="160" y="50" width="{bar_w}" height="14" rx="7" fill="{badge_bg}"/>\n'
        f'  <text x="20" y="106" font-family="ui-monospace,monospace" font-size="12" fill="#44403c">'
        f"Decisions: {decisions}  |  Layers: {present}/5  |  Backend: {backend}</text>\n"
        '  <text x="20" y="138" font-family="ui-monospace,monospace" font-size="11" fill="#78716c">'
        "5-Layer First-Principles Gate  |  rationale-engine v2.0.0</text>\n"
        "</svg>\n"
    )
