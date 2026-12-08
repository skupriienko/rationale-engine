"""Safe subprocess worker management for the #![forbid(unsafe_code)] `rationale-rs` binary."""

from __future__ import annotations

import json
import os
import shutil
import subprocess  # noqa: S404  # nosec B404
import threading
import time
import weakref
from pathlib import Path
from typing import Any

from .fallback import analyze_rationale_python


def _find_rust_binary() -> Path | None:
    pkg_dir = Path(__file__).resolve().parent.parent
    repo_root = pkg_dir.parent.parent
    bin_name = "rationale-rs.exe" if os.name == "nt" else "rationale-rs"
    candidates = [
        pkg_dir / bin_name,
        repo_root / "rust" / "target" / "release" / bin_name,
        repo_root / "rust" / "target" / "debug" / bin_name,
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    found = shutil.which(bin_name)
    return Path(found) if found else None


def _terminate_process(proc: subprocess.Popen[bytes]) -> None:
    """Close worker pipes and terminate the subprocess with a kill() fallback."""
    try:
        if proc.stdin is not None:
            proc.stdin.close()
    except OSError:
        pass
    try:
        if proc.stdout is not None:
            proc.stdout.close()
    except OSError:
        pass
    try:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=1.0)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=1.0)
    except (OSError, subprocess.SubprocessError):
        pass


def _read_exact(stream: Any, size: int) -> bytes:
    chunks: list[bytes] = []
    remaining = size
    while remaining > 0:
        part = stream.read(remaining)
        if not part:
            break
        chunks.append(part)
        remaining -= len(part)
    return b"".join(chunks)


class RustWorker:
    """Thread-safe subprocess worker lifecycle manager using weakref.finalize."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._proc: subprocess.Popen[bytes] | None = None
        self._finalizer: weakref.finalize[Any, Any] | None = None

    def close(self) -> None:
        with self._lock:
            self._close_locked()

    def _close_locked(self) -> None:
        proc = self._proc
        finalizer = self._finalizer
        self._proc = None
        self._finalizer = None
        if finalizer is not None:
            finalizer()
        elif proc is not None:
            _terminate_process(proc)

    def _ensure_started_locked(self, bin_path: Path) -> subprocess.Popen[bytes] | None:
        if self._proc is not None and self._proc.poll() is None:
            return self._proc
        self._close_locked()
        try:
            proc = subprocess.Popen(  # noqa: S603  # nosec B603
                [str(bin_path), "--worker"],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
            )
        except OSError:
            self._proc = None
            self._finalizer = None
            return None
        self._proc = proc
        # Finalizer takes `proc` directly so `self` is never strongly pinned.
        self._finalizer = weakref.finalize(self, _terminate_process, proc)
        return proc

    def analyze(self, text: str, bin_path: Path | None = None) -> dict[str, Any] | None:
        resolved = bin_path if bin_path is not None else _find_rust_binary()
        if resolved is None:
            return None
        raw_bytes = text.encode("utf-8")
        header = f"{len(raw_bytes)}\n".encode("ascii")
        with self._lock:
            proc = self._ensure_started_locked(resolved)
            if proc is None or proc.stdin is None or proc.stdout is None:
                return None
            try:
                proc.stdin.write(header)
                proc.stdin.write(raw_bytes)
                proc.stdin.flush()
                resp_header = proc.stdout.readline()
                if not resp_header:
                    self._close_locked()
                    return None
                resp_len = int(resp_header.decode("ascii").strip())
                payload = _read_exact(proc.stdout, resp_len)
                if len(payload) != resp_len:
                    self._close_locked()
                    return None
                parsed = json.loads(payload.decode("utf-8"))
                if isinstance(parsed, dict) and "error" not in parsed:
                    return dict(parsed)
            except (OSError, ValueError, json.JSONDecodeError):
                self._close_locked()
        return None


_WORKER_MANAGER = RustWorker()


def _close_rust_worker() -> None:
    _WORKER_MANAGER.close()


def is_rust_available() -> bool:
    """Return True when the pure safe Rust `rationale-rs` binary is available."""
    return _find_rust_binary() is not None


def _ensure_worker(bin_path: Path) -> subprocess.Popen[bytes] | None:
    with _WORKER_MANAGER._lock:
        return _WORKER_MANAGER._ensure_started_locked(bin_path)


def analyze_rationale_rust(text: str) -> dict[str, Any] | None:
    """Invoke the #![forbid(unsafe_code)] `rationale-rs --worker` pipe (zero C-ABI, zero unsafe)."""
    return _WORKER_MANAGER.analyze(text)


def benchmark_backends(text: str, *, iterations: int = 200) -> dict[str, Any]:
    """Benchmark in-process Python scanner vs safe `rationale-rs` binary."""
    iters = max(1, min(iterations, 5000))
    t0 = time.perf_counter()
    for _ in range(iters):
        analyze_rationale_python(text)
    py_us = ((time.perf_counter() - t0) / iters) * 1_000_000.0

    rust_available = _find_rust_binary() is not None
    rust_us: float | None = None
    if rust_available:
        rust_iters = min(iters, 25)
        t1 = time.perf_counter()
        for _ in range(rust_iters):
            analyze_rationale_rust(text)
        rust_us = ((time.perf_counter() - t1) / rust_iters) * 1_000_000.0

    return {
        "iterations": iters,
        "rust_available": rust_available,
        "rust_forbid_unsafe": True,
        "python_us_per_call": round(py_us, 2),
        "rust_cli_us_per_call": round(rust_us, 2) if rust_us is not None else None,
    }
