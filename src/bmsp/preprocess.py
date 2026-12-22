"""Preprocessing for the BMSP heartbeat classification pipeline (ticket #15).

- de Chazal 2004 AAMI label mapping (labels.py); primary task uses N / S / V.
- drop the first and last beat annotation of each record (88 beats in total).
- 0.5-40 Hz zero-phase Butterworth band-pass over the whole record.
- beat window: R-200 ms to R+400 ms (216 samples at 360 Hz, R at index 72).
- per-beat, per-lead z-score.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import numpy as np

from . import labels
from .paths import data_dir as default_data_dir, processed_dir as default_processed_dir, splits_path as default_splits_path

FS = 360.0
FILTER_ORDER = 3
LOW_HZ = 0.5
HIGH_HZ = 40.0
PRE_MS = 200
POST_MS = 400
PRE_SAMPLES = int(round(PRE_MS * FS / 1000.0))   # 72
POST_SAMPLES = int(round(POST_MS * FS / 1000.0))  # 144
WINDOW_SAMPLES = PRE_SAMPLES + POST_SAMPLES       # 216
R_INDEX = PRE_SAMPLES                              # 72


def bandpass(signal: np.ndarray) -> np.ndarray:
    """0.5-40 Hz zero-phase Butterworth band-pass over time (axis 0)."""
    from scipy.signal import butter, sosfiltfilt

    sos = butter(FILTER_ORDER, [LOW_HZ, HIGH_HZ], btype="bandpass", fs=FS, output="sos")
    return sosfiltfilt(sos, signal, axis=0)


def _class_counts(counter: Counter) -> dict[str, int]:
    return {name: int(counter.get(name, 0)) for name in labels.ALL_CLASSES}


def process_all(data_dir: Path, out_dir: Path) -> dict:
    """Run preprocessing for all 44 records and write beats.npz + summary."""
    import wfdb

    splits = json.loads(default_splits_path().read_text(encoding="utf-8"))
    records = list(splits["records"])
    out_dir.mkdir(parents=True, exist_ok=True)

    beats_chunks: list[np.ndarray] = []
    label_chunks: list[int] = []
    record_chunks: list[str] = []
    sample_chunks: list[int] = []
    rr_prev_chunks: list[float] = []
    rr_next_chunks: list[float] = []

    counts_all: Counter = Counter()
    counts_boundary: Counter = Counter()
    counts_after: Counter = Counter()

    for rec in records:
        ann = wfdb.read_annotations(str(data_dir / f"{rec}.atr"))
        obj = wfdb.rdrecord(str(data_dir / rec))
        if abs(float(obj.fs) - FS) > 1e-9:
            raise ValueError(f"{rec}: unexpected sampling frequency {obj.fs}")
        signal = np.asarray(obj.p_signal, dtype=np.float64)
        if signal.shape[1] != 2:
            raise ValueError(f"{rec}: expected two leads, got {signal.shape[1]}")
        if not np.isfinite(signal).all():
            raise ValueError(f"{rec}: non-finite samples in the raw signal")

        symbols = list(ann.symbol)
        beat_pos = [i for i, s in enumerate(symbols) if s in labels.SYMBOL_TO_AAMI]
        if len(beat_pos) < 3:
            raise ValueError(f"{rec}: too few beat annotations")

        for i in beat_pos:
            counts_all[labels.SYMBOL_TO_AAMI[symbols[i]]] += 1
        for i in (beat_pos[0], beat_pos[-1]):
            counts_boundary[labels.SYMBOL_TO_AAMI[symbols[i]]] += 1

        filtered = bandpass(signal)
        ts = np.asarray(ann.sample, dtype=np.int64)
        for i in beat_pos[1:-1]:
            cls = labels.SYMBOL_TO_AAMI[symbols[i]]
            if cls not in labels.CLASS_TO_INDEX:
                counts_after[cls] += 1
                continue
            center = int(ts[i])
            start = center - PRE_SAMPLES
            stop = center + POST_SAMPLES
            if start < 0 or stop > filtered.shape[0]:
                raise ValueError(f"{rec}: beat window out of range at sample {center}")
            seg = filtered[start:stop]
            mu = seg.mean(axis=0)
            sd = seg.std(axis=0)
            if np.any(sd == 0):
                raise ValueError(f"{rec}: zero-variance beat at sample {center}")
            z = (seg - mu) / sd
            beats_chunks.append(z.astype(np.float32))
            label_chunks.append(labels.CLASS_TO_INDEX[cls])
            record_chunks.append(rec)
            sample_chunks.append(center)
            rr_prev_chunks.append((center - int(ts[i - 1])) * 1000.0 / FS)
            rr_next_chunks.append((int(ts[i + 1]) - center) * 1000.0 / FS)
            counts_after[cls] += 1

    beats = np.stack(beats_chunks).astype(np.float32)
    labels_arr = np.asarray(label_chunks, dtype=np.int8)
    record_arr = np.asarray(record_chunks)
    sample_arr = np.asarray(sample_chunks, dtype=np.int64)
    rr_prev = np.asarray(rr_prev_chunks, dtype=np.float32)
    rr_next = np.asarray(rr_next_chunks, dtype=np.float32)

    np.savez(out_dir / "beats.npz", beats=beats, label=labels_arr, record=record_arr,
             sample=sample_arr, rr_prev_ms=rr_prev, rr_next_ms=rr_next)

    summary = {
        "source": "MIT-BIH Arrhythmia Database 1.0.0 (mitdb), 44 non-paced records",
        "fs_hz": FS,
        "n_records": len(records),
        "counts_all_beat_annotations": _class_counts(counts_all),
        "counts_boundary_dropped": _class_counts(counts_boundary),
        "counts_after_boundary_drop": _class_counts(counts_after),
        "primary_class_names": list(labels.PRIMARY_CLASSES),
        "primary_counts_after_boundary_drop": {c: int(counts_after.get(c, 0)) for c in labels.PRIMARY_CLASSES},
        "n_beats_kept": int(beats.shape[0]),
        "beats_shape": list(beats.shape),
        "label_mapping": labels.SYMBOL_TO_AAMI,
        "filter": {"type": "butterworth_bandpass", "order": FILTER_ORDER, "low_hz": LOW_HZ,
                   "high_hz": HIGH_HZ, "zero_phase": True, "implementation": "scipy.signal.butter + sosfiltfilt"},
        "window": {"pre_ms": PRE_MS, "post_ms": POST_MS, "pre_samples": PRE_SAMPLES,
                   "post_samples": POST_SAMPLES, "samples": WINDOW_SAMPLES, "r_index": R_INDEX},
        "normalization": "per-beat, per-lead z-score (population std, ddof=0)",
        "boundary_rule": "drop the first and last beat annotation of each record",
        "rr_source": "sample differences to the adjacent beat annotations (boundary beats included as neighbours)",
    }
    (out_dir / "preprocess_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main(args) -> int:
    data_dir = Path(getattr(args, "data_dir", None) or default_data_dir())
    out_dir = Path(getattr(args, "out_dir", None) or default_processed_dir())
    try:
        summary = process_all(data_dir, out_dir)
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: preprocessing failed: {exc}")
        return 1
    print(f"Wrote {out_dir / 'beats.npz'}")
    print(f"  n_beats_kept: {summary['n_beats_kept']}; shape: {summary['beats_shape']}")
    print(f"  counts all beat annotations: {summary['counts_all_beat_annotations']}")
    print(f"  boundary dropped: {summary['counts_boundary_dropped']}")
    print(f"  counts after boundary drop: {summary['counts_after_boundary_drop']}")
    print(f"  primary (N/S/V) after drop: {summary['primary_counts_after_boundary_drop']}")
    return 0
