"""Self-checks for the BMSP project: splits, downloaded data, SHA-256, annotations."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from .download import FILE_SUFFIXES, MANIFEST, load_manifest, sha256_file
from .features import FEATURE_NAMES, N_FEATURES
from .labels import ALL_CLASSES, SYMBOL_TO_AAMI
from .paths import data_dir as default_data_dir, splits_path as default_splits_path
from .splits import N_FOLDS, NON_PACED_RECORDS, PACED_RECORDS, SEED

# Symbols of beat annotations in MIT-BIH (PhysioBank annotation codes).
BEAT_SYMBOLS = frozenset(SYMBOL_TO_AAMI)
EXPECTED_BEAT_ANNOTATIONS_44 = 100733
EXPECTED_CLASS_COUNTS = {"N": 90125, "S": 2781, "V": 7009, "F": 803, "Q": 15}
EXPECTED_BOUNDARY_COUNTS = {"N": 83, "S": 2, "V": 2, "F": 1, "Q": 0}
EXPECTED_AFTER_BOUNDARY_COUNTS = {"N": 90042, "S": 2779, "V": 7007, "F": 802, "Q": 15}
EXPECTED_PRIMARY_LABEL_COUNTS = [90042, 2779, 7007]
EXPECTED_N_BEATS = sum(EXPECTED_PRIMARY_LABEL_COUNTS)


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
        class_counts: Counter = Counter()
        for rec in sorted(records):
            syms = _beat_symbols(data_dir / rec)
            by_record[rec] = sum(1 for s in syms if s in BEAT_SYMBOLS)
            class_counts.update(SYMBOL_TO_AAMI[s] for s in syms if s in SYMBOL_TO_AAMI)
        total = sum(by_record.values())
        report.check(total == EXPECTED_BEAT_ANNOTATIONS_44,
                     f"beat annotations in 44 records: {total} (expected {EXPECTED_BEAT_ANNOTATIONS_44})")
        cc = {name: int(class_counts.get(name, 0)) for name in ALL_CLASSES}
        report.check(cc == EXPECTED_CLASS_COUNTS,
                     f"mapped class counts N/S/V/F/Q: {cc} (expected {EXPECTED_CLASS_COUNTS})")
        fold_beats = [sum(by_record[r] for r in f["validation"]) for f in folds]
        print(f"  beat annotations per fold (validation): {fold_beats}")
        print(f"  DS1 beats: {sum(by_record[r] for r in pds1)}; DS2 beats: {sum(by_record[r] for r in pds2)}")
        report.check(sum(fold_beats) == sum(by_record[r] for r in pds1), "sum of fold beat counts == DS1 beat count")
    except Exception as exc:  # noqa: BLE001
        report.failures.append(f"annotation count failed: {exc}")
        print(f"  [FAIL] annotation count: {exc}")

    print("")
    print("== 5. Preprocessed beats and features ==")
    proc_dir = data_dir.parent / "processed"
    beats_path = proc_dir / "beats.npz"
    feats_path = proc_dir / "features.npz"
    if not beats_path.exists() or not feats_path.exists():
        report.check(False, f"processed artifacts exist in {proc_dir} (run: python -m bmsp preprocess; python -m bmsp features)")
    else:
        import numpy as np

        bd = np.load(beats_path, allow_pickle=False)
        fd = np.load(feats_path, allow_pickle=False)
        beats = bd["beats"]
        lab = bd["label"]
        report.check(beats.shape == (EXPECTED_N_BEATS, 216, 2),
                     f"beats shape {tuple(beats.shape)} == ({EXPECTED_N_BEATS}, 216, 2)")
        report.check(bool(np.isfinite(beats).all()), "beats finite (no NaN/inf)")
        counts = np.bincount(lab, minlength=3).tolist() if lab.ndim == 1 else []
        report.check(counts == EXPECTED_PRIMARY_LABEL_COUNTS,
                     f"label counts N/S/V after boundary drop: {counts} (expected {EXPECTED_PRIMARY_LABEL_COUNTS})")
        report.check(len(set(map(str, bd["record"]))) == 44 and set(map(str, bd["record"])) == set(records),
                     "processed records cover the 44 non-paced records")
        means = beats.mean(axis=1)
        stds = beats.std(axis=1)
        report.check(float(np.abs(means).max()) < 1e-3, f"per-beat per-lead z-score: max |mean| = {float(np.abs(means).max()):.2e}")
        report.check(float(np.abs(stds - 1).max()) < 1e-3, f"per-beat per-lead z-score: max |std-1| = {float(np.abs(stds - 1).max()):.2e}")
        report.check(bool(np.all(bd["rr_prev_ms"] > 0) and np.all(bd["rr_next_ms"] > 0) and np.isfinite(bd["rr_prev_ms"]).all()),
                     "RR intervals finite and positive")
        X = fd["X"]
        names = [str(x) for x in fd["feature_names"]]
        report.check(X.shape == (EXPECTED_N_BEATS, N_FEATURES),
                     f"feature matrix shape {tuple(X.shape)} == ({EXPECTED_N_BEATS}, {N_FEATURES})")
        report.check(len(names) == X.shape[1] == N_FEATURES,
                     f"feature names length {len(names)} == feature dimension {X.shape[1]}")
        report.check(names == FEATURE_NAMES, "feature names match the declared morphology + RR features")
        report.check(bool(np.isfinite(X).all()), "feature matrix finite (no NaN/inf)")
        report.check(bool(np.all(np.std(X, axis=0) > 0)), "every feature has non-zero variance")
        report.check(bool(np.array_equal(fd["y"], lab) and np.array_equal(fd["record"], bd["record"]) and np.array_equal(fd["sample"], bd["sample"])),
                     "feature rows align with beats labels/record/sample")
        try:
            ps = json.loads((proc_dir / "preprocess_summary.json").read_text(encoding="utf-8"))
            report.check(ps["counts_all_beat_annotations"] == EXPECTED_CLASS_COUNTS
                         and ps["counts_boundary_dropped"] == EXPECTED_BOUNDARY_COUNTS
                         and ps["counts_after_boundary_drop"] == EXPECTED_AFTER_BOUNDARY_COUNTS,
                         "preprocess summary counts: all / boundary / after boundary match")
            report.check(sum(ps["counts_boundary_dropped"].values()) == 88, "88 boundary beats dropped (44 x 2)")
        except Exception as exc:  # noqa: BLE001
            report.failures.append(f"preprocess summary: {exc}")
            print(f"  [FAIL] preprocess summary: {exc}")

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
