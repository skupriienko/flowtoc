"""Runnable quickstart for flowtoc."""

from __future__ import annotations

from flowtoc import analyze_toc_flow, compute_bus_factor


def main() -> None:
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
    flow = analyze_toc_flow(events)
    print("Bottleneck stage:", flow["bottleneck_stage"])

    records = [
        {"path": "core/a.py", "author": "alice", "lines": 80, "active": False},
        {"path": "core/a.py", "author": "bob", "lines": 20, "active": True},
        {"path": "api/b.py", "author": "bob", "lines": 50, "active": True},
        {"path": "api/b.py", "author": "carol", "lines": 50, "active": True},
    ]
    bf = compute_bus_factor(records)
    print("Orphan count:", bf["orphan_count"])


if __name__ == "__main__":
    main()
