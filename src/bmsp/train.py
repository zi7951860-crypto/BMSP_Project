"""Ticket #16: three-model baseline + record-grouped 5-fold CV inside DS1 only.

DS2 is never scored here.  All metrics are computed from out-of-fold predictions
on the primary DS1 records (23 records, 52,688 beats) with the folds defined in
splits/splits.json.  The main model (RandomForest) and its configuration are
chosen by pooled out-of-fold macro-F1.
"""
from __future__ import annotations

import csv
import json
import time
from pathlib import Path

import numpy as np

from .metrics import CLASS_NAMES, CSV_METRIC_COLUMNS, classification_metrics
from .paths import processed_dir as default_processed_dir, results_dir as default_results_dir, splits_path as default_splits_path

SEED = 42
MODEL_NAMES = ("random_forest", "hist_gradient_boosting", "logistic_regression")
MAIN_MODEL = "random_forest"


def candidate_configs() -> list[dict]:
    """Small hyper-parameter grid fixed before any CV result was seen."""
    out: list[dict] = []
    n = 0
    for estimators in (200, 400):
        for depth in (None, 24):
            n += 1
            out.append({"config_id": f"rf_{n:02d}", "model": "random_forest",
                        "params": {"n_estimators": estimators, "max_depth": depth}})
    n = 0
    for lr in (0.05, 0.1):
        for it in (200, 400):
            n += 1
            out.append({"config_id": f"hgb_{n:02d}", "model": "hist_gradient_boosting",
                        "params": {"learning_rate": lr, "max_iter": it}})
    n = 0
    for alpha in (0.1, 1.0, 10.0):
        n += 1
        out.append({"config_id": f"lr_{n:02d}", "model": "logistic_regression",
                    "params": {"alpha": alpha}})
    return out


def build_model(model_name: str, params: dict):
    """Instantiate an unfitted estimator implementing the agreed pipeline."""
    from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler

    if model_name == "random_forest":
        return RandomForestClassifier(class_weight="balanced", random_state=SEED, n_jobs=-1, **params)
    if model_name == "hist_gradient_boosting":
        return HistGradientBoostingClassifier(class_weight="balanced", random_state=SEED,
                                             early_stopping=False, **params)
    if model_name == "logistic_regression":
        return Pipeline([
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(class_weight="balanced", random_state=SEED,
                                      solver="lbfgs", max_iter=2000, **params)),
        ])
    raise ValueError(f"unknown model: {model_name}")


