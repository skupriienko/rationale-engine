"""Unit tests for rationale_engine.rust_core snake_case parity and worker."""

from __future__ import annotations

import gc
import io
import json
import subprocess
import threading
import time
import weakref
from pathlib import Path
from typing import Any

import pytest

from rationale_engine.rust_bridge import analyze_rationale_fast, is_rust_available
from rationale_engine.rust_core import worker as worker_mod


class _FakePipe:
    def __init__(self, proc: _FakeProcess, *, is_stdout: bool = False) -> None:
        self._proc = proc
        self._is_stdout = is_stdout
        self.closed = False
        self._buffer = b""

    def write(self, data: bytes) -> int:
        self._proc.on_write(data)
        return len(data)

    def flush(self) -> None:
        return None

    def readline(self) -> bytes:
        return self._proc.next_response_header()

    def read(self, n: int) -> bytes:
        return self._proc.read_response_bytes(n)

    def close(self) -> None:
        self.closed = True


class _FakeProcess:
    def __init__(self, *, timeout_on_first_wait: bool = False, delay: float = 0.0) -> None:
        self.stdin = _FakePipe(self)
        self.stdout = _FakePipe(self, is_stdout=True)
        self.terminated = False
        self.killed = False
        self.wait_timeouts: list[float | None] = []
        self.timeout_on_first_wait = timeout_on_first_wait
        self.delay = delay
        self.in_flight = 0
        self.max_in_flight = 0
        self._pending_len = b""
        self._pending_payload = io.BytesIO()
        self._resp_bytes = b""

    def poll(self) -> int | None:
        return 0 if (self.terminated or self.killed) else None

    def terminate(self) -> None:
        self.terminated = True

    def kill(self) -> None:
        self.killed = True

    def wait(self, timeout: float | None = None) -> int:
        self.wait_timeouts.append(timeout)
        if self.timeout_on_first_wait and len(self.wait_timeouts) == 1:
            raise subprocess.TimeoutExpired(cmd="rationale-rs", timeout=timeout or 1.0)
        return 0

    def on_write(self, data: bytes) -> None:
        self._pending_len += data
        if b"\n" in self._pending_len:
            header, rest = self._pending_len.split(b"\n", 1)
            expected = int(header.decode("ascii"))
            if len(rest) >= expected:
                self._pending_len = b""
                self.in_flight += 1
                self.max_in_flight = max(self.max_in_flight, self.in_flight)
                if self.delay:
                    time.sleep(self.delay)
                payload = json.dumps({"backend": "rust", "weasel_hits": 0}).encode("utf-8")
                self._resp_bytes = payload
                self._pending_payload = io.BytesIO(payload)
                self.in_flight -= 1

    def next_response_header(self) -> bytes:
        return f"{len(self._resp_bytes)}\n".encode("ascii")

    def read_response_bytes(self, n: int) -> bytes:
        return self._pending_payload.read(n)


def test_snake_case_parity_and_default_backend() -> None:
    doc = "## Decision 1: Helpers\nUse just_once and todo_list helpers; rollback if p99 > 20 ms.\n"
    default_res = analyze_rationale_fast(doc)
    assert default_res["backend"] == "python"
    assert default_res["weasel_hits"] == 0
    assert default_res["todo_tbd_hits"] == 0

    if is_rust_available():
        rust_res = analyze_rationale_fast(doc, prefer_rust=True)
        assert rust_res["backend"] == "rust"
        assert rust_res["weasel_hits"] == default_res["weasel_hits"]
        assert rust_res["todo_tbd_hits"] == default_res["todo_tbd_hits"]
        assert rust_res["kill_criteria_hits"] == default_res["kill_criteria_hits"]


def test_worker_weakref_finalize_does_not_pin_self(monkeypatch: pytest.MonkeyPatch) -> None:
    assert "atexit" not in worker_mod.__dict__
    fake_proc = _FakeProcess()
    monkeypatch.setattr(subprocess, "Popen", lambda *a, **kw: fake_proc)

    mgr = worker_mod.RustWorker()
    res = mgr.analyze("hello", bin_path=Path("rationale-rs"))
    assert res == {"backend": "rust", "weasel_hits": 0}
    assert isinstance(mgr._finalizer, weakref.finalize)

    mgr_ref = weakref.ref(mgr)
    del mgr
    gc.collect()
    assert mgr_ref() is None
    assert fake_proc.terminated is True
    assert fake_proc.stdin.closed is True
    assert fake_proc.stdout.closed is True


def test_worker_kill_fallback_on_terminate_timeout(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_proc = _FakeProcess(timeout_on_first_wait=True)
    monkeypatch.setattr(subprocess, "Popen", lambda *a, **kw: fake_proc)

    mgr = worker_mod.RustWorker()
    res = mgr.analyze("hello", bin_path=Path("rationale-rs"))
    assert res == {"backend": "rust", "weasel_hits": 0}

    mgr.close()
    assert fake_proc.terminated is True
    assert fake_proc.killed is True
    assert fake_proc.wait_timeouts == [1.0, 1.0]


def test_worker_threading_lock_serializes_concurrent_calls(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_proc = _FakeProcess(delay=0.01)
    monkeypatch.setattr(subprocess, "Popen", lambda *a, **kw: fake_proc)

    mgr = worker_mod.RustWorker()
    assert isinstance(mgr._lock, type(threading.Lock()))

    results: list[dict[str, Any] | None] = []
    errors: list[BaseException] = []

    def _run() -> None:
        try:
            results.append(mgr.analyze("concurrent", bin_path=Path("rationale-rs")))
        except BaseException as exc:  # pragma: no cover - defensive
            errors.append(exc)

    threads = [threading.Thread(target=_run) for _ in range(6)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=5.0)

    mgr.close()
    assert not errors
    assert len(results) == 6
    assert all(r == {"backend": "rust", "weasel_hits": 0} for r in results)
    assert fake_proc.max_in_flight == 1
