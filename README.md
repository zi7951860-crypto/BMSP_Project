# BMSP_Project

Patient-independent heartbeat classification on the MIT-BIH Arrhythmia Database —
a Biomedical Signal Processing course project.

Milestone: stage 4 — final evaluation on the locked primary DS2 set (self-tests cover stages 1–4).

## Environment

Python 3.12. From the repository root (Windows PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pip install --no-build-isolation --no-deps -e .
```

On Linux/macOS use `.venv/bin/python` instead.

## Commands (implemented stages)

```powershell
.venv\Scripts\python -m bmsp splits      # write splits/splits.json (seed 42)
.venv\Scripts\python -m bmsp download    # fetch the 44 non-paced mitdb 1.0.0 records; verify SHA-256
.venv\Scripts\python -m bmsp preprocess  # map labels, 0.5-40 Hz filter, R-200..+400 ms beats, z-score -> data/processed/beats.npz
.venv\Scripts\python -m bmsp features    # 20 morphology + 5 RR features -> data/processed/features.npz
.venv\Scripts\python -m bmsp train       # DS1-only 5-fold CV for RF / HistGB / LR -> results/
.venv\Scripts\python -m bmsp evaluate    # final DS1 -> DS2 evaluation, ablations, bootstrap CI, error analysis, tables + figures
.venv\Scripts\python -m bmsp check       # split + SHA-256 + counts + beats/features + CV + final-result self-checks
```

`data/mitdb/` and `data/processed/` are not committed. Later stages (`train`,
`evaluate`, `report`, `all`) are placeholders for now.
