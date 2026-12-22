"""Command-line entry point for the BMSP course project pipeline."""
from __future__ import annotations

import argparse
from typing import Sequence

from . import __version__
from . import all as all_mod
from . import check as check_mod
from . import download as download_mod
from . import evaluate as evaluate_mod
from . import features as features_mod
from . import preprocess as preprocess_mod
from . import report as report_mod
from . import splits as splits_mod
from . import train as train_mod

PLACEHOLDER_STAGES: list[str] = []


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m bmsp",
        description="BMSP course project: heartbeat classification on MIT-BIH.",
    )
    parser.add_argument("--version", action="version", version=f"bmsp {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_dl = sub.add_parser("download", help="download the 44 non-paced mitdb 1.0.0 records and verify SHA-256")
    p_dl.add_argument("--data-dir", type=str, default=None, help="destination directory (default: data/mitdb)")
    p_dl.add_argument("--force", action="store_true", help="re-download even if a file already matches")
    p_dl.add_argument("--workers", type=int, default=8, help="number of parallel downloads (default: 8)")

    p_sp = sub.add_parser("splits", help="write splits/splits.json from the fixed record lists and seed")
    p_sp.add_argument("--force", action="store_true", help="overwrite an existing splits/splits.json")

    p_chk = sub.add_parser("check", help="run the data / split / checksum / annotation self-checks")
    p_chk.add_argument("--data-dir", type=str, default=None, help="data directory (default: data/mitdb)")
    p_chk.add_argument("--splits", type=str, default=None, help="splits file (default: splits/splits.json)")

    p_pp = sub.add_parser("preprocess", help="map labels, 0.5-40 Hz filter, segment and z-score beats")
    p_pp.add_argument("--data-dir", type=str, default=None, help="raw mitdb directory (default: data/mitdb)")
    p_pp.add_argument("--out-dir", type=str, default=None, help="output directory (default: data/processed)")

    p_ft = sub.add_parser("features", help="compute morphology + RR features from processed beats")
    p_ft.add_argument("--processed-dir", type=str, default=None, help="processed artifacts directory (default: data/processed)")

    p_tr = sub.add_parser("train", help="DS1-only 5-fold CV for three models; select the main config")
    p_tr.add_argument("--processed-dir", type=str, default=None, help="processed features directory (default: data/processed)")
    p_tr.add_argument("--splits", type=str, default=None, help="splits file (default: splits/splits.json)")
    p_tr.add_argument("--out-dir", type=str, default=None, help="results output directory (default: results)")

    p_ev = sub.add_parser("evaluate", help="final DS1 -> DS2 evaluation, ablations, bootstrap CI, error analysis, figures")
    p_ev.add_argument("--processed-dir", type=str, default=None, help="processed features directory (default: data/processed)")
    p_ev.add_argument("--splits", type=str, default=None, help="splits file (default: splits/splits.json)")
    p_ev.add_argument("--results-dir", type=str, default=None, help="results directory (default: results)")
    p_ev.add_argument("--figures-dir", type=str, default=None, help="figures directory (default: figures)")

    p_rep = sub.add_parser("report", help="validate the report numbers/sections and refresh report tables")
    p_rep.add_argument("--results-dir", type=str, default=None, help="results directory (default: results)")
    p_rep.add_argument("--docs-dir", type=str, default=None, help="docs directory (default: docs)")
    p_rep.add_argument("--pdf", action="store_true", help="build the two submission DOCX files (report + README) and convert to PDF if LibreOffice is available")
    p_rep.add_argument("--student-name", type=str, default=None, help="name for the cover page (default: [Student Name])")
    p_rep.add_argument("--student-id", type=str, default=None, help="student ID for the cover page (default: [Student ID])")

    p_all = sub.add_parser("all", help="run the complete pipeline end-to-end")
    p_all.add_argument("--data-dir", type=str, default=None)
    p_all.add_argument("--processed-dir", type=str, default=None)
    p_all.add_argument("--results-dir", type=str, default=None)
    p_all.add_argument("--figures-dir", type=str, default=None)
    p_all.add_argument("--docs-dir", type=str, default=None)
    p_all.add_argument("--splits", type=str, default=None)
    p_all.add_argument("--workers", type=int, default=8)

    for name in PLACEHOLDER_STAGES:
        sub.add_parser(name, help='placeholder for a later stage')

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "splits":
        return splits_mod.main(args)
    if args.command == "download":
        return download_mod.main(args)
    if args.command == "check":
        return check_mod.main(args)
    if args.command == "preprocess":
        return preprocess_mod.main(args)
    if args.command == "features":
        return features_mod.main(args)
    if args.command == "train":
        return train_mod.main(args)
    if args.command == "evaluate":
        return evaluate_mod.main(args)
    if args.command == "report":
        return report_mod.main(args)
    if args.command == "all":
        return all_mod.main(args)
    print(f"Stage '{args.command}' is a placeholder; it will be implemented in a later ticket.")
    return 2
