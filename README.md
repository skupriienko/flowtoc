# toc-flow-profiler

[![CI](https://github.com/skupriienko/toc-flow-profiler/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/toc-flow-profiler/actions/workflows/ci.yml) ![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg) ![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg) ![Rust Core](https://img.shields.io/badge/rust-pure%20safe%20core-orange.svg)

Zero-dependency Theory-of-Constraints bottleneck profiler, bus-factor calculator, tectonic fault detector, and architecture health analyzer with Pure Safe Rust core.

## Why It Exists & Architecture

Software delivery slows down at hidden constraint stages, single-author knowledge silos, and coupled fault lines. `toc-flow-profiler` scans repositories and flow telemetry to pinpoint Theory-of-Constraints bottlenecks, compute bus-factor risk, detect tectonic coupling faults, and score structural health with a Pure Safe Rust core.

### Module Layout

- `profiler.py` — Repository scanner, ToC flow analyzer, bus-factor calculator, and tectonic fault detector.
- `rust_core/` — Pure Safe Rust stdio worker with pure-Python fallback parity.
- `cli.py` & `mcp_server.py` — 9-subcommand CLI and stdio JSON-RPC 2.0 MCP server.
- `license_guard.py` — Commercial license token verification.

## Installation

```bash
pip install "git+https://github.com/skupriienko/toc-flow-profiler.git"
```

Optional Pure Safe Rust worker build (falls back to exact-parity pure Python automatically if not built):

```bash
cargo build --manifest-path rust/Cargo.toml --release
```

## Quickstart

### CLI

```bash
toc-flow-profiler scan-repo --path .
toc-flow-profiler toc --input stages.json
toc-flow-profiler benchmark
```

Available CLI subcommands: `scan-repo`, `toc`, `bus-factor`, `tectonic`, `vitruvius`, `lencioni`, `verify-license`, `benchmark`, `mcp`.

### Python API

```python
from toc_flow_profiler.profiler import analyze_toc_flow, calculate_bus_factor

print(analyze_toc_flow([{"stage": "review", "wip": 14, "throughput": 2}]))
print(calculate_bus_factor({"core.py": ["alice"]}))
```

### MCP Server (Stdio JSON-RPC 2.0)

```json
{
  "mcpServers": {
    "toc-flow-profiler": {
      "command": "toc-flow-profiler-mcp",
      "args": []
    }
  }
}
```

Exposed MCP tools: `toc_scan_repository`, `toc_analyze_flow`, `toc_bus_factor`, `toc_tectonic_faults`, `toc_vitruvius_health`, `toc_lencioni_signals`, `toc_verify_license`, `toc_benchmark`.

All MCP tools communicate over newline-delimited JSON-RPC 2.0 on `stdio` with deterministic outputs and zero external network calls.

## Development & Verification

```bash
pytest -q
cargo test --manifest-path rust/Cargo.toml -q
```

See [SECURITY.md](SECURITY.md) for vulnerability reporting.

## License

Dual-licensed under **Apache-2.0** for open-source and **Community Seed** usage (`< 200` employees and `< $10M` annual revenue), and a commercial license for larger organizations. See [LICENSE](LICENSE) and [LICENSE-COMMERCIAL.md](LICENSE-COMMERCIAL.md) for details.
