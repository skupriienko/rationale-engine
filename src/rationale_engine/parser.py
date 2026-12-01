"""Block- and fence-aware Markdown parser for multi-decision 5-layer rationales."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from rationale_engine.profiles import DomainProfile, LayerSpec

_DECISION_HEADING_RE = re.compile(
    r"^(#{1,3})\s+(?:Decision|Рішення)\s*(?:\d+|[A-Za-z0-9_-]+)?\s*[:\-—.]?\s*(.*)$",
    re.IGNORECASE,
)
_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
_NUMBERED_LEAD_RE = re.compile(r"^\s*\d+\.\s+\*\*(.+?)\*\*(.*)$")
_BOLD_LEAD_RE = re.compile(r"^\s*\*\*(.+?)\*\*\s*[:\-—]\s*(.*)$")


@dataclass(frozen=True, slots=True)
class LayerMatch:
    """Matched layer heading and extracted body inside a single decision block."""

    layer: LayerSpec
    heading_line: int
    heading_text: str
    body_text: str

    @property
    def body_chars(self) -> int:
        return len(self.body_text.strip())


@dataclass(frozen=True, slots=True)
class DecisionBlock:
    """Single decision unit parsed from a proposal document."""

    index: int
    title: str
    raw_text: str
    start_line: int
    matched_layers: tuple[LayerMatch, ...] = field(default_factory=tuple)


@dataclass(frozen=True, slots=True)
class ParsedDocument:
    """Structured parse result with code fences and frontmatter cleanly isolated."""

    decisions: tuple[DecisionBlock, ...]
    prose_without_code: str
    has_frontmatter: bool


def strip_frontmatter_and_fences(markdown_text: str) -> tuple[list[tuple[int, str]], bool]:
    """Return (1-based line_no, line_text) outside YAML frontmatter and fenced code blocks."""
    raw_lines = markdown_text.splitlines()
    idx = 0
    has_fm = False
    if raw_lines and raw_lines[0].strip() == "---":
        end_fm = -1
        for j in range(1, len(raw_lines)):
            if raw_lines[j].strip() == "---":
                end_fm = j
                break
        if end_fm != -1:
            has_fm = True
            idx = end_fm + 1

    kept: list[tuple[int, str]] = []
    in_fence = False
    fence_char = "`"
    while idx < len(raw_lines):
        line = raw_lines[idx]
        trimmed = line.lstrip()
        if not in_fence and (trimmed.startswith("```") or trimmed.startswith("~~~")):
            in_fence = True
            fence_char = trimmed[0]
            idx += 1
            continue
        if in_fence:
            marker = "```" if fence_char == "`" else "~~~"
            if trimmed.startswith(marker):
                in_fence = False
            idx += 1
            continue
        kept.append((idx + 1, line))
        idx += 1
    return kept, has_fm


def _strip_inline_code(text: str) -> str:
    out: list[str] = []
    in_span = False
    for ch in text:
        if ch == "`":
            in_span = not in_span
            out.append(" ")
        elif not in_span:
            out.append(ch)
    return "".join(out)


def _match_structural_layer(line: str, profile: DomainProfile) -> tuple[LayerSpec, str] | None:
    """Match a layer ONLY on structural heading, numbered-bold, or bold-lead lines."""
    candidate = ""
    inline_tail = ""
    m_head = _HEADING_RE.match(line.strip())
    if m_head:
        candidate = m_head.group(2).strip()
    else:
        m_num = _NUMBERED_LEAD_RE.match(line)
        if m_num:
            candidate = m_num.group(1).strip()
            inline_tail = m_num.group(2).lstrip(" :-—").strip()
        else:
            m_bold = _BOLD_LEAD_RE.match(line)
            if m_bold:
                candidate = m_bold.group(1).strip()
                inline_tail = m_bold.group(2).strip()

    if not candidate:
        return None

    low_cand = re.sub(r"^\d+[.)]\s*", "", candidate.lower()).strip()
    for layer in profile.layers:
        low_title = layer.title.lower()
        if low_title in low_cand or any(alias in low_cand for alias in layer.aliases):
            return layer, inline_tail
    return None


def _split_decision_segments(kept_lines: list[tuple[int, str]]) -> list[tuple[str, int, list[tuple[int, str]]]]:
    segments: list[tuple[str, int, list[tuple[int, str]]]] = []
    current_title = "Primary Decision"
    current_start = kept_lines[0][0] if kept_lines else 1
    current_lines: list[tuple[int, str]] = []
    found_explicit = False

    for line_no, line in kept_lines:
        m_dec = _DECISION_HEADING_RE.match(line.strip())
        if m_dec:
            if found_explicit and current_lines:
                segments.append((current_title, current_start, current_lines))
            found_explicit = True
            current_title = m_dec.group(2).strip() or line.strip().lstrip("# ").strip()
            current_start = line_no
            current_lines = []
        else:
            current_lines.append((line_no, line))

    if current_lines or found_explicit:
        segments.append((current_title, current_start, current_lines))
    return segments


def _parse_single_decision(
    dec_idx: int,
    title: str,
    start_line: int,
    seg_lines: list[tuple[int, str]],
    profile: DomainProfile,
) -> DecisionBlock:
    matches: list[LayerMatch] = []
    active_layer: LayerSpec | None = None
    active_line = start_line
    active_heading = ""
    active_body_lines: list[str] = []

    def _flush() -> None:
        if active_layer is not None:
            body = "\n".join(ln for ln in active_body_lines if ln.strip())
            matches.append(
                LayerMatch(
                    layer=active_layer,
                    heading_line=active_line,
                    heading_text=active_heading,
                    body_text=body,
                )
            )

    for line_no, line in seg_lines:
        hit = _match_structural_layer(line, profile)
        if hit is not None:
            _flush()
            active_layer, inline_tail = hit
            active_line = line_no
            active_heading = line.strip()
            active_body_lines = [inline_tail] if inline_tail else []
        elif active_layer is not None:
            if _HEADING_RE.match(line.strip()):
                # A non-layer heading ends the current layer section cleanly.
                _flush()
                active_layer = None
                active_body_lines = []
            else:
                active_body_lines.append(line)

    _flush()
    raw_seg = "\n".join(line for _, line in seg_lines)
    return DecisionBlock(
        index=dec_idx,
        title=title,
        raw_text=raw_seg,
        start_line=start_line,
        matched_layers=tuple(matches),
    )


def parse_rationale_document(markdown_text: str, profile: DomainProfile) -> ParsedDocument:
    """Parse Markdown into decision blocks and matched 5-layer sections."""
    kept_lines, has_fm = strip_frontmatter_and_fences(markdown_text)
    prose_without_code = "\n".join(_strip_inline_code(line) for _, line in kept_lines)

    if not kept_lines:
        return ParsedDocument(decisions=(), prose_without_code="", has_frontmatter=has_fm)

    segments = _split_decision_segments(kept_lines)
    decisions = [
        _parse_single_decision(dec_idx, title, start_line, seg_lines, profile)
        for dec_idx, (title, start_line, seg_lines) in enumerate(segments, start=1)
    ]

    return ParsedDocument(
        decisions=tuple(decisions),
        prose_without_code=prose_without_code,
        has_frontmatter=has_fm,
    )
