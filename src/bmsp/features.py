"""Feature extraction for the BMSP heartbeat classification pipeline (ticket #15).

Per lead (10 features): r_amp, win_max, win_min, qrs_width_ms, qrs_energy,
max_up_slope, max_down_slope, skew, kurtosis, t_amp.  Ten features for each of
the two leads (20 dims) plus five RR-interval features = 25 dimensions.
The window std is 1 by construction after the per-beat z-score and is not used.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .paths import processed_dir as default_processed_dir

FS = 360.0
R_INDEX = 72
QRS_SEARCH = 36   # +/-100 ms around R
T_START = 144     # R + 200 ms
T_STOP = 216      # R + 400 ms

LEAD_FEATURES = [
    "r_amp", "win_max", "win_min", "qrs_width_ms", "qrs_energy",
    "max_up_slope", "max_down_slope", "skew", "kurtosis", "t_amp",
]
RR_FEATURES = ["rr_prev_ms", "rr_next_ms", "rr_ratio", "hr_bpm", "rr_diff_ms"]
FEATURE_NAMES = [f"lead1_{n}" for n in LEAD_FEATURES] + [f"lead2_{n}" for n in LEAD_FEATURES] + RR_FEATURES
N_FEATURES = len(FEATURE_NAMES)


def morphology_features(beats: np.ndarray) -> np.ndarray:
    """(n, 216, 2) z-scored beats -> (n, 20) morphology features."""
    from scipy import stats

    n = beats.shape[0]
    cols: list[np.ndarray] = []
    for lead in range(beats.shape[2]):
        w = beats[:, :, lead].astype(np.float64)
        seg = w[:, R_INDEX - QRS_SEARCH:R_INDEX + QRS_SEARCH]
        abs_seg = np.abs(seg)
        peak = abs_seg.max(axis=1)
        above = abs_seg >= 0.5 * peak[:, None]
        first = above.argmax(axis=1)
        last = above.shape[1] - 1 - above[:, ::-1].argmax(axis=1)
        qrs_width_ms = (last - first + 1) * 1000.0 / FS
        qrs_energy = (seg ** 2).sum(axis=1)
        diff = np.diff(w, axis=1)
        t = w[:, T_START:T_STOP]
        t_amp = t[np.arange(n), np.argmax(np.abs(t), axis=1)]
        cols.extend([
            w[:, R_INDEX], w.max(axis=1), w.min(axis=1), qrs_width_ms, qrs_energy,
            diff.max(axis=1), diff.min(axis=1), stats.skew(w, axis=1), stats.kurtosis(w, axis=1), t_amp,
        ])
    return np.column_stack(cols).astype(np.float32)


def rr_features(rr_prev_ms, rr_next_ms) -> np.ndarray:
    """Five RR-interval features derived from the adjacent beat times."""
    prev = np.asarray(rr_prev_ms, dtype=np.float64)
    nxt = np.asarray(rr_next_ms, dtype=np.float64)
    return np.column_stack([prev, nxt, prev / nxt, 60000.0 / prev, nxt - prev]).astype(np.float32)


def main(args) -> int:
    processed = Path(getattr(args, "processed_dir", None) or default_processed_dir())
    beats_path = processed / "beats.npz"
    if not beats_path.exists():
        print(f"ERROR: {beats_path} not found. Run: python -m bmsp preprocess")
        return 1
    data = np.load(beats_path, allow_pickle=False)
    beats = data["beats"]
    morph = morphology_features(beats)
    rr = rr_features(data["rr_prev_ms"], data["rr_next_ms"])
    X = np.hstack([morph, rr]).astype(np.float32)
    if X.shape != (beats.shape[0], N_FEATURES):
        print(f"ERROR: unexpected feature shape {X.shape}")
        return 1
    y = data["label"]
    np.savez(processed / "features.npz", X=X, feature_names=np.asarray(FEATURE_NAMES),
             y=y, record=data["record"], sample=data["sample"])
    summary = {
        "n_beats": int(X.shape[0]),
        "n_features": int(X.shape[1]),
        "feature_names": FEATURE_NAMES,
        "n_leads": int(beats.shape[2]),
        "window_samples": int(beats.shape[1]),
        "n_nan": int(np.isnan(X).sum()),
        "class_counts": {"N": int((y == 0).sum()), "S": int((y == 1).sum()), "V": int((y == 2).sum())},
        "definitions": {
            "per_lead": "10 features: r_amp, win_max, win_min, qrs_width_ms (half-height width in a +/-100 ms search around R), qrs_energy (sum of squares in the same search region), max_up_slope, max_down_slope (differences of the z-scored window, per sample), skew, kurtosis (scipy.stats), t_amp (signed value at the largest absolute deviation in R+200..400 ms)",
            "rr": "rr_prev_ms, rr_next_ms, rr_ratio=prev/next, hr_bpm=60000/prev, rr_diff_ms=next-prev; adjacent beat samples include dropped boundary beats as neighbours",
            "omitted": "window std is 1 after the per-beat z-score",
        },
    }
    (processed / "features_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {processed / 'features.npz'}")
    print(f"  X shape: {X.shape}; feature names: {len(FEATURE_NAMES)}")
    print(f"  class counts: {summary['class_counts']}; NaN: {summary['n_nan']}")
    return 0
