"""Hypothesis property tests for toc-flow-profiler."""
from __future__ import annotations

from hypothesis import given
from hypothesis import strategies as st

from toc_flow_profiler import analyze_toc_flow, compute_bus_factor, detect_tectonic_faults


@given(
    st.lists(
        st.tuples(
            st.floats(min_value=0.0, max_value=100.0, allow_nan=False, allow_infinity=False),
            st.floats(min_value=0.0, max_value=100.0, allow_nan=False, allow_infinity=False),
            st.floats(min_value=0.1, max_value=20.0, allow_nan=False, allow_infinity=False),
        ),
        min_size=1,
        max_size=10,
    )
)
def test_flow_efficiency_bounds(samples: list[tuple[float, float, float]]) -> None:
    events = [
        {
            "commit_ts": 0.0,
            "review_start_ts": a * 3600.0,
            "approval_ts": (a + b) * 3600.0,
            "merge_ts": (a + b) * 3600.0,
            "deploy_ts": (a + b) * 3600.0,
            "active_coding_hours": c,
        }
        for a, b, c in samples
    ]
    res = analyze_toc_flow(events, backend="python")
    assert 0.0 <= res["flow_efficiency_pct"] <= 100.0


@given(st.integers(min_value=1, max_value=500))
def test_bus_factor_non_negative(lines: int) -> None:
    res = compute_bus_factor([{"path": "x.py", "author": "a", "lines": lines, "active": True}], backend="python")
    assert res["repo_bus_factor"] == 1
    assert 0.0 <= res["repo_hhi"] <= 1.0


@given(st.integers(min_value=1, max_value=5))
def test_tectonic_entropy_non_negative(n: int) -> None:
    commits = [[f"m{i}/f.py" for i in range(n)]]
    res = detect_tectonic_faults(commits, min_support=1, backend="python")
    assert res["shannon_entropy"] >= 0.0
