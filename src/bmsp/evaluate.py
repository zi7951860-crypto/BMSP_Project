"""Ticket #17: final evaluation on the locked primary DS2 set and supporting analyses.

Steps: retrain the selected configurations on all of primary DS1, score primary DS2
once, compare the three models, run morphology/RR and lead ablations, compute
record-level bootstrap 95% CIs, per-record error analysis, and the original
22/22 de Chazal split comparison.  Writes results/final_metrics.json,
results/ds2_predictions.npz, CSV tables, results/tables.md and figures/.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

from .metrics import CLASS_NAMES, classification_metrics, metrics_from_confusion
from .paths import (figures_dir as default_figures_dir, processed_dir as default_processed_dir,
                    results_dir as default_results_dir, splits_path as default_splits_path)
from .train import MAIN_MODEL, MODEL_NAMES, build_model

SEED = 42
N_BOOT = 1000

DE_CHAZAL_REFERENCE = {
    "SVEB": {"se": 0.759, "ppv": 0.385, "fpr": 0.047},
    "VEB": {"se": 0.777, "ppv": 0.819, "fpr": 0.012},
    "source": "de Chazal, O'Dwyer & Reilly (2004), IEEE TBME 51(7):1196-1206; PubMed abstract PMID 15248536",
    "note": "5-class AAMI, two leads, original DS1/DS2 split. Our rows are 3-class N/S/V on the same original split; not directly comparable.",
}

COMPARABILITY_NOTES = [
    "Class set: ours is 3-class N/S/V; de Chazal 2004 reports 5-class AAMI (N/S/V/F/Q).",
    "Split: our primary split moves record 202 from DS2 to DS1 (DS1 23 / DS2 21); the original 22/22 split (201 in DS1, 202 in DS2 - same subject) is reported only as an appendix comparison.",
    "Features: ours 25 handcrafted morphology + RR-interval features; de Chazal used ECG morphology, heartbeat-interval and RR-interval feature sets.",
    "Classifier: ours RandomForest rf_04 (n_estimators=400, max_depth=24); theirs a statistical classifier (weighted linear discriminant per secondary sources).",
    "Preprocessing: ours 0.5-40 Hz zero-phase Butterworth, R-200..+400 ms (216 samples at 360 Hz), per-beat per-lead z-score.",
    "Both include the first five minutes of each record (no learning-period exclusion).",
    "Primary results use the corrected split; the literature numbers were obtained on the original split. Do not compare them directly.",
]


def _bootstrap_ci(y_true, y_pred, record, n_boot: int = N_BOOT, seed: int = SEED) -> dict:
    """Record-level percentile bootstrap 95% CIs for per-class Se/PPV/F1/FPR (+ macro-F1, accuracy)."""
    y_true = np.asarray(y_true, dtype=np.int64)
    y_pred = np.asarray(y_pred, dtype=np.int64)
    recs = sorted(set(map(str, record)))
    idx_map = {r: i for i, r in enumerate(recs)}
    rec_idx = np.array([idx_map[str(r)] for r in record], dtype=np.int64)
    counts = np.zeros((len(recs), 3, 3), dtype=np.int64)
    for i in range(len(recs)):
        m = rec_idx == i
        counts[i] = np.bincount(y_true[m] * 3 + y_pred[m], minlength=9).reshape(3, 3)
    rng = np.random.default_rng(seed)
    draws = rng.integers(0, len(recs), size=(n_boot, len(recs)))
    keys = ["accuracy", "macro_f1"] + [f"{stat}_{name}" for name in CLASS_NAMES for stat in ("se", "ppv", "f1", "fpr")]
    vals = {k: np.empty(n_boot, dtype=float) for k in keys}
    for b in range(n_boot):
        cm = counts[draws[b]].sum(axis=0)
        met = metrics_from_confusion(cm)
        for k in keys:
            vals[k][b] = met[k]
    ci = {k: [float(np.percentile(vals[k], 2.5)), float(np.percentile(vals[k], 97.5))] for k in keys}
    return {"n_boot": n_boot, "seed": seed, "unit": "record",
            "method": "percentile bootstrap (2.5, 97.5); each resample draws 21 DS2 records with replacement and pools all their beats",
            "ci_95": ci}


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def _fmt_ci(point: float, ci: list[float]) -> str:
    return f"{point:.4f} ({ci[0]:.4f}-{ci[1]:.4f})"


def run_evaluation(processed_dir: Path, splits_path: Path, results_dir: Path, figures_dir: Path) -> dict:
    data = np.load(processed_dir / "features.npz", allow_pickle=False)
    X = data["X"]
    y = data["y"].astype(np.int64)
    record = np.array([str(x) for x in data["record"]])
    sample = data["sample"].astype(np.int64)
    feature_names = [str(x) for x in data["feature_names"]]

    splits = json.loads(splits_path.read_text(encoding="utf-8"))
    cv = json.loads((results_dir / "cv_metrics.json").read_text(encoding="utf-8"))
    sel = json.loads((results_dir / "selected_config.json").read_text(encoding="utf-8"))
    cfg_by_id = {c["config_id"]: c for c in cv["configs"]}

    main_model = sel["model"]
    main_cfg_id = sel["config_id"]
    main_params = sel["params"]
    if main_model != MAIN_MODEL:
        raise AssertionError("selected model is not the pre-registered main model")

    ds1 = list(splits["primary"]["DS1"]); ds2 = list(splits["primary"]["DS2"])
    ods1 = list(splits["original_de_chazal"]["DS1"]); ods2 = list(splits["original_de_chazal"]["DS2"])
    m_ds1 = np.isin(record, ds1); m_ds2 = np.isin(record, ds2)
    o_ds1 = np.isin(record, ods1); o_ds2 = np.isin(record, ods2)
    if (m_ds1 & m_ds2).any() or (o_ds1 & o_ds2).any():
        raise AssertionError("overlapping split masks")

    idx_full = list(range(len(feature_names)))
    idx_morph = [i for i, n in enumerate(feature_names) if n.startswith("lead1_") or n.startswith("lead2_")]
    idx_rr = [i for i, n in enumerate(feature_names) if i not in idx_morph]
    idx_lead1 = [i for i, n in enumerate(feature_names) if n.startswith("lead1_") or i in idx_rr]
    idx_lead2 = [i for i, n in enumerate(feature_names) if n.startswith("lead2_") or i in idx_rr]

    def fit_predict(model_name: str, params: dict, idx: list[int], train_mask, test_mask):
        model = build_model(model_name, params)
        model.fit(X[train_mask][:, idx], y[train_mask])
        return np.asarray(model.predict(X[test_mask][:, idx]), dtype=np.int8)

    # --- main model on primary DS1 -> primary DS2 (one formal evaluation) ---
    main_pred = fit_predict(main_model, main_params, idx_full, m_ds1, m_ds2)
    main_metrics = classification_metrics(y[m_ds2], main_pred)
    main_boot = _bootstrap_ci(y[m_ds2], main_pred, record[m_ds2])

    comparison = []
    comparison_preds = {}
    for model_name in MODEL_NAMES:
        if model_name == main_model:
            continue
        cid = cv["best_by_model"][model_name]
        params = cfg_by_id[cid]["params"]
        pred = fit_predict(model_name, params, idx_full, m_ds1, m_ds2)
        comparison_preds[model_name] = pred
        comparison.append({
            "model": model_name,
            "config_id": cid,
            "params": params,
            "metrics": classification_metrics(y[m_ds2], pred),
            "bootstrap": _bootstrap_ci(y[m_ds2], pred, record[m_ds2]),
        })

    ablation_specs = [
        ("morphology_plus_rr", "Full (25)", "morphology + RR (all 25 features)", idx_full),
        ("morphology_only", "Morphology only (20)", "morphology only (lead1_* + lead2_*)", idx_morph),
        ("lead1_only", "Lead1 only (15)", "lead1_* + rr_* (single lead + RR)", idx_lead1),
        ("lead2_only", "Lead2 only (15)", "lead2_* + rr_* (single lead + RR)", idx_lead2),
    ]
    ablations = []
    ablation_preds = {}
    for name, label, desc, idx in ablation_specs:
        if name == "morphology_plus_rr":
            pred = main_pred; met = main_metrics; boot = main_boot
        else:
            pred = fit_predict(main_model, main_params, idx, m_ds1, m_ds2)
            met = classification_metrics(y[m_ds2], pred)
            boot = _bootstrap_ci(y[m_ds2], pred, record[m_ds2])
            ablation_preds[name] = pred
        ablations.append({
            "name": name, "label": label, "description": desc,
            "model": main_model, "config_id": main_cfg_id, "params": main_params,
            "n_features": len(idx), "feature_names": [feature_names[i] for i in idx],
            "metrics": met, "bootstrap": boot,
        })

    # --- original 22/22 de Chazal split, appendix comparison ---
    orig_pred = fit_predict(main_model, main_params, idx_full, o_ds1, o_ds2)
    orig_metrics = classification_metrics(y[o_ds2], orig_pred)

    # --- per-record error analysis on primary DS2 ---
    recs_test = sorted(set(map(str, record[m_ds2])))
    y_test = y[m_ds2]
    r_test = record[m_ds2]
    per_record = []
    for rec in recs_test:
        mm = r_test == rec
        met = classification_metrics(y_test[mm], main_pred[mm])
        errors = int((main_pred[mm] != y_test[mm]).sum())
        per_record.append({
            "record": rec, "n": int(mm.sum()), "errors": errors,
            "error_rate": float(errors / int(mm.sum())),
            "se_N": met["se_N"], "se_S": met["se_S"], "se_V": met["se_V"],
            "f1_N": met["f1_N"], "f1_S": met["f1_S"], "f1_V": met["f1_V"],
            "support_N": met["support_N"], "support_S": met["support_S"], "support_V": met["support_V"],
        })
    cm = np.asarray(main_metrics["confusion_matrix"], dtype=np.int64)
    pairs = [{"true": CLASS_NAMES[i], "pred": CLASS_NAMES[j], "count": int(cm[i, j])}
             for i in range(3) for j in range(3) if i != j and cm[i, j] > 0]
    pairs.sort(key=lambda d: -d["count"])
    worst = sorted(per_record, key=lambda d: (-d["error_rate"], -d["errors"], d["record"]))[:5]
    overall_error_rate = 1.0 - main_metrics["accuracy"]

    # --- final_metrics.json ---
    def _split_block(train_recs, test_recs, mtr, mte):
        return {
            "train_records": list(train_recs), "test_records": list(test_recs),
            "n_train": int(mtr.sum()), "n_test": int(mte.sum()),
            "train_class_counts": {"N": int((y[mtr] == 0).sum()), "S": int((y[mtr] == 1).sum()), "V": int((y[mtr] == 2).sum())},
            "test_class_counts": {"N": int((y[mte] == 0).sum()), "S": int((y[mte] == 1).sum()), "V": int((y[mte] == 2).sum())},
        }

    final = {
        "ticket": 17,
        "seed": SEED,
        "class_names": list(CLASS_NAMES),
        "evaluation": {"ds2_evaluation_count": 1,
                       "note": "Primary DS2 was scored once, after model selection on DS1 CV only (ticket #16). No tuning or threshold selection used DS2."},
        "splits": {"primary": _split_block(ds1, ds2, m_ds1, m_ds2),
                   "original": _split_block(ods1, ods2, o_ds1, o_ds2)},
        "main": {
            "model": main_model, "config_id": main_cfg_id, "params": main_params,
            "train_n": int(m_ds1.sum()), "test_n": int(m_ds2.sum()),
            "metrics": main_metrics, "bootstrap": main_boot,
        },
        "comparison_models": comparison,
        "ablations": ablations,
        "original_split": {
            "description": "Original de Chazal 22/22 split: DS1 includes 201, DS2 includes 202 (same subject); appendix comparison only.",
            "model": main_model, "config_id": main_cfg_id, "params": main_params,
            "n_train": int(o_ds1.sum()), "n_test": int(o_ds2.sum()),
            "metrics": orig_metrics,
            "reference_de_chazal_2004_abstract": DE_CHAZAL_REFERENCE,
            "comparability_notes": COMPARABILITY_NOTES,
        },
        "error_analysis": {
            "confusion_matrix": cm.tolist(),
            "top_confusion_pairs": pairs,
            "worst_records": worst,
            "per_record_file": "results/per_record_errors.csv",
            "overall_error_rate": overall_error_rate,
            "by_lead_note": "lead1_only and lead2_only ablations compare single-lead variants",
        },
    }

    results_dir.mkdir(parents=True, exist_ok=True)
    (results_dir / "final_metrics.json").write_text(json.dumps(final, indent=2) + "\n", encoding="utf-8")

    # --- predictions ---
    arrays = {"y_true": y_test.astype(np.int8), "record": r_test, "sample": sample[m_ds2],
              "row_index": np.flatnonzero(m_ds2).astype(np.int64), "pred_random_forest": main_pred}
    for m in MODEL_NAMES:
        if m != main_model:
            arrays[f"pred_{m}"] = comparison_preds[m]
    for name, pred in ablation_preds.items():
        arrays[f"pred_ablation_{name}"] = pred
    np.savez_compressed(results_dir / "ds2_predictions.npz", **arrays)
    np.savez_compressed(results_dir / "original_split_predictions.npz",
                        y_true=y[o_ds2].astype(np.int8), record=record[o_ds2], sample=sample[o_ds2],
                        row_index=np.flatnonzero(o_ds2).astype(np.int64), pred_random_forest=orig_pred)

    # --- per-record CSV ---
    _write_csv(results_dir / "per_record_errors.csv",
               ["record", "n", "errors", "error_rate", "se_N", "se_S", "se_V", "f1_N", "f1_S", "f1_V", "support_N", "support_S", "support_V"],
               per_record)

    # --- tables ---
    t1_rows = []
    for label, recs, mask in [("primary DS1", ds1, m_ds1), ("primary DS2", ds2, m_ds2),
                              ("original DS1", ods1, o_ds1), ("original DS2", ods2, o_ds2)]:
        c = np.bincount(y[mask], minlength=3)
        t1_rows.append({"split": label, "records": len(recs), "beats": int(mask.sum()),
                        "N": int(c[0]), "S": int(c[1]), "V": int(c[2])})
    _write_csv(results_dir / "table1_dataset_splits.csv", ["split", "records", "beats", "N", "S", "V"], t1_rows)

    ci = main_boot["ci_95"]
    t2_rows = []
    for cls in CLASS_NAMES:
        t2_rows.append({
            "class": cls, "support": main_metrics[f"support_{cls}"],
            "se": main_metrics[f"se_{cls}"], "se_lo": ci[f"se_{cls}"][0], "se_hi": ci[f"se_{cls}"][1],
            "ppv": main_metrics[f"ppv_{cls}"], "ppv_lo": ci[f"ppv_{cls}"][0], "ppv_hi": ci[f"ppv_{cls}"][1],
            "f1": main_metrics[f"f1_{cls}"], "f1_lo": ci[f"f1_{cls}"][0], "f1_hi": ci[f"f1_{cls}"][1],
            "fpr": main_metrics[f"fpr_{cls}"], "fpr_lo": ci[f"fpr_{cls}"][0], "fpr_hi": ci[f"fpr_{cls}"][1],
        })
    _write_csv(results_dir / "table2_main_results.csv", list(t2_rows[0].keys()), t2_rows)
    t2o_rows = [{"metric": "accuracy", "value": main_metrics["accuracy"], "ci_lo": ci["accuracy"][0], "ci_hi": ci["accuracy"][1]},
                {"metric": "macro_f1", "value": main_metrics["macro_f1"], "ci_lo": ci["macro_f1"][0], "ci_hi": ci["macro_f1"][1]}]
    _write_csv(results_dir / "table2_overall.csv", ["metric", "value", "ci_lo", "ci_hi"], t2o_rows)

    t3_rows = []
    for m, entry in [(main_model, {"config_id": main_cfg_id, "metrics": main_metrics})] + [(c["model"], c) for c in comparison]:
        met = entry["metrics"]
        t3_rows.append({"variant": "model: " + m, "model": m, "config_id": entry["config_id"], "n_features": 25,
                        "macro_f1": met["macro_f1"], "accuracy": met["accuracy"], "f1_N": met["f1_N"], "f1_S": met["f1_S"], "f1_V": met["f1_V"],
                        "se_S": met["se_S"], "ppv_S": met["ppv_S"], "se_V": met["se_V"], "ppv_V": met["ppv_V"]})
    for a in ablations:
        met = a["metrics"]
        t3_rows.append({"variant": "ablation: " + a["name"], "model": a["model"], "config_id": a["config_id"], "n_features": a["n_features"],
                        "macro_f1": met["macro_f1"], "accuracy": met["accuracy"], "f1_N": met["f1_N"], "f1_S": met["f1_S"], "f1_V": met["f1_V"],
                        "se_S": met["se_S"], "ppv_S": met["ppv_S"], "se_V": met["se_V"], "ppv_V": met["ppv_V"]})
    _write_csv(results_dir / "table3_models_ablations.csv", list(t3_rows[0].keys()), t3_rows)

    ref = {"S": {"se": 0.759, "ppv": 0.385, "fpr": 0.047}, "V": {"se": 0.777, "ppv": 0.819, "fpr": 0.012}}
    ta_rows = []
    for cls in CLASS_NAMES:
        for stat in ("se", "ppv", "fpr"):
            ta_rows.append({"class": cls, "metric": stat, "ours_original_22_22": orig_metrics[f"{stat}_{cls}"],
                            "de_chazal_2004_abstract": ref.get(cls, {}).get(stat, "")})
    _write_csv(results_dir / "tableA1_original_split.csv", ["class", "metric", "ours_original_22_22", "de_chazal_2004_abstract"], ta_rows)

    # --- tables.md ---
    lines = ["# Generated tables (ticket #17)", "",
             "Produced by `python -m bmsp evaluate` from `results/final_metrics.json`.", "",
             "## Table 1. Dataset and splits", "",
             "| Split | Records | Beats | N | S | V |", "|---|---:|---:|---:|---:|---:|"]
    for r in t1_rows:
        lines.append(f"| {r['split']} | {r['records']} | {r['beats']:,} | {r['N']:,} | {r['S']:,} | {r['V']:,} |")
    lines += ["", "## Table 2. Main results on primary DS2 (RandomForest rf_04; 95% record-bootstrap CI)", "",
              "| Class | Support | Se (95% CI) | PPV (95% CI) | F1 (95% CI) | FPR (95% CI) |", "|---|---:|---|---|---|---|"]
    for cls in CLASS_NAMES:
        lines.append(f"| {cls} | {main_metrics[f'support_{cls}']:,} | "
                     f"{_fmt_ci(main_metrics[f'se_{cls}'], ci[f'se_{cls}'])} | "
                     f"{_fmt_ci(main_metrics[f'ppv_{cls}'], ci[f'ppv_{cls}'])} | "
                     f"{_fmt_ci(main_metrics[f'f1_{cls}'], ci[f'f1_{cls}'])} | "
                     f"{_fmt_ci(main_metrics[f'fpr_{cls}'], ci[f'fpr_{cls}'])} |")
    lines += ["", f"Macro-F1 = {_fmt_ci(main_metrics['macro_f1'], ci['macro_f1'])}; accuracy = {_fmt_ci(main_metrics['accuracy'], ci['accuracy'])}.", "",
              "## Table 3. Model comparison and feature-set ablations (DS2)", "",
              "| Variant | Features | Macro-F1 | Accuracy | F1 N | F1 S | F1 V |", "|---|---:|---:|---:|---:|---:|---:|"]
    for r in t3_rows:
        lines.append(f"| {r['variant']} | {r['n_features']} | {r['macro_f1']:.4f} | {r['accuracy']:.4f} | {r['f1_N']:.4f} | {r['f1_S']:.4f} | {r['f1_V']:.4f} |")
    lines += ["", "## Table A1. Original 22/22 split (appendix comparison)", "",
              "| Class | Metric | Ours (3-class, original 22/22) | de Chazal 2004 abstract (5-class) |", "|---|---|---:|---:|"]
    for r in ta_rows:
        rv = r["de_chazal_2004_abstract"]
        rv_s = "" if rv == "" else f"{rv:.4f}"
        lines.append(f"| {r['class']} | {r['metric']} | {r['ours_original_22_22']:.4f} | {rv_s} |")
    lines += ["", "## Table A2. Comparability notes", ""] + [f"- {n}" for n in COMPARABILITY_NOTES]
    (results_dir / "tables.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # --- figures ---
    from . import plots

    figures_dir.mkdir(parents=True, exist_ok=True)
    plots.plot_confusion_matrix(main_metrics["confusion_matrix"], CLASS_NAMES, figures_dir / "fig1_confusion_matrix.png", main_metrics["n"])
    label_map = {"random_forest": "RandomForest (main)", "hist_gradient_boosting": "HistGradientBoosting", "logistic_regression": "LogisticRegression"}
    model_entries = [(label_map[main_model], main_metrics)] + [(label_map[c["model"]], c["metrics"]) for c in comparison]
    ablation_entries = [(a["label"], a["metrics"]) for a in ablations]
    plots.plot_model_comparison_and_ablation(model_entries, ablation_entries, figures_dir / "fig2_model_comparison_ablation.png")
    plots.plot_per_record_error_rates(per_record, figures_dir / "fig3_per_record_error_rate.png", overall_error_rate)

    # --- console summary ---
    print("Final evaluation on primary DS2: n =", int(m_ds2.sum()), "records =", len(recs_test))
    print(f"main {main_cfg_id} {main_params}: macro-F1 {main_metrics['macro_f1']:.4f}, accuracy {main_metrics['accuracy']:.4f}")
    for cls in CLASS_NAMES:
        print(f"  {cls}: Se {main_metrics['se_' + cls]:.4f} PPV {main_metrics['ppv_' + cls]:.4f} F1 {main_metrics['f1_' + cls]:.4f} support {main_metrics['support_' + cls]}")
    for c in comparison:
        print(f"comparison {c['config_id']} {c['model']}: macro-F1 {c['metrics']['macro_f1']:.4f}")
    for a in ablations:
        print(f"ablation {a['name']} ({a['n_features']}): macro-F1 {a['metrics']['macro_f1']:.4f}")
    print(f"original 22/22 split: n_test {int(o_ds2.sum())}; macro-F1 {orig_metrics['macro_f1']:.4f}, accuracy {orig_metrics['accuracy']:.4f}")
    print("wrote final_metrics.json, ds2_predictions.npz, tables, figures/")
    return final


def main(args) -> int:
    processed_dir = Path(getattr(args, "processed_dir", None) or default_processed_dir())
    splits_path = Path(getattr(args, "splits", None) or default_splits_path())
    results_dir = Path(getattr(args, "results_dir", None) or default_results_dir())
    figures_dir = Path(getattr(args, "figures_dir", None) or default_figures_dir())
    try:
        run_evaluation(processed_dir, splits_path, results_dir, figures_dir)
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: evaluation failed: {exc}")
        return 1
    return 0
