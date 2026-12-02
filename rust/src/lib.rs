#![forbid(unsafe_code)]

use std::io::{self, BufRead, Write};
use std::str;

#[derive(Default, Debug, Clone, PartialEq, Eq)]
pub struct ScanMetrics {
    pub chars: usize,
    pub bytes: usize,
    pub words: usize,
    pub lines: usize,
    pub headings: usize,
    pub decision_blocks: usize,
    pub bullets: usize,
    pub tables: usize,
    pub code_blocks: usize,
    pub code_spans: usize,
    pub numeric_metrics: usize,
    pub cwe_rfc_iso_tokens: usize,
    pub weasel_hits: usize,
    pub changelog_verbs: usize,
    pub todo_tbd_hits: usize,
    pub one_way_door_hits: usize,
    pub two_way_door_hits: usize,
    pub kill_criteria_hits: usize,
    pub sycophancy_hits: usize,
}

fn contains_ascii_ci(haystack: &str, needle: &str) -> usize {
    if needle.is_empty() || haystack.len() < needle.len() {
        return 0;
    }
    let h = haystack.as_bytes();
    let n = needle.as_bytes();
    let mut count = 0usize;
    let mut i = 0usize;
    while i + n.len() <= h.len() {
        let mut matched = true;
        for j in 0..n.len() {
            if !h[i + j].eq_ignore_ascii_case(&n[j]) {
                matched = false;
                break;
            }
        }
        if matched {
            let left_ok = i == 0 || (!h[i - 1].is_ascii_alphanumeric() && h[i - 1] != b'_');
            let right_ok =
                i + n.len() == h.len() || (!h[i + n.len()].is_ascii_alphanumeric() && h[i + n.len()] != b'_');
            if left_ok && right_ok {
                count += 1;
                i += n.len();
                continue;
            }
        }
        i += 1;
    }
    count
}

fn strip_inline_code_and_count(line: &str, code_spans: &mut usize) -> String {
    let mut out = String::with_capacity(line.len());
    let mut in_span = false;
    for ch in line.chars() {
        if ch == '`' {
            if !in_span {
                *code_spans += 1;
            }
            in_span = !in_span;
            out.push(' ');
        } else if !in_span {
            out.push(ch);
        }
    }
    out
}

pub fn analyze_metrics(input: &str) -> ScanMetrics {
    let mut m = ScanMetrics {
        chars: input.chars().count(),
        bytes: input.len(),
        ..Default::default()
    };

    let raw_lines: Vec<&str> = input.lines().collect();
    m.lines = raw_lines.len();

    let mut idx = 0usize;
    if raw_lines.first().map(|l| l.trim()) == Some("---") {
        idx = 1;
        while idx < raw_lines.len() {
            if raw_lines[idx].trim() == "---" {
                idx += 1;
                break;
            }
            idx += 1;
        }
    }

    let mut in_fence = false;
    let mut fence_char = '`';
    let mut prose_buf = String::with_capacity(input.len());

    while idx < raw_lines.len() {
        let line = raw_lines[idx];
        let trimmed = line.trim_start();
        if !in_fence && (trimmed.starts_with("```") || trimmed.starts_with("~~~")) {
            in_fence = true;
            fence_char = trimmed.chars().next().unwrap_or('`');
            m.code_blocks += 1;
            idx += 1;
            continue;
        }
        if in_fence {
            let marker = if fence_char == '`' { "```" } else { "~~~" };
            if trimmed.starts_with(marker) {
                in_fence = false;
            }
            idx += 1;
            continue;
        }

        if trimmed.starts_with('#') {
            m.headings += 1;
            let low = trimmed.to_ascii_lowercase();
            if low.contains("decision") || low.contains("рішення") {
                m.decision_blocks += 1;
            }
        }
        if trimmed.starts_with("- ") || trimmed.starts_with("* ") {
            m.bullets += 1;
        }
        if trimmed.starts_with('|') && trimmed.contains('|') {
            m.tables += 1;
        }

        let cleaned = strip_inline_code_and_count(line, &mut m.code_spans);
        prose_buf.push_str(&cleaned);
        prose_buf.push('\n');
        idx += 1;
    }

    for tok in prose_buf.split_whitespace() {
        m.words += 1;
        if tok.chars().any(|c| c.is_ascii_digit()) {
            m.numeric_metrics += 1;
        }
        let up = tok.to_ascii_uppercase();
        if up.starts_with("CWE-") || up.starts_with("RFC") || up.starts_with("ISO") {
            m.cwe_rfc_iso_tokens += 1;
        }
    }

    for w in ["obviously", "simply", "just", "best practice", "everyone knows", "clearly"] {
        m.weasel_hits += contains_ascii_ci(&prose_buf, w);
    }
    for v in ["switched to", "updated to", "migrated to", "refactored to"] {
        m.changelog_verbs += contains_ascii_ci(&prose_buf, v);
    }
    for t in ["todo", "tbd", "fixme"] {
        m.todo_tbd_hits += contains_ascii_ci(&prose_buf, t);
    }
    for d in ["one-way door", "one way door", "irreversible"] {
        m.one_way_door_hits += contains_ascii_ci(&prose_buf, d);
    }
    for d in ["two-way door", "two way door", "reversible"] {
        m.two_way_door_hits += contains_ascii_ci(&prose_buf, d);
    }
    for k in ["kill criteria", "rollback", "revert", "stop-loss", "abort trigger"] {
        m.kill_criteria_hits += contains_ascii_ci(&prose_buf, k);
    }
    for s in ["great idea", "excellent choice", "seamless", "future-proof", "no downsides", "blazingly fast"] {
        m.sycophancy_hits += contains_ascii_ci(&prose_buf, s);
    }

    m
}

