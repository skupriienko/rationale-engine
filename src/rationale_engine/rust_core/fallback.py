"""Pure-Python 1:1 scanner matching `rust/src/lib.rs` telemetry."""

from __future__ import annotations

import re
from typing import Any

_WEASEL_RE = re.compile(
    r"(?<![A-Za-z0-9_])(?:obviously|simply|just|best practice|everyone knows|clearly)(?![A-Za-z0-9_])",
    re.IGNORECASE,
)
_CHANGELOG_RE = re.compile(
    r"(?<![A-Za-z0-9_])(?:switched to|updated to|migrated to|refactored to)(?![A-Za-z0-9_])",
    re.IGNORECASE,
)
_TODO_RE = re.compile(r"(?<![A-Za-z0-9_])(?:todo|tbd|fixme)(?![A-Za-z0-9_])", re.IGNORECASE)
_ONE_WAY_RE = re.compile(r"(?<![A-Za-z0-9_])(?:one-way door|one way door|irreversible)(?![A-Za-z0-9_])", re.IGNORECASE)
_TWO_WAY_RE = re.compile(r"(?<![A-Za-z0-9_])(?:two-way door|two way door|reversible)(?![A-Za-z0-9_])", re.IGNORECASE)
_KILL_RE = re.compile(
    r"(?<![A-Za-z0-9_])(?:kill criteria|rollback|revert|stop-loss|abort trigger)(?![A-Za-z0-9_])",
    re.IGNORECASE,
)
_SYCOPHANCY_RE = re.compile(
    r"(?<![A-Za-z0-9_])(?:great idea|excellent choice|seamless|future-proof|no downsides|blazingly fast)(?![A-Za-z0-9_])",
    re.IGNORECASE,
)


def _strip_inline_code(line: str) -> tuple[str, int]:
    out: list[str] = []
    spans = 0
    in_span = False
    for ch in line:
        if ch == "`":
            if not in_span:
                spans += 1
            in_span = not in_span
            out.append(" ")
        elif not in_span:
            out.append(ch)
    return "".join(out), spans


def analyze_rationale_python(text: str) -> dict[str, Any]:
    """Pure-Python 1:1 scanner matching rust/src/lib.rs telemetry."""
    raw_lines = text.splitlines()
    idx = 0
    if raw_lines and raw_lines[0].strip() == "---":
        idx = 1
        while idx < len(raw_lines):
            if raw_lines[idx].strip() == "---":
                idx += 1
                break
            idx += 1

    in_fence = False
    fence_char = "`"
    headings = 0
    decision_blocks = 0
    bullets = 0
    tables = 0
    code_blocks = 0
    code_spans = 0
    prose_parts: list[str] = []

    while idx < len(raw_lines):
        line = raw_lines[idx]
        trimmed = line.lstrip()
        if not in_fence and (trimmed.startswith("```") or trimmed.startswith("~~~")):
            in_fence = True
            fence_char = trimmed[0]
            code_blocks += 1
            idx += 1
            continue
        if in_fence:
            marker = "```" if fence_char == "`" else "~~~"
            if trimmed.startswith(marker):
                in_fence = False
            idx += 1
            continue

        if trimmed.startswith("#"):
            headings += 1
            low = trimmed.lower()
            if "decision" in low or "рішення" in low:
                decision_blocks += 1
        if trimmed.startswith("- ") or trimmed.startswith("* "):
            bullets += 1
        if trimmed.startswith("|") and "|" in trimmed[1:]:
            tables += 1

        cleaned, spans = _strip_inline_code(line)
        code_spans += spans
        prose_parts.append(cleaned)
        idx += 1

    prose_buf = "\n".join(prose_parts)
    tokens = prose_buf.split()
    numeric_metrics = sum(1 for tok in tokens if any("0" <= c <= "9" for c in tok))
    cwe_rfc_iso_tokens = sum(1 for tok in tokens if tok.upper().startswith(("CWE-", "RFC", "ISO")))

    return {
        "backend": "python",
        "chars": len(text),
        "bytes": len(text.encode("utf-8")),
        "words": len(tokens),
        "lines": len(raw_lines),
        "headings": headings,
        "decision_blocks": decision_blocks,
        "bullets": bullets,
        "tables": tables,
        "code_blocks": code_blocks,
        "code_spans": code_spans,
        "numeric_metrics": numeric_metrics,
        "cwe_rfc_iso_tokens": cwe_rfc_iso_tokens,
        "weasel_hits": len(_WEASEL_RE.findall(prose_buf)),
        "changelog_verbs": len(_CHANGELOG_RE.findall(prose_buf)),
        "todo_tbd_hits": len(_TODO_RE.findall(prose_buf)),
        "one_way_door_hits": len(_ONE_WAY_RE.findall(prose_buf)),
        "two_way_door_hits": len(_TWO_WAY_RE.findall(prose_buf)),
        "kill_criteria_hits": len(_KILL_RE.findall(prose_buf)),
        "sycophancy_hits": len(_SYCOPHANCY_RE.findall(prose_buf)),
    }
