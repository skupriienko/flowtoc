"""Zero-dependency Stdio JSON-RPC 2.0 MCP Server (protocolVersion 2026-07-28) for flowtoc."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, TextIO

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

SERVER_NAME = "flowtoc-mcp"
SERVER_VERSION = "1.0.0"
PROTOCOL_VERSION = "2026-07-28"
MAX_STDIN_LINE_BYTES = 4_194_304

TOOLS: list[dict[str, Any]] = [
    {
        "name": "toc_scan_repository",
        "description": "Scan a local git repository for Vitruvius, bus factor, and tectonic faults.",
        "inputSchema": {
            "type": "object",
            "properties": {"path": {"type": "string"}, "max_commits": {"type": "integer"}},
        },
    },
    {
        "name": "toc_analyze_flow",
        "description": "Identify Goldratt TOC bottleneck stage and Flow Efficiency from workflow timestamps.",
        "inputSchema": {
            "type": "object",
            "required": ["events"],
            "properties": {"events": {"type": "array"}},
        },
    },
    {
        "name": "toc_bus_factor",
        "description": "Compute bus factor, HHI concentration, and inactive Code Orphans.",
        "inputSchema": {
            "type": "object",
            "required": ["records"],
            "properties": {"records": {"type": "array"}, "orphan_threshold": {"type": "number"}},
        },
    },
    {
        "name": "toc_tectonic_faults",
        "description": "Detect cross-module co-change tectonic fault lines and Shannon entropy.",
        "inputSchema": {
            "type": "object",
            "required": ["commits"],
            "properties": {
                "commits": {"type": "array"},
                "min_support": {"type": "integer"},
                "min_jaccard": {"type": "number"},
            },
        },
    },
    {
        "name": "toc_vitruvius_health",
        "description": "Score Vitruvian Firmitas/Utilitas/Venustas structural health.",
        "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}}},
    },
    {
        "name": "toc_lencioni_signals",
        "description": "Score review collaboration health (rubber-stamps, reviewer Gini, silos).",
        "inputSchema": {
            "type": "object",
            "required": ["reviews"],
            "properties": {"reviews": {"type": "array"}},
        },
    },
    {
        "name": "toc_verify_license",
        "description": "Verify Community Seed or commercial license token.",
        "inputSchema": {"type": "object", "properties": {"token": {"type": "string"}}},
    },
    {
        "name": "toc_benchmark",
        "description": "Benchmark Python fallback vs Pure Safe Rust worker.",
        "inputSchema": {"type": "object", "properties": {"iterations": {"type": "integer"}}},
    },
]


def _call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "toc_scan_repository":
        return scan_repository(
            Path(str(args.get("path", "."))), max_commits=int(args.get("max_commits", 200))
        )
    if name == "toc_analyze_flow":
        return analyze_toc_flow(args["events"])
    if name == "toc_bus_factor":
        return compute_bus_factor(
            args["records"], orphan_threshold=float(args.get("orphan_threshold", 0.70))
        )
    if name == "toc_tectonic_faults":
        return detect_tectonic_faults(
            args["commits"],
            min_support=int(args.get("min_support", 2)),
            min_jaccard=float(args.get("min_jaccard", 0.30)),
        )
    if name == "toc_vitruvius_health":
        return score_vitruvius_health(Path(str(args.get("path", "."))))
    if name == "toc_lencioni_signals":
        return score_lencioni_signals(args["reviews"])
    if name == "toc_verify_license":
        return verify_license_token(args.get("token"))
    if name == "toc_benchmark":
        return benchmark_backends(int(args.get("iterations", 200)))
    raise KeyError(f"Unknown tool {name!r}")


def handle_rpc_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method")
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = req.get("params") or {}
        try:
            payload = _call_tool(str(params.get("name", "")), dict(params.get("arguments") or {}))
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload)}],
                    "isError": False,
                },
            }
        except (KeyError, TypeError, ValueError, OSError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"error": str(exc)})}],
                    "isError": True,
                },
            }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def run_stdio_server(stdin: TextIO | None = None, stdout: TextIO | None = None) -> None:
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    for line in in_stream:
        if len(line.encode("utf-8")) > MAX_STDIN_LINE_BYTES:
            resp: dict[str, Any] | None = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32600, "message": "Request line exceeds 4 MiB guard"},
            }
        else:
            raw = line.strip()
            if not raw:
                continue
            try:
                req = json.loads(raw)
                resp = handle_rpc_request(req)
            except json.JSONDecodeError as exc:
                resp = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": str(exc)},
                }
        if resp is not None:
            out_stream.write(json.dumps(resp) + "\n")
            out_stream.flush()


def main() -> None:
    run_stdio_server()


if __name__ == "__main__":
    main()
