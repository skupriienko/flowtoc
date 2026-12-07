"""Fuzz tests for toc-flow-profiler."""
from __future__ import annotations

import io

from toc_flow_profiler import analyze_toc_flow, compute_bus_factor, detect_tectonic_faults
from toc_flow_profiler.mcp_server import MAX_STDIN_LINE_BYTES, run_stdio_server


def test_fuzz_empty_and_malformed_inputs() -> None:
    assert analyze_toc_flow([])["event_count"] == 0
    assert compute_bus_factor([])["file_count"] == 0
    assert detect_tectonic_faults([])["fault_count"] == 0
    assert compute_bus_factor([{"path": "", "author": "", "lines": -5}])["total_lines"] == 0.0


def test_fuzz_mcp_4mib_guard_and_bad_json() -> None:
    oversized = "x" * (MAX_STDIN_LINE_BYTES + 10) + "\n"
    stdin = io.StringIO(oversized + "{bad json\n")
    stdout = io.StringIO()
    run_stdio_server(stdin, stdout)
    lines = stdout.getvalue().strip().splitlines()
    assert len(lines) == 2
    assert "4 MiB" in lines[0]
    assert "-32700" in lines[1]
