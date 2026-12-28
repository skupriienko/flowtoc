# Competitive Research: flowtoc

**Document Type:** Engineering Flow Metrics, DORA & Theory of Constraints Ecosystem Analysis  
**Target System:** `flowtoc` — zero-dependency Python (`>=3.10`) + Pure Safe Rust profiler for Goldratt Theory-of-Constraints bottlenecks, single-author bus-factor silos, co-change tectonic faults, and Vitruvius/Lencioni health scores.

---

## 1. Executive Summary

Engineering analytics platforms—**Apache DevLake**, **Google Four Keys**, **LinearB**, and **Sleuth**—excel at ingesting Jira/GitHub/CI webhooks into centralized dashboards to track DORA metrics (Deployment Frequency, Lead Time, Change Failure Rate, MTTR). However, they require databases, Docker/cloud stacks, or SaaS credentials and rarely surface **local git co-change tectonic faults**, **bus-factor orphan files**, or **Goldratt ToC bottleneck stages** inside a single zero-dependency CLI.

`flowtoc` fills the **100% local, zero-egress, developer/architect diagnostic** wedge: scanning git repositories directly with zero external telemetry services and exposing 9 CLI subcommands plus a Stdio MCP server (`2026-07-28`).

---

## 2. Key Research Findings

1. **DORA metrics / Four Keys are the standard framework for delivery performance.** Developed by Dr. Nicole Forsgren, Jez Humble, and Gene Kim, they balance velocity (Deployment Frequency, Lead Time) against stability (Change Failure Rate, MTTR).
   - Source: https://dora.dev/
2. **Apache DevLake is the leading open-source engineering data platform.** An Apache top-level project, it integrates GitHub, Jira, GitLab, and Jenkins into SQL-backed dashboards for DORA metrics and throughput analysis, requiring database/Docker infrastructure.
   - Source: https://devlake.apache.org/
3. **Google Cloud's Four Keys reference implementation automates DORA via webhooks.** It demonstrates event-driven metric collection across GitHub/GitLab and CI/CD pipelines on GCP.
   - Source: https://github.com/dora-team/fourkeys
4. **LinearB and Sleuth represent the commercial Engineering Intelligence tier.** Both correlate git branches/PRs with issue trackers and deployments to measure cycle time and DORA metrics in cloud SaaS dashboards.
   - Sources: https://linearb.io/ , https://www.sleuth.io/
5. **Little's Law (`WIP = Throughput × Cycle Time`) connects queue length to lead time.** Reducing concurrent Work in Progress directly cuts cycle time—complementing Goldratt's Theory of Constraints focus on elevating the single bottleneck stage (`analyze_toc_flow`).
   - Source: https://en.wikipedia.org/wiki/Little%27s_law
6. **Eliyahu Goldratt's Theory of Constraints warns against local non-bottleneck optimization.** Improving coding speed yields zero system throughput gain when review queues or approvals dominate total flow time.
   - Source: https://en.wikipedia.org/wiki/Theory_of_constraints

---

## 3. Competitor Profiles

### 3.1 Apache DevLake (`apache/incubator-devlake`)

- **Architecture:** Open-source data lake / ETL platform ingesting VCS, issue-tracker, and CI/CD data into MySQL/PostgreSQL with Grafana dashboards.
- **Strengths:** Multi-tool integration (GitHub, Jira, GitLab, Jenkins), rich DORA dashboards, and Apache governance.
- **Gaps vs `flowtoc`:** Requires Docker/DB infrastructure; does not run as a zero-dep local CLI or surface tectonic co-change faults and Vitruvius/Lencioni scores.
- **Source:** https://devlake.apache.org/

### 3.2 Google Four Keys (`dora-team/fourkeys`)

- **Architecture:** Event-driven webhook ingestion pipeline deploying to GCP Cloud Run / BigQuery to compute DORA metrics.
- **Strengths:** Clean reference implementation of the four canonical DORA metrics.
- **Gaps vs `flowtoc`:** GCP-coupled; no local git bus-factor scan, co-change fault detector, or Stdio MCP server.
- **Source:** https://github.com/dora-team/fourkeys

### 3.3 LinearB (`linearb.io`)

