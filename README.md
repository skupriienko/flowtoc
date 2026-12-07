# toc-flow-profiler

> **Goldratt Theory-of-Constraints (TOC) Engineering Flow Profiler, Bus-Factor & Code-Orphan Detector, Tectonic Co-Change Analyzer, and Vitruvius/Lencioni Repository Health Scorer.**

- **Version:** `1.0.0` · **License:** `Apache-2.0` + [`LICENSE-COMMERCIAL.md`](LICENSE-COMMERCIAL.md) (Community Seed Free `<200` employees; `$149/mo` Team/Enterprise)
- **Runtime Dependencies:** `0` (`Python >=3.10` stdlib + `#![forbid(unsafe_code)]` Pure Safe Rust worker `toc-flow-worker`)
- **MCP Protocol:** `2026-07-28` (`toc-flow-profiler-mcp`, 8 tools, 4 MiB stdin guard)

## Quickstart

```bash
pip install -e .
toc-flow-profiler scan-repo .
toc-flow-profiler benchmark --iterations 200
```

## CLI Subcommands (9)

- `scan-repo <path>` — Full repository Vitruvius, Bus Factor, and Tectonic scan
- `toc <events.json>` — Pipeline wait-state *muda* and 5 Focusing Steps
- `bus-factor <records.json>` — Bus factor, HHI concentration, and Code Orphans
- `tectonic <commits.json>` — Cross-module co-change fault lines and Shannon entropy
- `vitruvius <path>` — Firmitas / Utilitas / Venustas structural triad
- `lencioni <reviews.json>` — Rubber-stamp rate, reviewer Gini, and silo ratio
- `verify-license` — Community Seed or HMAC-SHA256 commercial token check
- `benchmark` — Python fallback vs Pure Safe Rust worker latency comparison
- `mcp` — Stdio JSON-RPC 2.0 MCP server (`2026-07-28`)
