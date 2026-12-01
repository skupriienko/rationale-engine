"""C-ABI ctypes bridge to rust/target/release/librationale_rs with 1:1 Python fallback."""

from __future__ import annotations

import ctypes
import json
import os
import re
import sys
import time
from pathlib import Path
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

_LIB_CACHE: ctypes.CDLL | None = None
_LIB_CHECKED = False


def _candidate_lib_paths() -> list[Path]:
    pkg_dir = Path(__file__).resolve().parent
    repo_root = pkg_dir.parent.parent
    lib_name = (
        "librationale_rs.dylib"
        if sys.platform == "darwin"
        else ("rationale_rs.dll" if os.name == "nt" else "librationale_rs.so")
    )
    return [
        pkg_dir / lib_name,
        repo_root / "rust" / "target" / "release" / lib_name,
        repo_root / "rust" / "target" / "debug" / lib_name,
    ]


def _load_rust_lib() -> ctypes.CDLL | None:
    global _LIB_CACHE, _LIB_CHECKED
    if _LIB_CHECKED:
        return _LIB_CACHE
    _LIB_CHECKED = True
    for candidate in _candidate_lib_paths():
        if candidate.is_file():
            try:
                lib = ctypes.CDLL(str(candidate))
                lib.rationale_analyze_utf8.argtypes = [
                    ctypes.c_char_p,
                    ctypes.c_size_t,
                    ctypes.POINTER(ctypes.c_size_t),
                ]
                lib.rationale_analyze_utf8.restype = ctypes.c_void_p
                lib.rationale_free_buf.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
                lib.rationale_free_buf.restype = None
                _LIB_CACHE = lib
                return lib
            except OSError:
                continue
    return None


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
    """Pure-Python 1:1 fallback matching rust/src/lib.rs telemetry."""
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
    cwe_rfc_iso_tokens = sum(
        1 for tok in tokens if tok.upper().startswith(("CWE-", "RFC", "ISO"))
    )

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


def analyze_rationale_rust(text: str) -> dict[str, Any] | None:
    """Invoke compiled Rust C-ABI scanner, freeing heap memory safely in finally."""
    lib = _load_rust_lib()
    if lib is None:
        return None
    raw = text.encode("utf-8")
    out_len = ctypes.c_size_t(0)
    ptr = lib.rationale_analyze_utf8(raw, len(raw), ctypes.byref(out_len))
    if not ptr:
        return None
    try:
        payload = ctypes.string_at(ptr, out_len.value).decode("utf-8")
        data = json.loads(payload)
        return dict(data)
    finally:
        lib.rationale_free_buf(ptr, out_len.value)


def analyze_rationale_fast(text: str, *, prefer_rust: bool = True) -> dict[str, Any]:
    """Scan rationale Markdown using Rust C-ABI when available, else pure Python."""
    if prefer_rust:
        rust_out = analyze_rationale_rust(text)
        if rust_out is not None:
            return rust_out
    return analyze_rationale_python(text)


def benchmark_backends(text: str, *, iterations: int = 200) -> dict[str, Any]:
    """Benchmark Rust C-ABI vs pure-Python scanner latency."""
    iters = max(1, min(iterations, 5000))
    t0 = time.perf_counter()
    for _ in range(iters):
        analyze_rationale_python(text)
    py_us = ((time.perf_counter() - t0) / iters) * 1_000_000.0

    rust_available = _load_rust_lib() is not None
    rust_us: float | None = None
    speedup: float | None = None
    if rust_available:
        t1 = time.perf_counter()
        for _ in range(iters):
            analyze_rationale_rust(text)
        rust_us = ((time.perf_counter() - t1) / iters) * 1_000_000.0
        speedup = round(py_us / rust_us, 2) if rust_us > 0 else None

    return {
        "iterations": iters,
        "rust_available": rust_available,
        "python_us_per_call": round(py_us, 2),
        "rust_us_per_call": round(rust_us, 2) if rust_us is not None else None,
        "speedup_x": speedup,
    }
