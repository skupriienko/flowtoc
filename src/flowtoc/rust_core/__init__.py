"""Rust-first dispatch layer with exact pure-Python fallback parity."""

from __future__ import annotations

import time
from collections.abc import Mapping, Sequence
from typing import Any

from . import fallback
from .worker import call_worker, find_worker_binary


def using_rust_backend() -> bool:
    return find_worker_binary() is not None


def _dispatch(op: str, payload: dict[str, Any], backend: str) -> dict[str, Any] | None:
    if backend == "python":
        return None
    if backend in ("auto", "rust"):
        res = call_worker(op, payload)
        if res is not None:
            return res
        if backend == "rust":
            raise RuntimeError("Rust worker binary 'toc-flow-worker' is unavailable")
        return None
    raise ValueError(f"Unknown backend {backend!r}; expected 'auto', 'rust', or 'python'.")


def ping_raw(*, backend: str = "auto") -> dict[str, Any]:
    res = _dispatch("ping", {}, backend)
    return res if res is not None else fallback.ping()


def analyze_toc_flow_raw(
    events: Sequence[Mapping[str, Any]], *, backend: str = "auto"
) -> dict[str, Any]:
    norm = [dict(e) for e in events]
    res = _dispatch("analyze_toc_flow", {"events": norm}, backend)
    return res if res is not None else fallback.analyze_toc_flow(norm)


def compute_bus_factor_raw(
    records: Sequence[Mapping[str, Any]],
    *,
    orphan_threshold: float = 0.70,
    backend: str = "auto",
) -> dict[str, Any]:
    norm = [dict(r) for r in records]
    res = _dispatch(
        "compute_bus_factor", {"records": norm, "orphan_threshold": orphan_threshold}, backend
    )
    return (
        res
        if res is not None
        else fallback.compute_bus_factor(norm, orphan_threshold=orphan_threshold)
    )


def detect_tectonic_faults_raw(
    commits: Sequence[Sequence[str]],
    *,
    min_support: int = 2,
    min_jaccard: float = 0.30,
    backend: str = "auto",
) -> dict[str, Any]:
    norm = [[str(p) for p in c] for c in commits]
    res = _dispatch(
        "detect_tectonic_faults",
        {"commits": norm, "min_support": min_support, "min_jaccard": min_jaccard},
        backend,
    )
    return (
        res
        if res is not None
        else fallback.detect_tectonic_faults(norm, min_support=min_support, min_jaccard=min_jaccard)
    )


def benchmark_backends(iterations: int = 200) -> dict[str, Any]:
    iters = max(1, min(int(iterations), 5000))
    events = [
        {
            "commit_ts": 0.0,
            "review_start_ts": 3600.0,
            "approval_ts": 18000.0,
            "merge_ts": 21600.0,
            "deploy_ts": 25200.0,
            "active_coding_hours": 2.0,
        }
    ]
    records = [
        {"path": "core/a.py", "author": "alice", "lines": 80, "active": False},
        {"path": "core/a.py", "author": "bob", "lines": 20, "active": True},
    ]
    commits = [["a/x.py", "b/y.py"], ["a/x.py", "b/y.py"], ["c/z.py"]]

    t0 = time.perf_counter()
    for _ in range(iters):
        fallback.analyze_toc_flow(events)
        fallback.compute_bus_factor(records)
        fallback.detect_tectonic_faults(commits)
    py_us = ((time.perf_counter() - t0) / iters) * 1_000_000.0

    rust_avail = using_rust_backend()
    rust_us: float | None = None
    if rust_avail:
        r_iters = min(iters, 100)
        t1 = time.perf_counter()
        for _ in range(r_iters):
            analyze_toc_flow_raw(events, backend="rust")
            compute_bus_factor_raw(records, backend="rust")
            detect_tectonic_faults_raw(commits, backend="rust")
        rust_us = ((time.perf_counter() - t1) / r_iters) * 1_000_000.0

    speedup = round(py_us / rust_us, 2) if (rust_us is not None and rust_us > 0) else None
    return {
        "ok": True,
        "iterations": iters,
        "rust_available": rust_avail,
        "rust_forbid_unsafe": True,
        "backend_active": "rust" if rust_avail else "python",
        "python_us_per_call": round(py_us, 2),
        "rust_us_per_call": round(rust_us, 2) if rust_us is not None else None,
        "speedup": speedup,
    }