def run_cv(processed_dir: Path, splits_path: Path, out_dir: Path) -> dict:
    data = np.load(processed_dir / "features.npz", allow_pickle=False)
    X = data["X"]
    y = data["y"].astype(np.int64)
    record = np.array([str(x) for x in data["record"]])
    sample = data["sample"].astype(np.int64)
    splits = json.loads(splits_path.read_text(encoding="utf-8"))
    ds1 = set(splits["primary"]["DS1"])
    ds2 = set(splits["primary"]["DS2"])
    folds = list(splits["cv_folds"])

    mask = np.isin(record, sorted(ds1))
    X1 = X[mask]
    y1 = y[mask]
    r1 = record[mask]
    s1 = sample[mask]
    row_index = np.flatnonzero(mask)
    if np.isin(r1, sorted(ds2)).any():
        raise AssertionError("DS2 rows leaked into the CV slice")
    if len(y1) == 0:
        raise AssertionError("empty DS1 slice")

    configs = candidate_configs()
    configs_out: list[dict] = []
    oof_preds: dict[str, np.ndarray] = {}
    csv_rows: list[dict] = []

    for cfg in configs:
        t0 = time.time()
        model_name = cfg["model"]
        oof = np.full(len(y1), -1, dtype=np.int8)
        per_fold: list[dict] = []
        for fold in folds:
            val_mask = np.isin(r1, fold["validation"])
            train_mask = np.isin(r1, fold["training"])
            if not val_mask.any() or not train_mask.any():
                raise AssertionError(f"empty fold split in fold {fold['fold']}")
            model = build_model(model_name, cfg["params"])
            model.fit(X1[train_mask], y1[train_mask])
            pred = np.asarray(model.predict(X1[val_mask]), dtype=np.int8)
            oof[val_mask] = pred
            fm = classification_metrics(y1[val_mask], pred)
            fm["fold"] = int(fold["fold"])
            fm["n_train"] = int(train_mask.sum())
            fm["n_val"] = int(val_mask.sum())
            per_fold.append(fm)
            row = {
                "model": model_name,
                "config_id": cfg["config_id"],
                "params": json.dumps(cfg["params"], sort_keys=True),
                "fold": int(fold["fold"]),
                "n_train": int(train_mask.sum()),
                "n_val": int(val_mask.sum()),
            }
            for key in CSV_METRIC_COLUMNS:
                row[key] = fm[key]
            csv_rows.append(row)
        if (oof < 0).any():
            raise AssertionError(f"{cfg['config_id']}: some DS1 rows got no out-of-fold prediction")
        pooled = classification_metrics(y1, oof)
        elapsed = round(time.time() - t0, 1)
        config_out = {
            "model": model_name,
            "config_id": cfg["config_id"],
            "params": cfg["params"],
            "per_fold": per_fold,
            "pooled": pooled,
        }
        configs_out.append(config_out)
        oof_preds[cfg["config_id"]] = oof
        print(f"{cfg['config_id']} {model_name} {cfg['params']} -> pooled macro-F1 {pooled['macro_f1']:.4f}, "
              f"accuracy {pooled['accuracy']:.4f}, seconds {elapsed}", flush=True)

    best_by_model: dict[str, str] = {}
    for model_name in MODEL_NAMES:
        subset = [c for c in configs_out if c["model"] == model_name]
        best = max(subset, key=lambda c: c["pooled"]["macro_f1"])
        best_by_model[model_name] = best["config_id"]

    selected = next(c for c in configs_out if c["config_id"] == best_by_model[MAIN_MODEL])
    selected_summary = {
        "model": selected["model"],
        "config_id": selected["config_id"],
        "params": selected["params"],
        "selection_metric": "pooled_oof_macro_f1",
        "pooled_macro_f1": selected["pooled"]["macro_f1"],
        "pooled_accuracy": selected["pooled"]["accuracy"],
        "reason": "highest pooled out-of-fold macro-F1 among the RandomForest grid; the main model is RandomForest by ticket #2",
    }

    folds_meta = []
    for fold in folds:
        vm = np.isin(r1, fold["validation"])
        tm = np.isin(r1, fold["training"])
        folds_meta.append({
            "fold": int(fold["fold"]),
            "validation": list(fold["validation"]),
            "training": list(fold["training"]),
            "n_val": int(vm.sum()),
            "n_train": int(tm.sum()),
        })

    metrics_json = {
        "ticket": 16,
        "seed": SEED,
        "class_names": list(CLASS_NAMES),
        "selection_metric": "pooled_oof_macro_f1",
        "n_ds1_rows": int(len(y1)),
        "n_ds2_rows": int(len(y) - len(y1)),
        "ds2_used": False,
        "ds1_records": sorted(ds1),
        "n_folds": len(folds),
        "folds": folds_meta,
        "configs": configs_out,
        "best_by_model": best_by_model,
        "selected_config": selected_summary,
    }

    out_dir.mkdir(parents=True, exist_ok=True)
    with (out_dir / "cv_results.csv").open("w", encoding="utf-8", newline="") as fh:
        cols = ["model", "config_id", "params", "fold", "n_train", "n_val"] + CSV_METRIC_COLUMNS
        writer = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        writer.writeheader()
        writer.writerows(csv_rows)
    (out_dir / "cv_metrics.json").write_text(json.dumps(metrics_json, indent=2) + "\n", encoding="utf-8")
    (out_dir / "selected_config.json").write_text(json.dumps(selected_summary, indent=2) + "\n", encoding="utf-8")

    arrays = {"y_true": y1.astype(np.int8), "record": r1, "sample": s1, "row_index": row_index.astype(np.int64)}
    for model_name in MODEL_NAMES:
        arrays[f"pred_{model_name}"] = oof_preds[best_by_model[model_name]]
    np.savez_compressed(out_dir / "cv_oof.npz", **arrays)

    print("")
    print(f"CV rows written: {len(csv_rows)} ({len(configs)} configs x {len(folds)} folds)")
    for model_name in MODEL_NAMES:
        best_id = best_by_model[model_name]
        b = next(c for c in configs_out if c["config_id"] == best_id)
        print(f"best {model_name}: {best_id} {b['params']} macro-F1 {b['pooled']['macro_f1']:.4f}")
    print(f"selected main config: {selected['config_id']} {selected['params']} (pooled macro-F1 {selected['pooled']['macro_f1']:.4f})")
    return metrics_json


def main(args) -> int:
    processed_dir = Path(getattr(args, "processed_dir", None) or default_processed_dir())
    splits_path = Path(getattr(args, "splits", None) or default_splits_path())
    out_dir = Path(getattr(args, "out_dir", None) or default_results_dir())
    try:
        run_cv(processed_dir, splits_path, out_dir)
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: train failed: {exc}")
        return 1
    return 0
