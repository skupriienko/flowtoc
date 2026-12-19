"""High-level TOC flow, Vitruvius, and Lencioni scoring APIs."""

from __future__ import annotations

import ast
import math
from collections import Counter
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from .rust_core import (
    analyze_toc_flow_raw,
    compute_bus_factor_raw,
    detect_tectonic_faults_raw,
)


def analyze_toc_flow(
    events: Sequence[Mapping[str, Any]], *, backend: str = "auto"
) -> dict[str, Any]:
    """Analyze PR/commit pipeline wait-state muda and identify the Goldratt bottleneck."""
    return analyze_toc_flow_raw(events, backend=backend)


def compute_bus_factor(
    records: Sequence[Mapping[str, Any]],
    *,
    orphan_threshold: float = 0.70,
    backend: str = "auto",
) -> dict[str, Any]:
    """Compute file/repo bus factor, HHI concentration, and inactive Code Orphans."""
    return compute_bus_factor_raw(records, orphan_threshold=orphan_threshold, backend=backend)


def detect_tectonic_faults(
    commits: Sequence[Sequence[str]],
    *,
    min_support: int = 2,
    min_jaccard: float = 0.30,
    backend: str = "auto",
) -> dict[str, Any]:
    """Detect co-change tectonic fault lines across module boundaries."""
    return detect_tectonic_faults_raw(
        commits, min_support=min_support, min_jaccard=min_jaccard, backend=backend
    )


def score_vitruvius_health(root_dir: Path) -> dict[str, Any]:
    """Score Vitruvian triad (Firmitas, Utilitas, Venustas) over Python & Rust files."""
    py_files = sorted(
        p
        for p in root_dir.rglob("*.py")
        if ".git" not in p.parts and "target" not in p.parts and "__pycache__" not in p.parts
    )
    rs_files = sorted(
        p for p in root_dir.rglob("*.rs") if ".git" not in p.parts and "target" not in p.parts
    )
    test_files = [p for p in py_files if "tests" in p.parts or p.name.startswith("test_")]
    src_py = [p for p in py_files if p not in test_files]

    syntax_ok = 0
    doc_nodes = 0
    doc_present = 0
    long_funcs = 0
    total_funcs = 0

    for p in src_py:
        try:
            tree = ast.parse(p.read_text(encoding="utf-8"))
            syntax_ok += 1
        except (OSError, SyntaxError, UnicodeDecodeError):
            continue
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                doc_nodes += 1
                if ast.get_docstring(node):
                    doc_present += 1
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                total_funcs += 1
                end = getattr(node, "end_lineno", node.lineno) or node.lineno
                if (end - node.lineno) > 60:
                    long_funcs += 1

    rust_safe = sum(
        1
        for p in rs_files
        if "#![forbid(unsafe_code)]" in p.read_text(encoding="utf-8", errors="ignore")
    )

    test_ratio = min(1.0, len(test_files) / max(1, len(src_py)))
    syntax_ratio = syntax_ok / max(1, len(src_py)) if src_py else 1.0
    rust_safety_ratio = (rust_safe / len(rs_files)) if rs_files else 1.0
    firmitas = round(
        (0.45 * syntax_ratio + 0.35 * test_ratio + 0.20 * rust_safety_ratio) * 100.0, 2
    )

    has_readme = (root_dir / "README.md").is_file()
    has_pkg = (root_dir / "pyproject.toml").is_file() or (root_dir / "Cargo.toml").is_file()
    utilitas = round(((0.5 if has_readme else 0.0) + (0.5 if has_pkg else 0.0)) * 100.0, 2)

    doc_ratio = (doc_present / doc_nodes) if doc_nodes else 1.0
    concise_ratio = 1.0 - (long_funcs / total_funcs) if total_funcs else 1.0
    venustas = round((0.55 * doc_ratio + 0.45 * concise_ratio) * 100.0, 2)

    overall = round((firmitas + utilitas + venustas) / 3.0, 2)
    return {
        "root": str(root_dir),
        "src_py_count": len(src_py),
        "test_py_count": len(test_files),
        "rust_files_count": len(rs_files),
        "firmitas": firmitas,
        "utilitas": utilitas,
        "venustas": venustas,
        "overall_0_100": overall,
    }


def score_lencioni_signals(reviews: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Compute objective Lencioni-inspired collaboration & review health metrics."""
    if not reviews:
        return {
            "review_count": 0,
            "rubber_stamp_rate": 0.0,
            "reviewer_gini": 0.0,
            "silo_ratio": 0.0,
            "health_0_100": 100.0,
        }
    rubber_stamps = sum(
        1
        for r in reviews
        if int(r.get("comments", 0)) == 0 and float(r.get("latency_minutes", 60.0)) <= 2.0
    )
    rubber_rate = rubber_stamps / len(reviews)

    counts = Counter(str(r.get("reviewer", "unknown")) for r in reviews)
    vals = sorted(counts.values())
    n = len(vals)
    total = sum(vals)
    if n <= 1 or total == 0:
        gini = 0.0
    else:
        weighted = sum((2 * (idx + 1) - n - 1) * val for idx, val in enumerate(vals))
        gini = max(0.0, min(1.0, weighted / (n * total)))

    self_or_single = sum(1 for r in reviews if r.get("author") == r.get("reviewer"))
    silo_ratio = self_or_single / len(reviews)

    penalty = (rubber_rate * 40.0) + (gini * 35.0) + (silo_ratio * 25.0)
    health = round(max(0.0, min(100.0, 100.0 - penalty)), 2)
    return {
        "review_count": len(reviews),
        "rubber_stamp_rate": round(rubber_rate, 4),
        "reviewer_gini": round(gini, 4),
        "silo_ratio": round(silo_ratio, 4),
        "unique_reviewers": len(counts),
        "health_0_100": health,
    }


def _shannon_ratio(val: float) -> float:
    return 0.0 if math.isnan(val) else val
