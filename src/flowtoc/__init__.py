"""Zero-dependency Goldratt TOC flow profiler, Bus-Factor & Code-Orphan detector, and Vitruvius scorer."""

from __future__ import annotations

from .flow_engine import (
    analyze_toc_flow,
    compute_bus_factor,
    detect_tectonic_faults,
    score_lencioni_signals,
    score_vitruvius_health,
)
from .license_guard import issue_offline_token, verify_license_token
from .models import OwnershipRecord, ReviewSignal, WorkflowEvent
from .repo_scanner import scan_repository
from .rust_core import benchmark_backends, ping_raw, using_rust_backend

__version__ = "1.0.2"

__all__ = [
    "OwnershipRecord",
    "ReviewSignal",
    "WorkflowEvent",
    "__version__",
    "analyze_toc_flow",
    "benchmark_backends",
    "compute_bus_factor",
    "detect_tectonic_faults",
    "issue_offline_token",
    "ping_raw",
    "scan_repository",
    "score_lencioni_signals",
    "score_vitruvius_health",
    "using_rust_backend",
    "verify_license_token",
]
