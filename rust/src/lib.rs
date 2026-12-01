use std::slice;
use std::str;

#[derive(Default)]
struct ScanMetrics {
    chars: usize,
    bytes: usize,
    words: usize,
    lines: usize,
    headings: usize,
    decision_blocks: usize,
    bullets: usize,
    tables: usize,
    code_blocks: usize,
    code_spans: usize,
    numeric_metrics: usize,
    cwe_rfc_iso_tokens: usize,
    weasel_hits: usize,
    changelog_verbs: usize,
    todo_tbd_hits: usize,
    one_way_door_hits: usize,
    two_way_door_hits: usize,
    kill_criteria_hits: usize,
    sycophancy_hits: usize,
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
            let left_ok = i == 0 || !h[i - 1].is_ascii_alphanumeric();
            let right_ok = i + n.len() == h.len() || !h[i + n.len()].is_ascii_alphanumeric();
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

pub fn scan_rationale_str(input: &str) -> String {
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

#[no_mangle]
pub extern "C" fn rationale_analyze_utf8(ptr: *const u8, len: usize, out_len: *mut usize) -> *mut u8 {
    if ptr.is_null() || out_len.is_null() {
        return std::ptr::null_mut();
    }
    let slice_bytes = unsafe { slice::from_raw_parts(ptr, len) };
    let text = match str::from_utf8(slice_bytes) {
        Ok(s) => s,
        Err(_) => return std::ptr::null_mut(),
    };
    let json_str = scan_rationale_str(text);
    let mut boxed = json_str.into_bytes().into_boxed_slice();
    let res_len = boxed.len();
    let res_ptr = boxed.as_mut_ptr();
    std::mem::forget(boxed);
    unsafe {
        *out_len = res_len;
    }
    res_ptr
}

#[no_mangle]
pub extern "C" fn rationale_free_buf(ptr: *mut u8, len: usize) {
    if ptr.is_null() || len == 0 {
        return;
    }
    unsafe {
        let slice_ptr = std::ptr::slice_from_raw_parts_mut(ptr, len);
        let _ = Box::from_raw(slice_ptr);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn ignores_todo_inside_inline_code_and_fences() {
        let doc = "---\ntitle: Test\n---\n# Decision 1: Test\n```python\n# TODO: inside fence\n```\nCheck `TODO` marker and CWE-367 with rollback in 15 ms.\n";
        let out = scan_rationale_str(doc);
        assert!(out.contains("\"todo_tbd_hits\":0"));
        assert!(out.contains("\"cwe_rfc_iso_tokens\":1"));
        assert!(out.contains("\"kill_criteria_hits\":1"));
        assert!(out.contains("\"code_blocks\":1"));
    }

    #[test]
    fn detects_bare_todo_and_doors() {
        let doc = "## Decision 1: Migrate DB\nThis is a one-way door. TODO: add rollback.\n";
        let out = scan_rationale_str(doc);
        assert!(out.contains("\"todo_tbd_hits\":1"));
        assert!(out.contains("\"one_way_door_hits\":1"));
        assert!(out.contains("\"kill_criteria_hits\":1"));
    }
}
