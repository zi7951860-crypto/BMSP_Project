"""Repository path helpers for the bmsp package."""
from __future__ import annotations

from pathlib import Path


def repo_root() -> Path:
    """Return the repository root (the parent of ``src/bmsp``)."""
    return Path(__file__).resolve().parents[2]


def data_dir() -> Path:
    """Default data directory: ``data/mitdb`` relative to the repository root."""
    return repo_root() / "data" / "mitdb"


def splits_path() -> Path:
    """Location of the committed split definitions."""
    return repo_root() / "splits" / "splits.json"


def processed_dir() -> Path:
    """Intermediate artifacts produced by preprocess/features (gitignored)."""
    return repo_root() / "data" / "processed"


def results_dir() -> Path:
    """Committed result tables and metrics."""
    return repo_root() / "results"


def figures_dir() -> Path:
    """Committed report figures."""
    return repo_root() / "figures"


def docs_dir() -> Path:
    """Committed documentation and the report draft."""
    return repo_root() / "docs"
