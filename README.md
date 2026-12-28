# flowtoc

![Version](https://img.shields.io/badge/version-1.0.1-blue.svg) [![CI](https://github.com/skupriienko/flowtoc/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/flowtoc/actions/workflows/ci.yml) ![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg) ![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg) ![Rust Core](https://img.shields.io/badge/rust-pure%20safe%20core-orange.svg)

Pinpoint delivery bottlenecks, single-author bus-factor silos, and co-change tectonic faults before releases stall — zero-dependency Python with a Pure Safe Rust acceleration core.

## The Problem

Engineering teams rarely stall because developers type too slowly; they stall in review queues, single-author knowledge silos, and invisible cross-module coupling that turns every small PR into a multi-team merge conflict. `flowtoc` scans local git repositories and workflow events to expose the exact constraint stage, orphaned files, and tectonic fault lines without external telemetry services.

## Installation

```bash
pip install "git+https://github.com/skupriienko/flowtoc.git"

# Optional Pure Safe Rust worker build (falls back to exact-parity pure Python automatically)
cargo build --manifest-path rust/Cargo.toml --release
```

## Quickstart

Run `flowtoc` locally via the CLI, Python API, or MCP server.

### CLI

```bash
flowtoc scan-repo --path .
flowtoc benchmark
```

Available CLI subcommands: `scan-repo`, `toc`, `bus-factor`, `tectonic`, `vitruvius`, `lencioni`, `verify-license`, `benchmark`, `mcp` (legacy alias `toc-flow-profiler` is also installed).

### Python API

```python
from flowtoc import analyze_toc_flow, compute_bus_factor

flow = analyze_toc_flow(
    [
        {
            "commit_ts": 0,
            "review_start_ts": 3600,
            "approval_ts": 18000,
            "merge_ts": 21600,
            "deploy_ts": 25200,
            "active_coding_hours": 2.0,
        }
    ]
)
print(flow["bottleneck_stage"])
```

See [examples/quickstart.py](examples/quickstart.py) for a full runnable example.

### MCP Server (Stdio JSON-RPC 2.0)

```json
{
  "mcpServers": {
    "flowtoc": {
      "command": "flowtoc-mcp",
      "args": []
    }
  }
}
```

## Technical Architecture & Specialist Reference

- **`flow_engine.py` & `rust_core/`**: Goldratt Theory-of-Constraints stage profiler, bus-factor & orphan-file calculator, tectonic co-change fault detector, and Vitruvius/Lencioni health scorers. Runs in Pure Safe Rust (`#![forbid(unsafe_code)]`) with exact pure-Python fallback parity.
- **`repo_scanner.py`**: Extracts commit ownership and co-change pairs directly from local git history.
- **`cli.py` & `mcp_server.py`**: 9-subcommand CLI and stdio JSON-RPC 2.0 MCP server (`2026-07-28`) with zero external network calls.

## Competitive Comparison Matrix

| Capability | `flowtoc` | `Apache DevLake` | `Google Four Keys` | `LinearB` | `Sleuth` |
| :--- | :--- | :---: | :---: | :---: | :---: |
| Goldratt ToC bottleneck stage | Built-in (`flow_engine.py`) | DORA focus | DORA only | Cycle time | Deploy focus |
| Bus-factor & orphan-file scan | Built-in (`repo_scanner.py`) | Partial | No | Partial | No |
| Co-change tectonic fault lines | Built-in | No | No | No | No |
| Vitruvius / Lencioni health | Built-in | No | No | No | No |
| Zero external telemetry / SaaS | 100% local | DB + Docker | GCP stack | Cloud SaaS | Cloud SaaS |
| CLI & MCP stdio (`2026-07-28`) | Built-in (9 cmds) | Web UI | Webhook | Web UI | Web UI |

## When NOT to Use

- Do not use `flowtoc` for individual developer performance evaluation; its metrics measure systemic flow constraints and bus-factor risk, not individual productivity.
- Do not run on shallow clones (`git clone --depth=1`) if you need accurate historical bus-factor and co-change coupling.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/

## License

Dual-licensed under **Apache-2.0** for open-source and **Community Seed** usage (`< 200` employees and `< $10M` annual revenue), and a commercial license for larger organizations. See [LICENSE](LICENSE) and [LICENSE-COMMERCIAL.md](LICENSE-COMMERCIAL.md) for details.
