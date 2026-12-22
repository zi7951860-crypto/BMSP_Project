"""Figures for the BMSP final evaluation (ticket #17)."""
from __future__ import annotations

import os
import tempfile
from pathlib import Path

import numpy as np

# Use a writable Matplotlib cache directory; avoids a read-only ~/.matplotlib font cache warning.
os.environ.setdefault("MPLCONFIGDIR", str(Path(__file__).resolve().parents[2] / ".scratch" / "mplconfig"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def _save(fig, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def plot_confusion_matrix(cm, class_names, path: Path, n: int) -> None:
    cm = np.asarray(cm, dtype=np.int64)
    k = len(class_names)
    fig, ax = plt.subplots(figsize=(5.8, 5.0))
    im = ax.imshow(cm, cmap="Blues")
    for i in range(k):
        for j in range(k):
            val = int(cm[i, j])
            frac = 100.0 * val / max(1, int(cm[i].sum()))
            color = "white" if val > 0.55 * cm.max() else "black"
            ax.text(j, i, f"{val:,}\n({frac:.1f}%)", ha="center", va="center", fontsize=10, color=color)
    ax.set_xticks(range(k))
    ax.set_yticks(range(k))
    ax.set_xticklabels(class_names)
    ax.set_yticklabels(class_names)
    ax.set_xlabel("Predicted label")
    ax.set_ylabel("True label")
    ax.set_title(f"Figure 1. Confusion matrix, primary DS2\n(21 records, {n:,} beats)", fontsize=11)
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04).set_label("Beats")
    _save(fig, path)


def plot_model_comparison_and_ablation(model_entries, ablation_entries, path: Path) -> None:
    """model_entries / ablation_entries: list of (display label, metrics dict)."""
    keys = ["macro_f1", "f1_S", "f1_V"]
    colors = ["#4C72B0", "#DD8452", "#55A868"]
    legend_labels = ["Macro-F1", "F1 (S)", "F1 (V)"]
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2))
    for ax, entries, title in (
        (axes[0], model_entries, "Model comparison (DS2)"),
        (axes[1], ablation_entries, "Ablation (DS2, RandomForest rf_04)"),
    ):
        x = np.arange(len(entries))
        width = 0.26
        for j, (key, color, lab) in enumerate(zip(keys, colors, legend_labels)):
            vals = [float(m[key]) for _, m in entries]
            ax.bar(x + (j - 1) * width, vals, width, color=color, label=lab)
        ax.set_xticks(x)
        ax.set_xticklabels([name for name, _ in entries], fontsize=8.5, rotation=20, ha="right")
        ax.set_ylim(0.0, 1.0)
        ax.set_ylabel("Score")
        ax.set_title(title, fontsize=11)
        ax.grid(axis="y", alpha=0.25)
        ax.legend(fontsize=8, loc="upper right")
    fig.suptitle("Figure 2. Model comparison and feature-set ablation", fontsize=12)
    fig.tight_layout()
    _save(fig, path)


def plot_per_record_error_rates(per_record, path: Path, overall_error_rate: float) -> None:
    rows = sorted(per_record, key=lambda r: str(r["record"]))
    x = np.arange(len(rows))
    heights = [100.0 * float(r["error_rate"]) for r in rows]
    fig, ax = plt.subplots(figsize=(12.0, 4.6))
    ax.bar(x, heights, color="#4C72B0")
    ax.axhline(100.0 * overall_error_rate, color="#C44E52", linestyle="--", linewidth=1.2,
               label=f"overall error rate {100.0 * overall_error_rate:.2f}%")
    ax.set_xticks(x)
    ax.set_xticklabels([str(r["record"]) for r in rows], fontsize=8.5)
    ax.set_xlabel("DS2 record")
    ax.set_ylabel("Error rate (%)")
    ax.set_title("Figure 3. Per-record error rate (primary DS2, RandomForest rf_04)", fontsize=11)
    ax.legend(fontsize=8)
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    _save(fig, path)
