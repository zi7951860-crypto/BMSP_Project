"""Classification metrics for the BMSP heartbeat classification project."""
from __future__ import annotations

import numpy as np

CLASS_NAMES = ("N", "S", "V")

# Flat metric columns used by results/cv_results.csv (per class: se, ppv, f1, fpr, support).
CSV_METRIC_COLUMNS = ["accuracy", "macro_f1"] + [
    f"{stat}_{name}" for name in CLASS_NAMES for stat in ("se", "ppv", "f1", "fpr", "support")
]


def metrics_from_confusion(cm) -> dict:
    """Derive per-class Se/PPV/F1/FPR/support, macro-F1, accuracy from a confusion matrix."""
    cm = np.asarray(cm, dtype=np.int64)
    k = len(CLASS_NAMES)
    support = cm.sum(axis=1)
    tp = np.diag(cm)
    pred_pos = cm.sum(axis=0)
    fp = pred_pos - tp
    fn = support - tp
    tn = cm.sum() - tp - fp - fn
    se = np.divide(tp, tp + fn, out=np.zeros(k, dtype=float), where=(tp + fn) > 0)
    ppv = np.divide(tp, tp + fp, out=np.zeros(k, dtype=float), where=(tp + fp) > 0)
    f1 = np.divide(2 * tp, 2 * tp + fp + fn, out=np.zeros(k, dtype=float), where=(2 * tp + fp + fn) > 0)
    fpr = np.divide(fp, fp + tn, out=np.zeros(k, dtype=float), where=(fp + tn) > 0)
    total = int(cm.sum())
    out = {
        "n": total,
        "accuracy": float(tp.sum() / total) if total else 0.0,
        "macro_f1": float(f1.mean()),
        "confusion_matrix": cm.tolist(),
    }
    for i, name in enumerate(CLASS_NAMES):
        out[f"se_{name}"] = float(se[i])
        out[f"ppv_{name}"] = float(ppv[i])
        out[f"f1_{name}"] = float(f1[i])
        out[f"fpr_{name}"] = float(fpr[i])
        out[f"support_{name}"] = int(support[i])
    return out


def classification_metrics(y_true, y_pred) -> dict:
    """Per-class Se/PPV/F1/FPR/support, macro-F1, accuracy and a confusion matrix."""
    y_true = np.asarray(y_true, dtype=np.int64)
    y_pred = np.asarray(y_pred, dtype=np.int64)
    k = len(CLASS_NAMES)
    cm = np.zeros((k, k), dtype=np.int64)
    np.add.at(cm, (y_true, y_pred), 1)
    return metrics_from_confusion(cm)
