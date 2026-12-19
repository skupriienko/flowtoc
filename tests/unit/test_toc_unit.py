"""Unit tests for flowtoc."""

from __future__ import annotations

from pathlib import Path

from flowtoc import (
    analyze_toc_flow,
    compute_bus_factor,
    detect_tectonic_faults,
    issue_offline_token,
    ping_raw,
    scan_repository,
    score_lencioni_signals,
    score_vitruvius_health,
    using_rust_backend,
    verify_license_token,
)


def test_rust_backend_and_parity() -> None:
    assert using_rust_backend()
    assert ping_raw(backend="rust")["forbid_unsafe"] is True

    events = [
        {
            "commit_ts": 0,
            "review_start_ts": 3600,
            "approval_ts": 18000,
            "merge_ts": 21600,
            "deploy_ts": 25200,
            "active_coding_hours": 2.0,
        }
    ]
    r_res = analyze_toc_flow(events, backend="rust")
    p_res = analyze_toc_flow(events, backend="python")
    assert r_res == p_res
    assert r_res["bottleneck_stage"] == "review_wait"
    assert len(r_res["focusing_steps"]) == 5


def test_bus_factor_and_tectonic_parity() -> None:
    records = [
        {"path": "core/a.py", "author": "alice", "lines": 80, "active": False},
        {"path": "core/a.py", "author": "bob", "lines": 20, "active": True},
        {"path": "api/b.py", "author": "bob", "lines": 50, "active": True},
        {"path": "api/b.py", "author": "carol", "lines": 50, "active": True},
    ]
    assert compute_bus_factor(records, backend="rust") == compute_bus_factor(
        records, backend="python"
    )
    bf = compute_bus_factor(records, backend="rust")
    assert bf["orphan_count"] == 1
    assert bf["code_orphans"][0]["path"] == "core/a.py"

    commits = [["a/x.py", "b/y.py"], ["a/x.py", "b/y.py"], ["c/z.py"]]
    assert detect_tectonic_faults(commits, backend="rust") == detect_tectonic_faults(
        commits, backend="python"
    )
    tf = detect_tectonic_faults(commits, backend="rust")
    assert tf["fault_count"] == 1
    assert tf["faults"][0]["cross_module"] is True


def test_vitruvius_lencioni_and_license() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    vit = score_vitruvius_health(repo_root)
    assert vit["overall_0_100"] > 50.0
    scan = scan_repository(repo_root)
    assert scan["vitruvius"]["src_py_count"] >= 5

    len_res = score_lencioni_signals(
        [
            {
                "pr_id": "1",
                "author": "alice",
                "reviewer": "bob",
                "comments": 3,
                "latency_minutes": 30,
            },
            {
                "pr_id": "2",
                "author": "bob",
                "reviewer": "alice",
                "comments": 2,
                "latency_minutes": 25,
            },
        ]
    )
    assert len_res["health_0_100"] == 100.0

    tok = issue_offline_token("acme", "team")
    assert verify_license_token(tok)["valid"] is True
    assert verify_license_token("toc_offline_acme_team_bad")["valid"] is False
