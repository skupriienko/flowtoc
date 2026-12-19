"""Deterministic mutation tests for flowtoc."""

from __future__ import annotations

from flowtoc import analyze_toc_flow, compute_bus_factor, score_lencioni_signals


def test_mutation_bottleneck_flips_stage() -> None:
    base = [
        {
            "commit_ts": 0,
            "review_start_ts": 3600,
            "approval_ts": 7200,
            "merge_ts": 7200,
            "deploy_ts": 7200,
            "active_coding_hours": 1.0,
        }
    ]
    mutated = [
        {
            "commit_ts": 0,
            "review_start_ts": 3600,
            "approval_ts": 7200,
            "merge_ts": 72000,
            "deploy_ts": 72000,
            "active_coding_hours": 1.0,
        }
    ]
    assert (
        analyze_toc_flow(base)["bottleneck_stage"] != analyze_toc_flow(mutated)["bottleneck_stage"]
    )


def test_mutation_active_flag_flips_orphan_count() -> None:
    active_rec = [{"path": "a.py", "author": "x", "lines": 100, "active": True}]
    inactive_rec = [{"path": "a.py", "author": "x", "lines": 100, "active": False}]
    assert compute_bus_factor(active_rec)["orphan_count"] == 0
    assert compute_bus_factor(inactive_rec)["orphan_count"] == 1


def test_mutation_rubber_stamp_drops_lencioni_health() -> None:
    good = score_lencioni_signals(
        [{"pr_id": "1", "author": "a", "reviewer": "b", "comments": 2, "latency_minutes": 15}]
    )
    bad = score_lencioni_signals(
        [{"pr_id": "1", "author": "a", "reviewer": "b", "comments": 0, "latency_minutes": 0.5}]
    )
    assert bad["health_0_100"] < good["health_0_100"]