pub fn scan_rationale_str(input: &str) -> String {
    let m = analyze_metrics(input);
    format!(
        "{{\"backend\":\"rust\",\"chars\":{},\"bytes\":{},\"words\":{},\"lines\":{},\"headings\":{},\"decision_blocks\":{},\"bullets\":{},\"tables\":{},\"code_blocks\":{},\"code_spans\":{},\"numeric_metrics\":{},\"cwe_rfc_iso_tokens\":{},\"weasel_hits\":{},\"changelog_verbs\":{},\"todo_tbd_hits\":{},\"one_way_door_hits\":{},\"two_way_door_hits\":{},\"kill_criteria_hits\":{},\"sycophancy_hits\":{}}}",
        m.chars,
        m.bytes,
        m.words,
        m.lines,
        m.headings,
        m.decision_blocks,
        m.bullets,
        m.tables,
        m.code_blocks,
        m.code_spans,
        m.numeric_metrics,
        m.cwe_rfc_iso_tokens,
        m.weasel_hits,
        m.changelog_verbs,
        m.todo_tbd_hits,
        m.one_way_door_hits,
        m.two_way_door_hits,
        m.kill_criteria_hits,
        m.sycophancy_hits
    )
}

pub fn run_stdio_worker<R: BufRead, W: Write>(mut reader: R, mut writer: W) -> io::Result<()> {
    let mut header = String::new();
    loop {
        header.clear();
        let n = reader.read_line(&mut header)?;
        if n == 0 {
            return Ok(());
        }
        let byte_len: usize = header
            .trim()
            .parse()
            .map_err(|err| io::Error::new(io::ErrorKind::InvalidData, err))?;
        let mut buf = vec![0u8; byte_len];
        reader.read_exact(&mut buf)?;
        let out = match str::from_utf8(&buf) {
            Ok(text) => scan_rationale_str(text),
            Err(_) => String::from("{\"error\":\"invalid_utf8\"}"),
        };
        let resp_header = format!("{}\n", out.len());
        writer.write_all(resp_header.as_bytes())?;
        writer.write_all(out.as_bytes())?;
        writer.flush()?;
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::io::Cursor;

    #[test]
    fn ignores_todo_inside_inline_code_and_fences() {
        let doc = "---\ntitle: Test\n---\n# Decision 1: Test\n```python\n# TODO: inside fence\n```\nCheck `TODO` marker and CWE-367 with rollback in 15 ms.\n";
        let m = analyze_metrics(doc);
        assert_eq!(m.todo_tbd_hits, 0);
        assert_eq!(m.cwe_rfc_iso_tokens, 1);
        assert_eq!(m.kill_criteria_hits, 1);
        assert_eq!(m.code_blocks, 1);
    }

    #[test]
    fn detects_bare_todo_doors_and_sycophancy() {
        let doc = "## Decision 1: Migrate DB\nGreat idea! This is a one-way door. TODO: add rollback.\n";
        let m = analyze_metrics(doc);
        assert_eq!(m.todo_tbd_hits, 1);
        assert_eq!(m.one_way_door_hits, 1);
        assert_eq!(m.kill_criteria_hits, 1);
        assert_eq!(m.sycophancy_hits, 1);
    }

    #[test]
    fn snake_case_tokens_do_not_trigger_word_hits() {
        let doc = "Use just_once and todo_list helpers without false positives.";
        let m = analyze_metrics(doc);
        assert_eq!(m.weasel_hits, 0);
        assert_eq!(m.todo_tbd_hits, 0);
    }

    #[test]
    fn stdio_worker_roundtrip() {
        let sample = "## Decision 1: Test\nRollback if p99 > 50 ms.\n";
        let framed = format!("{}\n{}", sample.len(), sample);
        let mut out = Vec::new();
        run_stdio_worker(Cursor::new(framed.as_bytes()), &mut out).unwrap();
        let reply = String::from_utf8(out).unwrap();
        assert!(reply.contains("\"backend\":\"rust\""));
        assert!(reply.contains("\"kill_criteria_hits\":1"));
    }
}
