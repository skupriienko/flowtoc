"""Pure-Python fallback implementation matching Pure Safe Rust worker parity."""

from __future__ import annotations

import math
from collections import defaultdict
from collections.abc import Mapping, Sequence
from typing import Any


def _round4(value: float) -> float:
    scale = 10_000.0
    rounded = math.floor(abs(value) * scale + 0.5) / scale
    if rounded == 0.0:
        return 0.0
    return -rounded if value < 0.0 else rounded


def _percentile(sorted_vals: list[float], p: float) -> float:
    if not sorted_vals:
        return 0.0
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    idx = min(max(p, 0.0), 1.0) * (len(sorted_vals) - 1)
    lo = math.floor(idx)
    hi = math.ceil(idx)
    frac = idx - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def ping() -> dict[str, Any]:
    return {"worker": "toc-flow-python-fallback", "version": "1.0.0", "forbid_unsafe": True}


def analyze_toc_flow(events: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    if not events:
        return {
            "event_count": 0,
            "bottleneck_stage": "none",
            "flow_efficiency_pct": 100.0,
            "total_wait_hours": 0.0,
            "total_active_hours": 0.0,
            "stages": {},
            "focusing_steps": [],
        }

    pickup_waits: list[float] = []
    review_waits: list[float] = []
    merge_waits: list[float] = []
    deploy_waits: list[float] = []
    total_active = 0.0

    for ev in events:
        commit_ts = float(ev.get("commit_ts", 0.0))
        review_start_ts = float(ev.get("review_start_ts", commit_ts))
        approval_ts = float(ev.get("approval_ts", review_start_ts))
        merge_ts = float(ev.get("merge_ts", approval_ts))
        deploy_ts = float(ev.get("deploy_ts", merge_ts))
        active_hrs = max(0.0, float(ev.get("active_coding_hours", 1.0)))

        pickup_waits.append(max(0.0, (review_start_ts - commit_ts) / 3600.0))
        review_waits.append(max(0.0, (approval_ts - review_start_ts) / 3600.0))
        merge_waits.append(max(0.0, (merge_ts - approval_ts) / 3600.0))
        deploy_waits.append(max(0.0, (deploy_ts - merge_ts) / 3600.0))
        total_active += active_hrs

    stages: dict[str, Any] = {}
    total_wait = 0.0
    bottleneck_stage = "pickup_wait"
    bottleneck_total = -1.0

    for name, vec in (
        ("pickup_wait", pickup_waits),
        ("review_wait", review_waits),
        ("merge_wait", merge_waits),
        ("deploy_wait", deploy_waits),
    ):
        vec.sort()
        total = sum(vec)
        mean = total / len(vec)
        total_wait += total
        if total > bottleneck_total:
            bottleneck_total = total
            bottleneck_stage = name
        stages[name] = {
            "total_hours": _round4(total),
            "mean_hours": _round4(mean),
            "p50_hours": _round4(_percentile(vec, 0.50)),
            "p90_hours": _round4(_percentile(vec, 0.90)),
        }

    total_lead = total_active + total_wait
    flow_eff = (total_active / total_lead) * 100.0 if total_lead > 0.0 else 100.0
    steps = [
        f"1. IDENTIFY constraint: '{bottleneck_stage}' accounts for {_round4(max(0.0, bottleneck_total)):.2f}h wait muda.",
        f"2. EXPLOIT constraint: cap WIP and assign dedicated SLA for '{bottleneck_stage}'.",
        "3. SUBORDINATE non-constraints: throttle upstream PR batch size to match constraint throughput.",
        f"4. ELEVATE constraint: automate checks or expand reviewer pool on '{bottleneck_stage}'.",
        "5. REPEAT: re-profile git/PR timeline after intervention to detect the next bottleneck.",
    ]
    return {
        "event_count": len(events),
        "bottleneck_stage": bottleneck_stage,
        "flow_efficiency_pct": _round4(flow_eff),
        "total_wait_hours": _round4(total_wait),
        "total_active_hours": _round4(total_active),
        "stages": stages,
        "focusing_steps": steps,
    }


def compute_bus_factor(
    records: Sequence[Mapping[str, Any]],
    *,
    orphan_threshold: float = 0.70,
) -> dict[str, Any]:
    by_file: dict[str, dict[str, list[Any]]] = defaultdict(dict)
    by_author_active: dict[str, float] = defaultdict(float)
    total_lines = 0.0

    for rec in records:
        path = str(rec.get("path", "")).strip()
        author = str(rec.get("author", "unknown")).strip() or "unknown"
        lines = max(0.0, float(rec.get("lines", 0.0)))
        active = bool(rec.get("active", True))
        if not path or lines <= 0.0:
            continue
        total_lines += lines
        if active:
            by_author_active[author] += lines
        if author not in by_file[path]:
            by_file[path][author] = [lines, active]
        else:
            by_file[path][author][0] += lines
            by_file[path][author][1] = bool(by_file[path][author][1] or active)

    active_shares = sorted(by_author_active.values(), reverse=True)
    repo_bf = 0
    covered = 0.0
    target = total_lines * 0.50
    for s in active_shares:
        if covered >= target and total_lines > 0.0:
            break
        covered += s
        repo_bf += 1

    repo_hhi = sum((s / total_lines) ** 2 for s in active_shares) if total_lines > 0.0 else 0.0

    orphans: list[dict[str, Any]] = []
    critical_files: list[dict[str, Any]] = []
    for path in sorted(by_file):
        authors = by_file[path]
        f_total = sum(v[0] for v in authors.values())
        if f_total <= 0.0:
            continue
        inactive_lines = sum(v[0] for v in authors.values() if not v[1])
        inactive_ratio = inactive_lines / f_total
        active_list = sorted(
            ((a, v[0]) for a, v in authors.items() if v[1]),
            key=lambda item: item[1],
            reverse=True,
        )
        if not active_list:
            file_bf = 0
        else:
            c = 0.0
            file_bf = 0
            for _, l_cnt in active_list:
                if c >= f_total * 0.50:
                    break
                c += l_cnt
                file_bf += 1

        if inactive_ratio >= orphan_threshold:
            orphans.append(
                {
                    "path": path,
                    "inactive_ratio": _round4(inactive_ratio),
                    "total_lines": _round4(f_total),
                }
            )
        if file_bf <= 1:
            critical_files.append(
                {
                    "path": path,
                    "bus_factor": file_bf,
                    "top_active_author": active_list[0][0] if active_list else "none",
                }
            )

    return {
        "file_count": len(by_file),
        "total_lines": _round4(total_lines),
        "repo_bus_factor": repo_bf,
        "repo_hhi": _round4(repo_hhi),
        "orphan_count": len(orphans),
        "code_orphans": orphans,
        "single_owner_files": critical_files,
    }


def _top_module(path: str) -> str:
    trimmed = path.strip().removeprefix("./")
    seg = trimmed.split("/", 1)[0]
    return seg if seg else "root"


def detect_tectonic_faults(
    commits: Sequence[Sequence[str]],
    *,
    min_support: int = 2,
    min_jaccard: float = 0.30,
) -> dict[str, Any]:
    file_freq: dict[str, int] = defaultdict(int)
    pair_freq: dict[tuple[str, str], int] = defaultdict(int)
    total_touches = 0
    support_req = max(1, int(min_support))

    for c in commits:
        files = sorted({str(item).strip() for item in c if str(item).strip()})
        for f in files:
            file_freq[f] += 1
            total_touches += 1
        for i in range(len(files)):
            for j in range(i + 1, len(files)):
                pair_freq[(files[i], files[j])] += 1

    shannon_entropy = 0.0
    if total_touches > 0:
        for cnt in file_freq.values():
            p = cnt / total_touches
            if p > 0.0:
                shannon_entropy -= p * math.log2(p)

    faults: list[dict[str, Any]] = []
    for (a, b), co in pair_freq.items():
        if co < support_req:
            continue
        union = file_freq[a] + file_freq[b] - co
        jaccard = (co / union) if union > 0 else 0.0
        if jaccard < min_jaccard:
            continue
        faults.append(
            {
                "file_a": a,
                "file_b": b,
                "co_changes": co,
                "jaccard": _round4(jaccard),
                "cross_module": _top_module(a) != _top_module(b),
            }
        )

    faults.sort(key=lambda item: float(item["jaccard"]), reverse=True)
    return {
        "commit_count": len(commits),
        "unique_files": len(file_freq),
        "shannon_entropy": _round4(shannon_entropy),
        "fault_count": len(faults),
        "faults": faults,
    }
