"""Local git & filesystem repository scanner."""

from __future__ import annotations

import subprocess  # nosec B404
from collections import defaultdict
from pathlib import Path
from typing import Any

from .flow_engine import compute_bus_factor, detect_tectonic_faults, score_vitruvius_health


def _git_commits_and_authors(
    repo_dir: Path, max_commits: int = 200
) -> tuple[list[list[str]], list[dict[str, Any]]]:
    if not (repo_dir / ".git").exists():
        return [], []
    try:
        proc = subprocess.run(  # nosec B603
            [
                "git",
                "-C",
                str(repo_dir),
                "log",
                f"-n{max_commits}",
                "--name-only",
                "--pretty=format:__COMMIT__%an",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=10,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return [], []
    if proc.returncode != 0:
        return [], []

    commits: list[list[str]] = []
    file_author_touches: dict[tuple[str, str], int] = defaultdict(int)
    current_author = "unknown"
    current_files: list[str] = []

    for raw in proc.stdout.splitlines():
        line = raw.strip()
        if line.startswith("__COMMIT__"):
            if current_files:
                commits.append(current_files)
            current_author = line.removeprefix("__COMMIT__").strip() or "unknown"
            current_files = []
        elif line:
            current_files.append(line)
            file_author_touches[(line, current_author)] += 1
    if current_files:
        commits.append(current_files)

    records = [
        {"path": path, "author": author, "lines": touches * 10, "active": True}
        for (path, author), touches in sorted(file_author_touches.items())
    ]
    return commits, records


def scan_repository(
    repo_dir: Path, *, max_commits: int = 200, backend: str = "auto"
) -> dict[str, Any]:
    """Scan a local repository for Vitruvius health, bus factor, and tectonic co-change faults."""
    resolved = repo_dir.resolve()
    vitruvius = score_vitruvius_health(resolved)
    commits, records = _git_commits_and_authors(resolved, max_commits=max_commits)
    bus = (
        compute_bus_factor(records, backend=backend)
        if records
        else {
            "file_count": 0,
            "total_lines": 0.0,
            "repo_bus_factor": 0,
            "repo_hhi": 0.0,
            "orphan_count": 0,
            "code_orphans": [],
            "single_owner_files": [],
        }
    )
    tectonic = (
        detect_tectonic_faults(commits, backend=backend)
        if commits
        else {
            "commit_count": 0,
            "unique_files": 0,
            "shannon_entropy": 0.0,
            "fault_count": 0,
            "faults": [],
        }
    )
    return {
        "repository": str(resolved),
        "vitruvius": vitruvius,
        "bus_factor": bus,
        "tectonic": tectonic,
    }
