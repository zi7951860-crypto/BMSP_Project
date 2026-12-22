# BMSP_Project

Patient-independent heartbeat classification on the MIT-BIH Arrhythmia Database —
a Biomedical Signal Processing course project.

Milestone: stage 1 — environment and data (health-check self-tests available).

## Environment

Python 3.12. From the repository root (Windows PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pip install --no-build-isolation --no-deps -e .
```

On Linux/macOS use `.venv/bin/python` instead.

## Stage 1 commands

```powershell
.venv\Scripts\python -m bmsp splits      # write splits/splits.json (seed 42)
.venv\Scripts\python -m bmsp download    # fetch the 44 non-paced mitdb 1.0.0 records; verify SHA-256
.venv\Scripts\python -m bmsp check       # split + SHA-256 + annotation-count self-checks
```

`data/mitdb/` is not committed. Later stages (`preprocess`, `features`, `train`,
`evaluate`, `report`, `all`) are placeholders for now.
