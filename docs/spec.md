# flowtoc Specification

## Scope
`flowtoc` profiles delivery workflow bottlenecks using Goldratt's Theory of Constraints, computes repository bus-factor and orphan-file risk, detects tectonic co-change coupling faults, and scores structural health (Vitruvius & Lencioni signals).

## Components
1. **TOC Flow Profiler (`flow_engine.py`, `rust_core`)**: Computes stage durations across commit, review, approval, merge, and deploy timestamps, identifying the primary constraint stage and Five Focusing Steps.
2. **Bus-Factor & Code-Orphan Detector (`flow_engine.py`, `rust_core`)**: Calculates file ownership concentration and flags files whose primary authors are inactive.
3. **Tectonic Co-Change Fault Analyzer (`flow_engine.py`, `rust_core`)**: Detects hidden coupling across directory boundaries in commit history.
4. **Repository Scanner (`repo_scanner.py`)**: Extracts git ownership and co-change telemetry from local repositories.

## Interfaces
- **CLI**: `flowtoc` (alias `toc-flow-profiler`) — `scan-repo`, `toc`, `bus-factor`, `tectonic`, `vitruvius`, `lencioni`, `verify-license`, `benchmark`, `mcp`.
- **MCP**: `flowtoc-mcp` (alias `toc-flow-profiler-mcp`, stdio JSON-RPC 2.0, `2026-07-28`).
