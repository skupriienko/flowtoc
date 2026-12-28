# Architecture: flowtoc

This document specifies the internal architecture, Goldratt Theory-of-Constraints stage profiler, bus-factor and orphan-file calculator, tectonic co-change fault detector, Vitruvius/Lencioni health scorers, dual-plane Python/Rust core, MCP server (`flowtoc-mcp`), and AIAG-VDA FMEA for `flowtoc` (`v1.0.2`).

---

## 1. Architectural Overview

`flowtoc` is a **zero-runtime-dependency Python (`>=3.10`) and Pure Safe Rust git/flow profiler** (`dependencies = []` in `pyproject.toml`). It extracts commit ownership and co-change pairs directly from local git history (`repo_scanner.py`) and analyzes workflow timestamps (`flow_engine.py`) with zero external telemetry servers, databases, or SaaS API calls.

---

## 2. End-to-End Flow & Repo Profiling Pipeline

```text
  +----------------------------+     +----------------------------+
  | Local Git Repo /           | --> | repo_scanner.py            |
  | Workflow Event JSON        |     | (commit owners + co-change)|
  +----------------------------+     +----------------------------+
                                                  |
                                                  v
                                     +----------------------------+
                                     | flow_engine.py             |
                                     |  - Goldratt ToC bottleneck |
                                     |  - Bus-factor & orphans    |
                                     |  - Tectonic co-change      |
                                     |  - Vitruvius & Lencioni    |
                                     +----------------------------+
                                                  |
                          +-----------------------+-----------------------+
                          v                                               v
          +-------------------------------+               +-------------------------------+
          | Safe Rust Worker (rust/)      |               | rust_core/ (Pure-Python)      |
          | #![forbid(unsafe_code)]       |               | Exact Fallback Parity         |
          +-------------------------------+               +-------------------------------+
                          |                                               |
                          +-----------------------+-----------------------+
                                                  v
                                     +----------------------------+
                                     | cli.py (9 cmds) /          |
                                     | mcp_server.py (2026-07-28) |
                                     +----------------------------+
```

---

## 3. Core Module Responsibilities (`src/flowtoc/`)

| Module | Key Symbols / Responsibility |
| :--- | :--- |
| `src/flowtoc/flow_engine.py` | `analyze_toc_flow()`, `compute_bus_factor()` — Goldratt Theory-of-Constraints bottleneck stage profiler, bus-factor & orphan-file calculator, tectonic co-change fault detector, and Vitruvius/Lencioni health scorers. |
| `src/flowtoc/repo_scanner.py` | Extracts commit ownership, timestamps, and co-change file pairs directly from local git history. |
| `src/flowtoc/models.py` | Typed domain models for flow events, bottleneck reports, and repository health metrics. |
| `src/flowtoc/cli.py` | `flowtoc` CLI entrypoint (alias `toc-flow-profiler`) supporting `scan-repo`, `toc`, `bus-factor`, `tectonic`, `vitruvius`, `lencioni`, `verify-license`, `benchmark`, and `mcp`. |
| `src/flowtoc/mcp_server.py` | `flowtoc-mcp` Stdio JSON-RPC 2.0 server (`2026-07-28`, alias `toc-flow-profiler-mcp`) with zero external network calls. |
| `src/flowtoc/license_guard.py` | Open-core / commercial license verification (`Apache-2.0` / `LICENSE-COMMERCIAL.md`). |
| `src/flowtoc/rust_core/` | Bridge to the Pure Safe Rust worker (`#![forbid(unsafe_code)]`) with exact pure-Python fallback parity. |

---

## 4. Analytical & Ethical Invariants

1. **Systemic Flow, Not Individual Surveillance:** Metrics diagnose queue bottlenecks, bus-factor risk, and module coupling—never individual developer productivity rankings.
2. **100% Local Zero-Egress:** All git history scanning and event analysis stay on the local workstation or CI runner.
3. **Dual-Plane Parity:** Pure Safe Rust worker and pure-Python fallback produce matching bottleneck stages and scores on shared fixtures.
4. **Shallow-Clone Awareness:** Full git history is recommended for accurate bus-factor and co-change coupling calculations.

---

## 5. AIAG-VDA Failure Mode & Effects Analysis (FMEA)

| Failure Mode | Potential Effect | Root Cause | Severity | Mitigation | Verification |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Shallow clone (`--depth=1`) | Distorted bus-factor | Missing git history | Medium | Document full-clone requirement | Scanner unit tests |
| Invisible review queue | Slow release lead time | Unmeasured wait stages | High | Goldratt ToC `bottleneck_stage` | Flow fixture tests |
| Single-author silo | Orphaned critical file | Bus-factor = 1 | High | `compute_bus_factor()` alert | Ownership tests |
| Hidden co-change coupling | Cross-team merge storms | Unmapped tectonic pairs | Medium | Tectonic fault detector | Co-change tests |
| Rust/Python parity drift | Divergent metric output | Single-plane edit | High | Shared fixture suite | CI parity gate |
| Missing Rust worker | Slightly higher latency | Release crate unbuilt | Low | Automatic Python fallback | Benchmark test |

---

## 6. Exit Codes & Integration

| Exit Code | Meaning | Action |
| :--- | :--- | :--- |
| `0` | Scan or flow analysis completed cleanly | Consume JSON report |
| `1` | Repository scan error or invalid event payload | Inspect diagnostics JSON |
| `2` | Invalid CLI flag or missing path | Run `flowtoc --help` |

---

## 7. Related Documentation

- [README](../README.md) — overview, quickstart, CLI/API/MCP, and competitive matrix
- [Quickstart Example](../examples/quickstart.py) — runnable end-to-end script
- [Competitive Research](COMPETITIVE_RESEARCH.md) — comparison vs Apache DevLake, Google Four Keys, LinearB, and Sleuth

## 8. Operational Constraints

- Do not use for individual developer performance evaluation.
- Do not run on shallow clones (`git clone --depth=1`) when computing historical bus-factor or co-change coupling.
- Dual-licensed: Apache-2.0 (`LICENSE`, `NOTICE`) + commercial license (`LICENSE-COMMERCIAL.md`).

## 9. Verification Summary

- Run `pytest -W error` and `mypy src/flowtoc` to verify flow profiling, bus-factor math, and strict typing.
- Run `flowtoc scan-repo --path .` and `flowtoc benchmark` as quick smoke checks.
- Legacy CLI aliases `toc-flow-profiler` and `toc-flow-profiler-mcp` remain supported.
- Zero external telemetry or database services required during repository profiling.
- Refer to `examples/quickstart.py` for runnable Python API usage.
