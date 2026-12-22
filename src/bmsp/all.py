"""Run the complete BMSP pipeline end-to-end (ticket #18)."""
from __future__ import annotations

import argparse
from pathlib import Path

from .paths import (data_dir as default_data_dir, docs_dir as default_docs_dir,
                    figures_dir as default_figures_dir, processed_dir as default_processed_dir,
                    results_dir as default_results_dir, splits_path as default_splits_path)


def main(args) -> int:
    from . import check, download, evaluate, features, preprocess, report, train

    data_dir = str(Path(getattr(args, "data_dir", None) or default_data_dir()))
    processed_dir = str(Path(getattr(args, "processed_dir", None) or default_processed_dir()))
    results_dir = str(Path(getattr(args, "results_dir", None) or default_results_dir()))
    figures_dir = str(Path(getattr(args, "figures_dir", None) or default_figures_dir()))
    docs_dir = str(Path(getattr(args, "docs_dir", None) or default_docs_dir()))
    splits = str(Path(getattr(args, "splits", None) or default_splits_path()))
    workers = int(getattr(args, "workers", 8) or 8)

    stages = [
        ("download", lambda: download.main(argparse.Namespace(data_dir=data_dir, force=False, workers=workers))),
        ("preprocess", lambda: preprocess.main(argparse.Namespace(data_dir=data_dir, out_dir=processed_dir))),
        ("features", lambda: features.main(argparse.Namespace(processed_dir=processed_dir))),
        ("train", lambda: train.main(argparse.Namespace(processed_dir=processed_dir, splits=splits, out_dir=results_dir))),
        ("evaluate", lambda: evaluate.main(argparse.Namespace(processed_dir=processed_dir, splits=splits,
                                                                 results_dir=results_dir, figures_dir=figures_dir))),
        ("report", lambda: report.main(argparse.Namespace(results_dir=results_dir, docs_dir=docs_dir))),
    ]
    for name, fn in stages:
        print(f"\n=== {name} ===", flush=True)
        rc = fn()
        if rc:
            print(f"ERROR: stage {name} failed with exit code {rc}")
            return int(rc)
    print("\n=== check ===", flush=True)
    rc = check.main(argparse.Namespace(data_dir=data_dir, splits=splits))
    if rc:
        print("ERROR: check failed after all stages")
        return int(rc)
    print("\nAll stages completed: download -> preprocess -> features -> train -> evaluate -> report -> check")
    return 0
