"""Typed data models for toc-flow-profiler."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class WorkflowEvent:
    """Timestamps (epoch seconds) for one PR / work item across pipeline stages."""

    commit_ts: float
    review_start_ts: float
    approval_ts: float
    merge_ts: float
    deploy_ts: float
    active_coding_hours: float = 1.0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class OwnershipRecord:
    """Line-level authorship record for a file."""

    path: str
    author: str
    lines: int
    active: bool = True

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ReviewSignal:
    """Minimal PR review signal for Lencioni collaboration health scoring."""

    pr_id: str
    author: str
    reviewer: str
    comments: int
    latency_minutes: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
