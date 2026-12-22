"""Split definitions for the BMSP project (MIT-BIH, 44 non-paced records).

Source of the original lists: de Chazal, O'Dwyer & Reilly (2004), IEEE TBME
51(7):1196-1206, DS1/DS2 partition (22 records each), as transcribed in
research/mit-bih-inter-patient-protocol.md in this repository.

PhysioNet MIT-BIH v1.0.0 Usage Notes state that records 201 and 202 come from
the same subject and should be assigned to the same partition for
subject-independent evaluation.  The primary split therefore moves record 202
from DS2 into DS1 (DS1 = 23 records, DS2 = 21 records).  The original 22/22
partition is kept for the appendix comparison.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

SEED = 42
N_FOLDS = 5

DE_CHAZAL_DS1 = [
    "101", "106", "108", "109", "112", "114", "115", "116", "118", "119", "122",
    "124", "201", "203", "205", "207", "208", "209", "215", "220", "223", "230",
]
DE_CHAZAL_DS2 = [
    "100", "103", "105", "111", "113", "117", "121", "123", "200", "202", "210",
    "212", "213", "214", "219", "221", "222", "228", "231", "232", "233", "234",
]
PACED_RECORDS = ["102", "104", "107", "217"]
MOVED_RECORD = "202"

NON_PACED_RECORDS = sorted(set(DE_CHAZAL_DS1) | set(DE_CHAZAL_DS2))


def build_splits() -> dict:
    """Return the deterministic split dictionary (fixed lists + seed 42)."""
    orig_ds1 = sorted(DE_CHAZAL_DS1)
    orig_ds2 = sorted(DE_CHAZAL_DS2)
    primary_ds1 = sorted(set(orig_ds1) | {MOVED_RECORD})
    primary_ds2 = sorted(set(orig_ds2) - {MOVED_RECORD})

    shuffled = list(primary_ds1)
    random.Random(SEED).shuffle(shuffled)
    folds: list[dict] = []
    for k in range(N_FOLDS):
        validation = sorted(shuffled[k::N_FOLDS])
        training = sorted(set(primary_ds1) - set(validation))
        folds.append({"fold": k + 1, "validation": validation, "training": training})

    return {
        "schema_version": 1,
        "dataset": "MIT-BIH Arrhythmia Database 1.0.0 (mitdb)",
        "seed": SEED,
        "n_folds": N_FOLDS,
        "moved_record": MOVED_RECORD,
        "excluded_paced_records": PACED_RECORDS,
        "records": NON_PACED_RECORDS,
        "original_de_chazal": {"DS1": orig_ds1, "DS2": orig_ds2},
        "primary": {"DS1": primary_ds1, "DS2": primary_ds2},
        "cv_folds": folds,
    }


def write_splits(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(build_splits(), indent=2, ensure_ascii=False) + "\n"
    path.write_text(text, encoding="utf-8", newline="\n")


def main(args=None) -> int:
    repo_root = Path(__file__).resolve().parents[2]
    out = repo_root / "splits" / "splits.json"
    if out.exists() and not getattr(args, "force", False):
        print(f"{out} exists; use --force to regenerate.")
        return 0
    write_splits(out)
    data = json.loads(out.read_text(encoding="utf-8"))
    print(f"Wrote {out}")
    print("  primary DS1: %d records; DS2: %d records" % (len(data["primary"]["DS1"]), len(data["primary"]["DS2"])))
    print("  fold validation sizes: %s" % [len(f["validation"]) for f in data["cv_folds"]])
    return 0
