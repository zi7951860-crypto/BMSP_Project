# Submission checklist — BMSP course project

**Course:** Biomedical Signal Processing · **Work deadline:** 2027-01-04 · **Status date:** 2026-12-22

This checklist follows the 13 items of the course brief (Table 9). Status values:

- **PASS** — verified locally by files/commands in the repository.
- **BLOCKED** — waiting for student input (name and student ID for the cover).
- **PENDING** — external action to be done on 2027-01-04.
- **ATTEST** — student attests (individual work).

| # | Requirement | Evidence | Status |
|---|---|---|---|
| 1 | Select exactly one public biomedical signal dataset | `docs/report.md` §2.1 and §3.1, Table 1; `splits/splits.json` (44 non-paced MIT-BIH records); `README.md` §3 | PASS |
| 2 | Complete the pipeline: acquisition understanding → preprocessing → feature extraction → classification and analysis | `docs/report.md` §2.1–2.6 and §3; `src/bmsp/preprocess.py`, `features.py`, `train.py`, `evaluate.py`; `results/final_metrics.json` | PASS |
| 3 | State a clear research question | `docs/report.md` Abstract and §1.2; `README.md` §1 | PASS |
| 4 | Code is reproducible and pushed to a public GitHub repository with a README | public repository https://github.com/zi7951860-crypto/BMSP_Project (commit 0e35f98, plus this ticket's commit); `python -m bmsp all` verified; `README.md` | PASS |
| 5 | Report contains methods, results, discussion and conclusion | `docs/report.md` §§2–5; `python -m bmsp report` required-section check | PASS |
| 6 | Code documentation / README explains how to run the code | `README.md` §5; `docs/submission/BMSP_Project_README.pdf` pp. 3–4 | PASS |
| 7 | Cover page has course name, student name, student ID, project title and date | both PDF covers: Course = Biomedical Signal Processing; Project title; Date = 2027-01-04; **Name and Student ID are still `[Student Name]` / `[Student ID]`** | BLOCKED — student input needed |
| 8 | The whole report is written in English | `docs/report.md` and `README.md` contain no CJK characters (checked); PDF text is English | PASS |
| 9 | The public GitHub repository URL appears in the report | `docs/report.md`: cover, end of Introduction, Data Availability (3 occurrences); present in the PDF text | PASS |
| 10 | Both submitted files are PDF | `docs/submission/BMSP_Project_Report.pdf` (11 pages) and `docs/submission/BMSP_Project_README.pdf` (4 pages); `%PDF-` header; text checked | PASS |
| 11 | Both PDFs uploaded to the Rain Classroom assignment module | not yet — do on 2027-01-04; save screenshot to `docs/submission-evidence/` | PENDING |
| 12 | Email sent with a read receipt requested; subject `BMSP_Project_StudentID_Name` | not yet — do on 2027-01-04 to 104095163@qq.com; attach both PDFs; request read receipt; if none, resend the next day; save screenshot/email copy to `docs/submission-evidence/` | PENDING |
| 13 | Individual independent work, no group work or plagiarism | single-author repository; sources cited in `docs/report.md` References [1]–[11] | ATTEST (student confirms) |

**Counts:** PASS 9 · BLOCKED 1 · PENDING 2 · ATTEST 1 = 13 items.

## Before submission (2027-01-04)

1. Student fills the real name and student ID (do not put them in the issue tracker). Rebuild both PDFs:

   ```powershell
   .venv\Scripts\python -m bmsp report --pdf --student-name "<Name>" --student-id "<Student ID>"
   ```

   If no local LibreOffice is found, convert the two DOCX files in `docs/submission/` to PDF with Word/LibreOffice (the generated PDFs were produced with LibreOffice via the DSH document converter).
2. Verify the cover and body in both PDFs; run `python -m bmsp check` (should report `passed: 93` or more, `failed: 0`).
3. Upload **both PDFs** to the Rain Classroom assignment module and capture the success page.
4. Email both PDFs to **104095163@qq.com** with subject `BMSP_Project_StudentID_Name` (replace StudentID and Name), request a read receipt, and keep a screenshot. If no receipt arrives, resend the next day.
5. Put screenshots in `docs/submission-evidence/` and tick items 11–12 here.

## Submission facts (from the map decisions)

- Deadline: 2027-01-04 (work deadline; not re-confirmed).
- Rain Classroom: upload both PDFs (report + README).
- Email: 104095163@qq.com; subject `BMSP_Project_StudentID_Name`; read receipt; resend next day if no receipt.
- Evidence directory: `docs/submission-evidence/`.
- Both PDFs share the same English cover: Course, Name, Student ID, Project title, Date.
