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
    print("== 6. Baseline CV results (DS1 only) ==")
    res_dir = splits_path.parent.parent / "results"
    cv_metrics_path = res_dir / "cv_metrics.json"
    cv_csv_path = res_dir / "cv_results.csv"
    cv_oof_path = res_dir / "cv_oof.npz"
    selected_path = res_dir / "selected_config.json"
    if not all(p.exists() for p in (cv_metrics_path, cv_csv_path, cv_oof_path, selected_path)):
        report.check(False, "CV result files exist in results/ (run: python -m bmsp train)")
    else:
        import csv as _csv
        import numpy as np
        from .metrics import CLASS_NAMES, CSV_METRIC_COLUMNS, classification_metrics
        from .train import MAIN_MODEL, MODEL_NAMES

        cm = json.loads(cv_metrics_path.read_text(encoding="utf-8"))
        sel = json.loads(selected_path.read_text(encoding="utf-8"))
        oof = np.load(cv_oof_path, allow_pickle=False)
        feat = np.load(proc_dir / "features.npz", allow_pickle=False)
        rec_all = np.array([str(x) for x in feat["record"]])
        y_all = feat["y"].astype(np.int8)
        ds1_mask = np.isin(rec_all, sorted(pds1))

        report.check(cm.get("ds2_used") is False, "ds2_used is false (DS2 never scored)")
        report.check(cm.get("seed") == SEED and cm.get("class_names") == list(CLASS_NAMES), "seed and class names recorded")
        report.check(int(ds1_mask.sum()) == 52688 and cm.get("n_ds1_rows") == 52688, "n_ds1_rows == DS1 feature rows == 52688")
        report.check(len(oof["y_true"]) == cm["n_ds1_rows"], f"OOF rows {len(oof['y_true'])} == n_ds1_rows {cm['n_ds1_rows']}")
        report.check(set(map(str, oof["record"])) == pds1 and set(map(str, oof["record"])).isdisjoint(pds2),
                     "OOF records are exactly the 23 primary DS1 records; no DS2 record present")
        report.check(np.array_equal(oof["row_index"], np.flatnonzero(ds1_mask)), "OOF row_index points at the DS1 rows of features.npz")
        report.check(np.array_equal(oof["y_true"], y_all[ds1_mask]), "OOF y_true matches the DS1 feature labels")
        report.check(all(int(oof[f"pred_{m}"].min()) >= 0 and int(oof[f"pred_{m}"].max()) <= 2 for m in MODEL_NAMES),
                     "all three OOF prediction arrays contain labels 0/1/2")

        cv_folds = cm.get("folds", [])
        report.check(len(cv_folds) == cm.get("n_folds") == 5, "5 CV folds recorded")
        exp_nvals = [int(np.isin(rec_all, f["validation"]).sum()) for f in cv_folds]
        report.check([f["n_val"] for f in cv_folds] == exp_nvals and sum(exp_nvals) == len(oof["y_true"]),
                     f"fold n_val sums to n_ds1_rows; per-fold {exp_nvals}")
        report.check(all(f["n_train"] + f["n_val"] == len(oof["y_true"]) for f in cv_folds),
                     "n_train + n_val == n_ds1_rows for every fold")
        report.check(all(f["validation"] == sf["validation"] and f["training"] == sf["training"]
                         for f, sf in zip(cv_folds, folds)), "recorded fold lists equal splits.json cv_folds")

        configs = cm.get("configs", [])
        report.check(len(configs) == 11 and len({c["config_id"] for c in configs}) == len(configs), "11 unique candidate configs recorded")
        report.check({c["model"] for c in configs} == set(MODEL_NAMES), "all three models represented")

        with cv_csv_path.open(encoding="utf-8", newline="") as fh:
            csv_reader = _csv.DictReader(fh)
            csv_cols = list(csv_reader.fieldnames or [])
            csv_rows = list(csv_reader)
        expected_cols = ["model", "config_id", "params", "fold", "n_train", "n_val"] + CSV_METRIC_COLUMNS
        report.check(csv_cols == expected_cols, "cv_results.csv columns match the declared metric table")
        report.check(len(csv_rows) == len(configs) * 5 == 55, f"cv_results.csv rows {len(csv_rows)} == {len(configs)} configs x 5 folds")
        report.check({r["model"] for r in csv_rows} == set(MODEL_NAMES), "cv_results.csv covers the three models")

        ok_range = True
        ok_support = True
        for c in configs:
            p = c["pooled"]
            for key in ["accuracy", "macro_f1"] + [f"{stat}_{name}" for name in CLASS_NAMES for stat in ("se", "ppv", "f1", "fpr")]:
                ok_range &= 0.0 <= p[key] <= 1.0
            ok_support &= (p["support_N"] + p["support_S"] + p["support_V"] == p["n"] == cm["n_ds1_rows"])
            cmx = np.asarray(p["confusion_matrix"], dtype=np.int64)
            ok_support &= (cmx.shape == (3, 3) and np.array_equal(cmx.sum(axis=1), np.array([p[f"support_{n}"] for n in CLASS_NAMES])))
            ok_support &= abs(p["accuracy"] - float(np.trace(cmx)) / p["n"]) < 1e-12
        report.check(bool(ok_range), "pooled metrics are within [0,1]")
        report.check(bool(ok_support), "pooled supports sum to n_ds1_rows; confusion rows equal support; accuracy = trace/n")

        by_id = {c["config_id"]: c for c in configs}
        ok_best = True
        for m in MODEL_NAMES:
            sub = [c for c in configs if c["model"] == m]
            mx = max(c["pooled"]["macro_f1"] for c in sub)
            ok_best &= abs(by_id[cm["best_by_model"][m]]["pooled"]["macro_f1"] - mx) < 1e-12
        report.check(bool(ok_best), "best_by_model picks the max pooled macro-F1 per model")
        report.check(cm["selected_config"]["model"] == MAIN_MODEL
                     and cm["selected_config"]["config_id"] == cm["best_by_model"][MAIN_MODEL],
                     "selected main config is the best RandomForest config")
        report.check(sel == cm["selected_config"], "selected_config.json matches cv_metrics.selected_config")

        selected_cfg = by_id[cm["selected_config"]["config_id"]]
        re_metrics = classification_metrics(oof["y_true"], oof["pred_random_forest"])
        report.check(abs(re_metrics["macro_f1"] - selected_cfg["pooled"]["macro_f1"]) < 1e-12,
                     f"OOF recomputation matches selected pooled macro-F1 = {re_metrics['macro_f1']:.4f}")
        ok_pf = True
        for i, f in enumerate(cv_folds):
            mm = np.isin(oof["record"], f["validation"])
            fm = classification_metrics(oof["y_true"][mm], oof["pred_random_forest"][mm])
            ok_pf &= abs(fm["macro_f1"] - selected_cfg["per_fold"][i]["macro_f1"]) < 1e-12
        report.check(bool(ok_pf), "per-fold macro-F1 recomputed from cv_oof.npz matches the selected config per_fold")

    print("")
    print("== 7. Final evaluation on primary DS2 ==")
    final_path = res_dir / "final_metrics.json"
    ds2_pred_path = res_dir / "ds2_predictions.npz"
    orig_pred_path = res_dir / "original_split_predictions.npz"
    per_record_path = res_dir / "per_record_errors.csv"
    figure_names = ("fig1_confusion_matrix.png", "fig2_model_comparison_ablation.png", "fig3_per_record_error_rate.png")
    figure_paths = [res_dir.parent / "figures" / n for n in figure_names]
    final_inputs = [final_path, ds2_pred_path, orig_pred_path, per_record_path, res_dir / "tables.md",
                    res_dir / "table1_dataset_splits.csv", res_dir / "table2_main_results.csv",
                    res_dir / "table2_overall.csv", res_dir / "table3_models_ablations.csv",
                    res_dir / "tableA1_original_split.csv"]
    if not all(p.exists() for p in final_inputs + figure_paths):
        report.check(False, "final evaluation outputs + figures exist (run: python -m bmsp evaluate)")
    else:
        import csv as _csv2
        import numpy as np
        from .metrics import CLASS_NAMES, classification_metrics
        from .train import MAIN_MODEL, MODEL_NAMES

        fm = json.loads(final_path.read_text(encoding="utf-8"))
        pr = np.load(ds2_pred_path, allow_pickle=False)
        opr = np.load(orig_pred_path, allow_pickle=False)
        f2 = np.load(proc_dir / "features.npz", allow_pickle=False)
        recs_all = np.array([str(x) for x in f2["record"]])
        y_all = f2["y"].astype(np.int64)
        ds2mask = np.isin(recs_all, sorted(pds2))

        report.check(fm.get("evaluation", {}).get("ds2_evaluation_count") == 1, "ds2_evaluation_count == 1 (single pre-registered evaluation)")
        report.check(fm["main"]["config_id"] == sel["config_id"] and fm["main"]["params"] == sel["params"],
                     "main config equals the DS1-CV selected_config (rf_04)")
        report.check(fm["main"]["test_n"] == int(ds2mask.sum()) == 47140, "main test_n == DS2 rows == 47140")
        report.check(len(pr["y_true"]) == 47140 and len(pr["record"]) == 47140, "ds2_predictions has 47140 rows")
        report.check(set(map(str, pr["record"])) == pds2 and set(map(str, pr["record"])).isdisjoint(pds1),
                     "ds2 prediction records are exactly the 21 primary DS2 records")
        report.check(np.array_equal(pr["y_true"], y_all[ds2mask]), "ds2 y_true equals the feature labels for the DS2 mask")
        report.check(np.array_equal(pr["row_index"], np.flatnonzero(ds2mask)), "ds2 row_index points at the DS2 rows of features.npz")
        report.check(np.array_equal(pr["sample"], f2["sample"][ds2mask]), "ds2 sample matches features sample")
        main_re = classification_metrics(pr["y_true"], pr["pred_random_forest"])
        report.check(main_re == fm["main"]["metrics"], "main metrics recomputed from ds2 predictions equal final_metrics.main.metrics")

        cmps = fm["comparison_models"]
        report.check(len(cmps) == 2 and {c["model"] for c in cmps} == set(MODEL_NAMES) - {MAIN_MODEL},
                     "two comparison models recorded (HistGradientBoosting, LogisticRegression)")
        ok_cmp = True
        for c in cmps:
            key = "pred_" + c["model"]
            ok_cmp &= key in pr.files and classification_metrics(pr["y_true"], pr[key]) == c["metrics"]
        report.check(bool(ok_cmp), "comparison-model metrics recompute from their DS2 predictions")

        ab = fm["ablations"]
        report.check([a["name"] for a in ab] == ["morphology_plus_rr", "morphology_only", "lead1_only", "lead2_only"],
                     "four ablations recorded (full, morphology-only, lead1-only, lead2-only)")
        report.check([a["n_features"] for a in ab] == [25, 20, 15, 15], "ablation feature counts 25/20/15/15")
        ok_ab = True
        for a in ab:
            if a["name"] == "morphology_plus_rr":
                pred = pr["pred_random_forest"]
            else:
                pred = pr["pred_ablation_" + a["name"]]
            ok_ab &= classification_metrics(pr["y_true"], pred) == a["metrics"]
            ok_ab &= len(a["feature_names"]) == a["n_features"]
        report.check(bool(ok_ab), "ablation metrics recompute from their DS2 predictions")

        ci = fm["main"]["bootstrap"]["ci_95"]
        ci_keys = ["accuracy", "macro_f1"] + [f"{stat}_{name}" for name in CLASS_NAMES for stat in ("se", "ppv", "f1", "fpr")]
        ok_ci = fm["main"]["bootstrap"]["n_boot"] == 1000 and fm["main"]["bootstrap"]["seed"] == SEED
        ok_ci &= all(k in ci and len(ci[k]) == 2 and 0.0 <= ci[k][0] <= ci[k][1] <= 1.0 for k in ci_keys)
        report.check(bool(ok_ci), "bootstrap CI: n_boot=1000, seed=42, per-class Se/PPV/F1/FPR + macro-F1/accuracy intervals in [0,1]")

        os_ = fm["original_split"]
        ods2mask = np.isin(recs_all, sorted(ods2))
        report.check(os_["n_test"] == int(ods2mask.sum()) == 49273, "original 22/22 split test_n == 49273")
        report.check(len(opr["y_true"]) == 49273 and set(map(str, opr["record"])) == ods2,
                     "original-split predictions cover exactly the 22 original DS2 records")
        report.check(classification_metrics(opr["y_true"], opr["pred_random_forest"]) == os_["metrics"],
                     "original-split metrics recompute from its predictions")
        ref = os_["reference_de_chazal_2004_abstract"]
        report.check(abs(ref["SVEB"]["se"] - 0.759) < 1e-12 and abs(ref["VEB"]["ppv"] - 0.819) < 1e-12,
                     "de Chazal 2004 abstract reference numbers recorded")

        with per_record_path.open(encoding="utf-8", newline="") as fh:
            per_rows = list(_csv2.DictReader(fh))
        report.check(len(per_rows) == 21, "per_record_errors.csv has 21 DS2 records")
        report.check({r["record"] for r in per_rows} == pds2, "per_record_errors records == primary DS2 records")
        report.check(sum(int(r["n"]) for r in per_rows) == 47140, "per-record n sums to 47140")
        cmx = np.asarray(fm["main"]["metrics"]["confusion_matrix"], dtype=np.int64)
        total_err = 47140 - int(np.trace(cmx))
        report.check(sum(int(r["errors"]) for r in per_rows) == total_err,
                     f"per-record errors sum == 47140 - trace(CM) = {total_err}")
        ok_er = all(abs(float(r["error_rate"]) - int(r["errors"]) / int(r["n"])) < 1e-12 for r in per_rows)
        report.check(bool(ok_er), "per-record error_rate == errors / n")
        pairs = fm["error_analysis"]["top_confusion_pairs"]
        report.check(sum(p["count"] for p in pairs) == total_err, "top_confusion_pairs count sums to total off-diagonal errors")

        ok_png = True
        for p in figure_paths:
            with p.open("rb") as fh:
                ok_png &= fh.read(8) == b"\x89PNG\r\n\x1a\n"
        report.check(bool(ok_png), "three PNG figures exist and have a PNG signature")

    print("")
    print("== 8. Report and README ==")
    from .report import GITHUB_URL, report_number_tokens, validate_readme_text, validate_report_text

    rep_path = res_dir.parent / "docs" / "report.md"
    rep_tables_path = res_dir.parent / "docs" / "report_tables.md"
    readme_path = res_dir.parent / "README.md"
    if not rep_path.exists() or not rep_tables_path.exists() or not readme_path.exists():
        report.check(False, "docs/report.md, docs/report_tables.md and README.md exist")
    else:
        import re
        rep_text = rep_path.read_text(encoding="utf-8")
        readme_text = readme_path.read_text(encoding="utf-8")
        fm2 = json.loads((res_dir / "final_metrics.json").read_text(encoding="utf-8"))
        missing_rep = validate_report_text(rep_text, fm2)
        report.check(not missing_rep,
                     f"report.md has all required sections and {len(report_number_tokens(fm2))} number tokens" + (f" (missing: {missing_rep[:3]})" if missing_rep else ""))
        missing_readme = validate_readme_text(readme_text)
        report.check(not missing_readme, "README.md has the eight required sections, GitHub URL and key tokens")
        report.check(rep_text.count(GITHUB_URL) >= 3, "GitHub URL appears at least three times in the report (cover, Introduction, Data Availability)")
        report.check(rep_tables_path.read_text(encoding="utf-8") == (res_dir / "tables.md").read_text(encoding="utf-8"),
                     "docs/report_tables.md equals results/tables.md (refreshed by python -m bmsp report)")
        report.check("Pre-registration statement." in rep_text and "**Keywords:**" in rep_text,
                     "report has the pre-registration statement and keywords")
        report.check(not re.search(r"[\u4e00-\u9fff]", rep_text), "report.md contains no CJK characters (English text)")

    print("")
    print("== 9. Submission PDFs and checklist ==")
    from .report import GITHUB_URL

    submission_dir = res_dir.parent / "docs" / "submission"
    rep_pdf = submission_dir / "BMSP_Project_Report.pdf"
    readme_pdf = submission_dir / "BMSP_Project_README.pdf"
    checklist_path = res_dir.parent / "docs" / "submission-checklist.md"
    evidence_readme = res_dir.parent / "docs" / "submission-evidence" / "README.md"
    if not all(p.exists() for p in (rep_pdf, readme_pdf, checklist_path, evidence_readme)):
        report.check(False, "submission PDFs, checklist and evidence README exist")
    else:
        import re
        from pypdf import PdfReader

        ok_pdf = True
        for p in (rep_pdf, readme_pdf):
            with p.open("rb") as fh:
                ok_pdf &= fh.read(5) == b"%PDF-"
            ok_pdf &= p.stat().st_size > 50000
        report.check(bool(ok_pdf), "both submission PDFs exist, have a %PDF- header and non-trivial size")

        rep_reader = PdfReader(str(rep_pdf))
        readme_reader = PdfReader(str(readme_pdf))
        rep_pages = [" ".join((pg.extract_text() or "").split()) for pg in rep_reader.pages]
        readme_pages = [" ".join((pg.extract_text() or "").split()) for pg in readme_reader.pages]
        rep_norm = " ".join(rep_pages)
        readme_norm = " ".join(readme_pages)
        # Word-exported PDFs may lose spaces between runs ("BiomedicalSignalProcessing");
        # compare tokens after removing all whitespace so layout quirks do not break the check.
        compact = lambda s: "".join(s.split()).lower()
        rep_compact = compact(rep_norm)
        readme_compact = compact(readme_norm)

        req_report = ["Abstract", "1. Introduction", "2. Data and Methods", "3. Results", "4. Discussion",
                      "5. Conclusion", "References", "Data Availability", "0.6687", "0.7621", "0.9403",
                      "0.0895", "47,140", "Figure 1", "Table 1", "Table 3", "Appendix A. Additional tables",
                      "Biomedical Signal Processing", "Student ID", "Project title", "2027-01-04", GITHUB_URL]
        missing = [t for t in req_report if compact(t) not in rep_compact]
        report.check(not missing, f"report PDF text contains {len(req_report)} key section/number/cover tokens" + (f" (missing: {missing[:3]})" if missing else ""))
        req_readme = ["Overview and research question", "How to run", "python -m bmsp all", "0.6687", "0.7621", GITHUB_URL]
        missing = [t for t in req_readme if compact(t) not in readme_compact]
        report.check(not missing, "README PDF text contains the required sections, command, numbers and URL")

        intro_idx = next((i for i, t in enumerate(rep_pages) if compact("1. Introduction") in compact(t)), None)
        ref_idx = next((i for i, t in enumerate(rep_pages) if compact("References") in compact(t)), None)
        body_pages = None if intro_idx is None or ref_idx is None else ref_idx - intro_idx
        report.check(body_pages is not None and 6 <= body_pages <= 10,
                     f"report body spans {body_pages} pages (target 6-10; Abstract through Conclusion, no cover/references/appendix)")
        report.check(len(rep_reader.pages) == 11 and len(readme_reader.pages) == 4,
                     "report PDF has 11 pages and README PDF has 4 pages")

        cl = checklist_path.read_text(encoding="utf-8")
        rows = re.findall(r"^\|\s*(\d+)\s*\|", cl, flags=re.M)
        report.check([int(x) for x in rows] == list(range(1, 14)), "submission-checklist.md has exactly the 13 numbered items")
        report.check(all(t in cl for t in ["PASS", "PENDING", "BLOCKED", "ATTEST", "104095163@qq.com",
                                               "BMSP_Project_StudentID_Name", "Rain Classroom"]),
                     "submission-checklist.md records statuses, email subject/address and Rain Classroom")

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