- **Architecture:** Commercial cloud SaaS Engineering Intelligence platform correlating git PRs, Jira boards, and workflow automations.
- **Strengths:** Automated cycle-time breakdowns, PR workflow alerts, and executive delivery dashboards.
- **Gaps vs `flowtoc`:** Cloud SaaS with external data access; no zero-egress local CLI/MCP or Pure Safe Rust worker.
- **Source:** https://linearb.io/

### 3.4 Sleuth (`sleuth.io`)

- **Architecture:** Commercial developer-centric DORA and deployment tracking platform.
- **Strengths:** Deep deployment-pipeline integration for Deployment Frequency, CFR, Lead Time, and MTTR.
- **Gaps vs `flowtoc`:** Cloud SaaS focused on deploy events rather than local git ownership silos or co-change coupling.
- **Source:** https://www.sleuth.io/

---

## 4. Multi-Dimensional Comparison Matrix

| Dimension | `flowtoc` | `Apache DevLake` | `Google Four Keys` | `LinearB` | `Sleuth` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Goldratt ToC bottleneck stage** | Built-in | DORA focus | DORA only | Cycle time | Deploy focus |
| **Bus-factor & orphan-file scan** | Built-in | Partial | No | Partial | No |
| **Co-change tectonic fault lines** | Built-in | No | No | No | No |
| **Vitruvius / Lencioni health** | Built-in | No | No | No | No |
| **Multi-repo Jira/CI webhooks** | No | Built-in | Built-in | Built-in | Built-in |
| **100% local zero-egress** | Yes | Self-hosted DB | GCP cloud | No (SaaS) | No (SaaS) |
| **Stdio MCP server (`2026-07-28`)** | Built-in | No | No | No | No |
| **Safe Rust acceleration core** | Yes | No | No | No | No |
| **Runtime dependencies** | `0` (stdlib) | Docker + DB | GCP stack | SaaS | SaaS |

---

## 5. When Competitors Are Strictly Superior

- Choose **Apache DevLake** when aggregating DORA metrics across dozens of repositories, Jira boards, and CI/CD systems into self-hosted Grafana dashboards.
- Choose **Google Four Keys** when deploying a webhook-driven DORA reference pipeline on Google Cloud Platform.
- Choose **LinearB** or **Sleuth** when seeking turnkey hosted dashboards, Slack alerts, and executive reporting without local CLI tooling.

---

## 6. Hybrid Engineering-Health Workflow

1. Run **`flowtoc`** locally on key repositories (`scan-repo`, `toc`, `bus-factor`, `tectonic`) to uncover review queues, single-author silos, and coupled modules immediately.
2. Track longitudinal org-wide DORA trends in **Apache DevLake**, **LinearB**, or **Sleuth**.
3. Use `flowtoc` metrics strictly for systemic process improvement—never individual developer performance scoring.

---

## 7. Verification & Benchmark Posture

`flowtoc` publishes no fabricated competitor benchmarks. Local tests verify Goldratt ToC bottleneck identification, bus-factor calculations, tectonic co-change detection, and Safe Rust parity with pure-Python fallback.

---

## 8. Verified Primary Sources

- https://dora.dev/
- https://devlake.apache.org/
- https://github.com/dora-team/fourkeys
- https://linearb.io/
- https://www.sleuth.io/
- https://en.wikipedia.org/wiki/Little%27s_law
- https://en.wikipedia.org/wiki/Theory_of_constraints

---

## 9. Maintenance & Re-Evaluation Triggers

- Re-evaluate `flow_engine.py` stage defaults when teams adopt new SDLC gates (e.g., automated AI review stages).
- Keep explicit ethical scope notes against individual surveillance or shallow-clone misuse.

---

## 10. Quick Subcommand Reference

| Subcommand | Purpose |
| :--- | :--- |
| `flowtoc scan-repo --path .` | Full local git scan (ownership + co-change) |
| `flowtoc toc` | Goldratt Theory-of-Constraints bottleneck stage |
| `flowtoc bus-factor` | Single-author silos & orphan files |
| `flowtoc tectonic` | High-frequency co-change fault lines |
| `flowtoc benchmark` | Pure Safe Rust vs pure-Python parity/speed |
