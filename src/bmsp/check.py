"""Self-checks for the BMSP project: splits, downloaded data, SHA-256, annotations."""
from __future__ import annotations

import json
from pathlib import Path

from .download import FILE_SUFFIXES, MANIFEST, load_manifest, sha256_file
from .paths import data_dir as default_data_dir, splits_path as default_splits_path
from .splits import N_FOLDS, NON_PACED_RECORDS, PACED_RECORDS, SEED

# Symbols of beat annotations in MIT-BIH (PhysioBank annotation codes).
BEAT_SYMBOLS = {
    "N", "L", "R", "A", "a", "J", "S", "V", "F", "e", "j", "E",
    "/", "f", "Q", "B", "r", "n", "?",
}
EXPECTED_BEAT_ANNOTATIONS_44 = 100733


class Report:
    def __init__(self) -> None:
        self.passed = 0
        self.failures: list[str] = []

    def check(self, condition: bool, label: str) -> bool:
        if condition:
            self.passed += 1
            print(f"  [ok] {label}")
        else:
            self.failures.append(label)
            print(f"  [FAIL] {label}")
        return condition


def _beat_symbols(path_no_ext: Path) -> list[str]:
    import wfdb  # imported lazily so other stages do not need wfdb for --help

    ann = wfdb.rdann(str(path_no_ext), "atr")
    return list(ann.symbol)


def run_check(splits_path: Path, data_dir: Path) -> int:
    report = Report()
    print(f"splits: {splits_path}")
    print(f"data:   {data_dir}")

    if not splits_path.exists():
        print(f"ERROR: {splits_path} not found. Run: python -m bmsp splits")
        return 1

    split = json.loads(splits_path.read_text(encoding="utf-8"))

    print("")
    print("== 1. Split structure ==")
    report.check(split.get("schema_version") == 1, "schema_version is 1")
    report.check(split.get("seed") == SEED, f"seed == {SEED}")
    report.check(split.get("n_folds") == N_FOLDS, f"n_folds == {N_FOLDS}")
    records = sorted(split.get("records", []))
    report.check(len(records) == 44 and records == sorted(NON_PACED_RECORDS),
                 f"records: {len(records)} non-paced records match the 44-record list")
    report.check(set(records).isdisjoint(PACED_RECORDS), "paced records 102/104/107/217 are not in records")

    orig = split.get("original_de_chazal", {})
    ods1, ods2 = set(orig.get("DS1", [])), set(orig.get("DS2", []))
    report.check(len(ods1) == 22 and len(ods2) == 22, "original de Chazal DS1/DS2: 22 / 22")
    report.check(not (ods1 & ods2) and ods1 | ods2 == set(records), "original DS1/DS2 disjoint and cover all 44 records")

    prim = split.get("primary", {})
    pds1, pds2 = set(prim.get("DS1", [])), set(prim.get("DS2", []))
    report.check(len(pds1) == 23 and len(pds2) == 21, f"primary DS1/DS2: {len(pds1)} / {len(pds2)}")
    report.check(not (pds1 & pds2) and pds1 | pds2 == set(records), "primary DS1/DS2 disjoint and cover all 44 records")
    report.check(pds1 == ods1 | {"202"}, "primary DS1 = original DS1 + 202")
    report.check(pds2 == ods2 - {"202"}, "primary DS2 = original DS2 - 202")
    report.check("201" in pds1 and "202" in pds1, "201 and 202 are in the same partition (DS1)")

    print("")
    print("== 2. Cross-validation folds (record-grouped) ==")
    folds = split.get("cv_folds", [])
    report.check(len(folds) == N_FOLDS, f"{N_FOLDS} folds present")
    seen: set[str] = set()
    fold_sizes: list[int] = []
    ok_structure = True
    for i, f in enumerate(folds):
        val = set(f.get("validation", []))
        tr = set(f.get("training", []))
        fold_sizes.append(len(val))
        ok_structure &= f.get("fold") == i + 1
        ok_structure &= bool(val) and val <= pds1
        ok_structure &= tr == pds1 - val
        ok_structure &= not (seen & val)
        seen |= val
    report.check(ok_structure, "each fold: validation non-empty subset of DS1; training = DS1 minus validation; fold ids 1..5")
    report.check(seen == pds1, "validation folds partition DS1 (no record appears in two folds)")
    report.check(len(seen) == 23, "union of folds covers all 23 DS1 records")
    print(f"  fold validation sizes: {fold_sizes}")

    print("")
    print("== 3. Data files and official SHA-256 manifest ==")
    manifest_path = data_dir / MANIFEST
    if not manifest_path.exists():
        print(f"ERROR: {manifest_path} not found. Run: python -m bmsp download")
        return 1
    manifest = load_manifest(manifest_path)
    wanted = [f"{rec}{suf}" for rec in sorted(records) for suf in FILE_SUFFIXES]
    missing = [name for name in wanted if not (data_dir / name).exists()]
    report.check(not missing, f"downloaded files present: {len(wanted) - len(missing)}/{len(wanted)}")
    not_in_manifest = [name for name in wanted if name not in manifest]
    report.check(not not_in_manifest, "all expected files are listed in SHA256SUMS.txt")
    if not missing and not not_in_manifest:
        bad = [name for name in wanted if sha256_file(data_dir / name) != manifest[name]]
        report.check(not bad, f"SHA-256 matches official manifest: {len(wanted) - len(bad)}/{len(wanted)} files")
        if bad:
            print("  mismatched:", bad[:5])

    print("")
    print("== 4. Annotation counts (wfdb) ==")
    try:
        by_record: dict[str, int] = {}
        for rec in sorted(records):
            syms = _beat_symbols(data_dir / rec)
            by_record[rec] = sum(1 for s in syms if s in BEAT_SYMBOLS)
        total = sum(by_record.values())
        report.check(total == EXPECTED_BEAT_ANNOTATIONS_44,
                     f"beat annotations in 44 records: {total} (expected {EXPECTED_BEAT_ANNOTATIONS_44})")
        fold_beats = [sum(by_record[r] for r in f["validation"]) for f in folds]
        print(f"  beat annotations per fold (validation): {fold_beats}")
        print(f"  DS1 beats: {sum(by_record[r] for r in pds1)}; DS2 beats: {sum(by_record[r] for r in pds2)}")
        report.check(sum(fold_beats) == sum(by_record[r] for r in pds1), "sum of fold beat counts == DS1 beat count")
    except Exception as exc:  # noqa: BLE001
        report.failures.append(f"annotation count failed: {exc}")
        print(f"  [FAIL] annotation count: {exc}")

    print("")
    print("== Summary ==")
    print(f"passed: {report.passed}; failed: {len(report.failures)}")
    if report.failures:
        print("FAILED assertions:")
        for item in report.failures:
            print(" -", item)
        return 1
    print("ALL CHECKS PASSED")
    return 0


def main(args) -> int:
    sp = Path(getattr(args, "splits", None) or default_splits_path())
    dd = Path(getattr(args, "data_dir", None) or default_data_dir())
    return run_check(sp, dd)
