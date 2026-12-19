"""Command-line interface for flowtoc (9 subcommands)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .flow_engine import (
    analyze_toc_flow,
    compute_bus_factor,
    detect_tectonic_faults,
    score_lencioni_signals,
    score_vitruvius_health,
)
from .license_guard import verify_license_token
from .repo_scanner import scan_repository
from .rust_core import benchmark_backends


def _read_json_input(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _emit(data: Any, *, as_json: bool = True) -> None:
    if as_json:
        print(json.dumps(data, indent=2))
    else:
        for k, v in data.items():
            print(f"{k}: {v}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="flowtoc", description="Goldratt TOC & Vitruvius engineering flow profiler."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_scan = sub.add_parser("scan-repo", help="Scan a local git repository")
    p_scan.add_argument("path", type=Path, default=Path("."), nargs="?")
    p_scan.add_argument("--max-commits", type=int, default=200)
    p_scan.add_argument("--json", action="store_true")

    p_toc = sub.add_parser("toc", help="Analyze TOC wait-state muda from events JSON")
    p_toc.add_argument("input_json", type=Path)
    p_toc.add_argument("--json", action="store_true")

    p_bus = sub.add_parser(
        "bus-factor", help="Compute Bus Factor & Code Orphans from ownership JSON"
    )
    p_bus.add_argument("input_json", type=Path)
    p_bus.add_argument("--orphan-threshold", type=float, default=0.70)
    p_bus.add_argument("--json", action="store_true")

    p_tec = sub.add_parser("tectonic", help="Detect cross-module tectonic co-change faults")
    p_tec.add_argument("input_json", type=Path)
    p_tec.add_argument("--min-support", type=int, default=2)
    p_tec.add_argument("--min-jaccard", type=float, default=0.30)
    p_tec.add_argument("--json", action="store_true")

    p_vit = sub.add_parser("vitruvius", help="Score Vitruvius triad over Python/Rust files")
    p_vit.add_argument("path", type=Path, default=Path("."), nargs="?")
    p_vit.add_argument("--json", action="store_true")

    p_len = sub.add_parser("lencioni", help="Score Lencioni review collaboration signals")
    p_len.add_argument("input_json", type=Path)
    p_len.add_argument("--json", action="store_true")

    p_lic = sub.add_parser(
        "verify-license", help="Verify Community Seed or Commercial license token"
    )
    p_lic.add_argument("--token", default=None)
    p_lic.add_argument("--json", action="store_true")

    p_bench = sub.add_parser("benchmark", help="Benchmark Python fallback vs Pure Safe Rust worker")
    p_bench.add_argument("--iterations", type=int, default=200)
    p_bench.add_argument("--json", action="store_true")

    sub.add_parser("mcp", help="Run stdio JSON-RPC 2.0 MCP server (2026-07-28)")

    args = parser.parse_args(argv)
    if args.command == "scan-repo":
        _emit(scan_repository(args.path, max_commits=args.max_commits), as_json=True)
        return 0
    if args.command == "toc":
        payload = _read_json_input(args.input_json)
        events = payload["events"] if isinstance(payload, dict) else payload
        _emit(analyze_toc_flow(events), as_json=True)
        return 0
    if args.command == "bus-factor":
        payload = _read_json_input(args.input_json)
        records = payload["records"] if isinstance(payload, dict) else payload
        _emit(compute_bus_factor(records, orphan_threshold=args.orphan_threshold), as_json=True)
        return 0
    if args.command == "tectonic":
        payload = _read_json_input(args.input_json)
        commits = payload["commits"] if isinstance(payload, dict) else payload
        _emit(
            detect_tectonic_faults(
                commits, min_support=args.min_support, min_jaccard=args.min_jaccard
            ),
            as_json=True,
        )
        return 0
    if args.command == "vitruvius":
        _emit(score_vitruvius_health(args.path), as_json=True)
        return 0
    if args.command == "lencioni":
        payload = _read_json_input(args.input_json)
        reviews = payload["reviews"] if isinstance(payload, dict) else payload
        _emit(score_lencioni_signals(reviews), as_json=True)
        return 0
    if args.command == "verify-license":
        _emit(verify_license_token(args.token), as_json=True)
        return 0
    if args.command == "benchmark":
        _emit(benchmark_backends(args.iterations), as_json=True)
        return 0
    if args.command == "mcp":
        from .mcp_server import run_stdio_server

        run_stdio_server()
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
