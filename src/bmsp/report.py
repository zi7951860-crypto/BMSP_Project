"""Ticket #18: report tables and consistency checks for the written report and README."""
from __future__ import annotations

import json
import re
from pathlib import Path

from .metrics import CLASS_NAMES
from .paths import docs_dir as default_docs_dir, results_dir as default_results_dir

GITHUB_URL = "https://github.com/zi7951860-crypto/BMSP_Project"

REQUIRED_REPORT_HEADINGS = [
    "## Abstract",
    "## 1. Introduction",
    "### 1.3 Related work",
    "## 2. Data and Methods",
    "### 2.1 Data acquisition and annotation understanding",
    "### 2.2 Label scheme",
    "### 2.3 Preprocessing and beat segmentation",
    "### 2.4 Feature extraction",
    "### 2.5 Classifiers and model selection",
    "### 2.6 Validation protocol, metrics and pre-registration",
    "## 3. Results",
    "## 4. Discussion",
    "## 5. Conclusion",
    "## Data Availability",
    "## References",
    "## Appendix A. Additional tables",
]

REQUIRED_README_HEADINGS = [
    "## 1. Overview and research question",
    "## 2. Requirements and installation",
    "## 3. Data",
    "## 4. Repository structure",
    "## 5. How to run",
    "## 6. Reproducibility",
    "## 7. Results",
    "## 8. Notes and limitations",
]


def report_number_tokens(fm: dict) -> list[str]:
    """Number/word strings from final_metrics.json that the report must quote exactly."""
    main = fm["main"]["metrics"]
    ci = fm["main"]["bootstrap"]["ci_95"]
    tokens = [
        f"{main['macro_f1']:.4f}", f"{ci['macro_f1'][0]:.4f}", f"{ci['macro_f1'][1]:.4f}",
        f"{main['accuracy']:.4f}", f"{ci['accuracy'][0]:.4f}", f"{ci['accuracy'][1]:.4f}",
        f"{main['support_N']:,}", f"{main['support_S']:,}", f"{main['support_V']:,}",
        f"{fm['splits']['primary']['n_train']:,}", f"{fm['splits']['primary']['n_test']:,}",
    ]
    for cls in CLASS_NAMES:
        for stat in ("se", "ppv", "f1", "fpr"):
            tokens.append(f"{main[f'{stat}_{cls}']:.4f}")
            tokens += [f"{ci[f'{stat}_{cls}'][0]:.4f}", f"{ci[f'{stat}_{cls}'][1]:.4f}"]
    for c in fm["comparison_models"]:
        tokens.append(f"{c['metrics']['macro_f1']:.4f}")
    for a in fm["ablations"]:
        tokens.append(f"{a['metrics']['macro_f1']:.4f}")
    tokens += [f"{fm['original_split']['metrics']['macro_f1']:.4f}",
               f"{fm['error_analysis']['overall_error_rate'] * 100:.2f}",
               "2,100", "1,681", "77.7", "record 232",
               "0.5993", "0.5868", "0.5133", "100"]
    return tokens


def validate_report_text(text: str, fm: dict) -> list[str]:
    missing = [h for h in REQUIRED_REPORT_HEADINGS if h not in text]
    missing += [t for t in report_number_tokens(fm) if t not in text]
    if text.count(GITHUB_URL) < 3:
        missing.append("GitHub URL appears in at least three places (cover, Introduction, Data Availability)")
    for literal in ["Course | Biomedical Signal Processing", "Project title |",
                    "Date | 2027-01-04", "**Keywords:**", "Pre-registration statement."]:
        if literal not in text:
            missing.append(literal)
    if not re.search(r"^\| Name \|.+", text, flags=re.M):
        missing.append("cover Name row")
    if not re.search(r"^\| Student ID \|.+", text, flags=re.M):
        missing.append("cover Student ID row")
    return missing


def validate_readme_text(text: str) -> list[str]:
    missing = [h for h in REQUIRED_README_HEADINGS if h not in text]
    if GITHUB_URL not in text:
        missing.append("README GitHub URL")
    for literal in ["python -m bmsp all", "python -m bmsp check", "100", "0.6687", "0.7621"]:
        if literal not in text:
            missing.append(literal)
    return missing


def run_report(results_dir: Path, docs_dir: Path) -> int:
    fm_path = results_dir / "final_metrics.json"
    tables_path = results_dir / "tables.md"
    report_path = docs_dir / "report.md"
    readme_path = docs_dir.parent / "README.md"
    if not fm_path.exists() or not tables_path.exists():
        print("ERROR: results/final_metrics.json or results/tables.md is missing; run: python -m bmsp evaluate")
        return 1
    fm = json.loads(fm_path.read_text(encoding="utf-8"))
    tables = tables_path.read_text(encoding="utf-8")
    docs_dir.mkdir(parents=True, exist_ok=True)
    (docs_dir / "report_tables.md").write_text(tables, encoding="utf-8")
    if not report_path.exists():
        print(f"ERROR: {report_path} is missing")
        return 1
    text = report_path.read_text(encoding="utf-8")
    missing = validate_report_text(text, fm)
    if readme_path.exists():
        missing += ["README: " + m for m in validate_readme_text(readme_path.read_text(encoding="utf-8"))]
    else:
        missing.append("README.md is missing")
    if missing:
        print("REPORT CHECK FAILED; missing elements:")
        for m in missing:
            print(" -", m)
        return 1
    body = text.split("## 1. Introduction", 1)[-1].split("## References", 1)[0]
    words = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9\-]*", body))
    print(f"Report OK: {report_path}")
    print(f"  required sections: {len(REQUIRED_REPORT_HEADINGS)}; number tokens checked: {len(report_number_tokens(fm))}; GitHub URL count: {text.count(GITHUB_URL)}")
    print(f"  body word count (Introduction..Conclusion, incl. tables): {words}")
    print(f"Report tables refreshed: {docs_dir / 'report_tables.md'}")
    return 0


def main(args) -> int:
    results_dir = Path(getattr(args, "results_dir", None) or default_results_dir())
    docs_dir = Path(getattr(args, "docs_dir", None) or default_docs_dir())
    rc = run_report(results_dir, docs_dir)
    if rc:
        return rc
    if getattr(args, "pdf", False):
        from .pdf_export import build_submission_docx, convert_docx_with_libreoffice

        out_dir = docs_dir / "submission"
        info = build_submission_docx(docs_dir, out_dir,
                                      getattr(args, "student_name", None),
                                      getattr(args, "student_id", None))
        converted = True
        for key in ("report_docx", "readme_docx"):
            converted &= convert_docx_with_libreoffice(Path(info[key]), out_dir)
        if converted:
            print("PDFs written with local LibreOffice:", out_dir)
        else:
            print("DOCX built. No local soffice/libreoffice command was found; convert the two DOCX files to PDF with Word/LibreOffice.")
    return 0
