"""Ticket #19: build the two submission documents (report + README) as DOCX/PDF."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from .report import GITHUB_URL

TITLE = "Patient-Independent Heartbeat Classification on MIT-BIH Using Morphology and RR-Interval Features"
COURSE = "Biomedical Signal Processing"
DATE = "2027-01-04"


def _set_font(run, name: str = "Times New Roman", size: float | None = None, bold=None, italic=None, color=None):
    run.font.name = name
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), name)
    rfonts.set(qn("w:hAnsi"), name)
    rfonts.set(qn("w:eastAsia"), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color is not None:
        run.font.color.rgb = RGBColor.from_string(color)


INLINE_RE = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\[[^\]]+\]\([^)]+\)|\*[^*]+\*)")


def _add_inline(paragraph, text: str, size: float = 10.5):
    """Add runs for **bold**, `code`, [link](url) and *italic* markdown."""
    pos = 0
    for m in INLINE_RE.finditer(text):
        if m.start() > pos:
            _set_font(paragraph.add_run(text[pos:m.start()]), size=size)
        token = m.group(0)
        if token.startswith("**"):
            _set_font(paragraph.add_run(token[2:-2]), size=size, bold=True)
        elif token.startswith("`"):
            _set_font(paragraph.add_run(token[1:-1]), name="Consolas", size=max(8.5, size - 1.0))
        elif token.startswith("["):
            mm = re.match(r"\[([^\]]+)\]\(([^)]+)\)", token)
            _set_font(paragraph.add_run(mm.group(1)), size=size, color="1F4E79")
        else:
            _set_font(paragraph.add_run(token[1:-1]), size=size, italic=True)
        pos = m.end()
    if pos < len(text):
        _set_font(paragraph.add_run(text[pos:]), size=size)


def _shade(cell, hex_color: str):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcpr.append(shd)


def _add_page_field(paragraph):
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), " PAGE ")
    r = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = "1"
    r.append(t)
    fld.append(r)
    paragraph._p.append(fld)


def _setup_document() -> Document:
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(1.9)
    sec.left_margin = Cm(2.0)
    sec.right_margin = Cm(2.0)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(10.5)
    normal.paragraph_format.space_after = Pt(4)
    normal.paragraph_format.line_spacing = 1.08

    for level, size in ((1, 15), (2, 13), (3, 11.5)):
        st = doc.styles[f"Heading {level}"]
        st.font.name = "Times New Roman"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = RGBColor(0, 0, 0)
        st.paragraph_format.space_before = Pt(10 if level < 3 else 8)
        st.paragraph_format.space_after = Pt(4)

    # Footer: page number
    footer_p = sec.footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fr = footer_p.add_run("BMSP course project  |  ")
    _set_font(fr, size=8, color="666666")
    _add_page_field(footer_p)
    for r in footer_p.runs:
        _set_font(r, size=8, color="666666")
    return doc


def _add_cover(doc: Document, kind: str, name: str, student_id: str):
    for _ in range(2):
        doc.add_paragraph("")
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _set_font(p.add_run("BIOMEDICAL SIGNAL PROCESSING"), size=13, bold=True, color="1F4E79")
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _set_font(p.add_run(kind), size=12, color="555555")
    for _ in range(4):
        doc.add_paragraph("")
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _set_font(p.add_run(TITLE), size=24, bold=True)
    for _ in range(6):
        doc.add_paragraph("")

    fields = [("Course", COURSE), ("Name", name), ("Student ID", student_id),
              ("Project title", TITLE), ("Date", DATE)]
    tbl = doc.add_table(rows=len(fields), cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.style = "Table Grid"
    for i, (k, v) in enumerate(fields):
        c0, c1 = tbl.cell(i, 0), tbl.cell(i, 1)
        c0.text = ""; c1.text = ""
        p0 = c0.paragraphs[0]; p1 = c1.paragraphs[0]
        _set_font(p0.add_run(k), size=11, bold=True)
        _set_font(p1.add_run(v), size=11, bold=(k == "Project title"))
        _shade(c0, "E8EEF7")
    tbl.autofit = True

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(16)
    _set_font(p.add_run("Repository: "), size=9.5)
    _set_font(p.add_run(GITHUB_URL), size=9.5, color="1F4E79")

    doc.add_page_break()


def _add_table_block(doc: Document, block_lines: list[str]):
    def cells(line):
        return [c.strip() for c in line.strip().strip("|").split("|")]
    header = cells(block_lines[0])
    sep = cells(block_lines[1])
    rows = [cells(line) for line in block_lines[2:]]
    ncol = len(header)
    tbl = doc.add_table(rows=1 + len(rows), cols=ncol)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    # header
    for j, txt in enumerate(header[:ncol]):
        cell = tbl.cell(0, j)
        cell.text = ""
        par = cell.paragraphs[0]
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _set_font(par.add_run(txt), size=8.5, bold=True)
        _shade(cell, "D9E2F3")
    # repeat header row
    trpr = tbl.rows[0]._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trpr.append(th)
    for i, row in enumerate(rows, start=1):
        for j in range(ncol):
            txt = row[j] if j < len(row) else ""
            cell = tbl.cell(i, j); cell.text = ""
            par = cell.paragraphs[0]
            par.paragraph_format.space_after = Pt(0)
            if j == 0:
                par.alignment = WD_ALIGN_PARAGRAPH.LEFT
            elif ":" in sep[j]:
                par.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            else:
                par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _set_font(par.add_run(txt), size=8.5)

    # Give the first column room for long variant names (avoids mid-word wrapping).
    weights = []
    for j in range(ncol):
        m = max([len(header[j]) if j < len(header) else 0] + [len(r[j]) if j < len(r) else 0 for r in rows])
        weights.append(max(7, min(24, m)))
    total = sum(weights)
    for j, w in enumerate(weights):
        width = Cm(16.6 * w / total)
        tbl.columns[j].width = width
        for cell in tbl.columns[j].cells:
            cell.width = width
    tbl.autofit = False
    doc.add_paragraph("")


def _add_markdown(doc: Document, md: str, docs_dir: Path):
    lines = md.splitlines()
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.startswith("```"):
            i += 1
            code = []
            while i < n and not lines[i].startswith("```"):
                code.append(lines[i]); i += 1
            i += 1
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.3)
            r = p.add_run("\n".join(code))
            _set_font(r, name="Consolas", size=8.2)
            continue
        if line.startswith("![") and "](" in line:
            mm = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", line)
            if mm:
                img = (docs_dir / mm.group(2)).resolve()
                if img.exists():
                    if "fig1_" in img.name:
                        width = Cm(10.8)
                    elif "fig2_" in img.name or "fig3_" in img.name:
                        width = Cm(16.8)
                    else:
                        width = Cm(13.5)
                    doc.add_picture(str(img), width=width)
                    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
                i += 1
                continue
        if line.startswith("|") and i + 1 < n and re.match(r"^\|[\s:|-]+\|?\s*$", lines[i + 1]):
            block = [line, lines[i + 1]]
            i += 2
            while i < n and lines[i].startswith("|"):
                block.append(lines[i]); i += 1
            _add_table_block(doc, block)
            continue
        if line.startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            text = line[level:].strip()
            if text.startswith("References") or text.startswith("Appendix A."):
                doc.add_page_break()
            h = doc.add_heading(text, level=min(level, 3))
            for r in h.runs:
                _set_font(r, size={1: 15, 2: 13, 3: 11.5}.get(level, 11.5), bold=True, color="000000")
            i += 1
            continue
        if line.startswith("- "):
            p = doc.add_paragraph(style="List Bullet")
            _add_inline(p, line[2:].strip())
            i += 1
            continue
        if line.startswith("> "):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.5)
            _add_inline(p, line[2:].strip())
            for r in p.runs:
                r.italic = True
            i += 1
            continue
        m = re.match(r"^(\d+)\.\s+(.*)$", line)
        if m:
            p = doc.add_paragraph(style="List Number")
            _add_inline(p, m.group(2).strip())
            i += 1
            continue
        # ordinary paragraph: collect continuation lines until a block boundary
        buf = [line.strip()]
        i += 1
        while i < n and lines[i].strip() and not (lines[i].startswith("#") or lines[i].startswith("|")
                                                    or lines[i].startswith("![") or lines[i].startswith("```")
                                                    or lines[i].startswith("- ") or lines[i].startswith("> ")):
            buf.append(lines[i].strip())
            i += 1
        text = " ".join(buf)
        p = doc.add_paragraph()
        if text.startswith("**Figure ") or text.startswith("**Table "):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _add_inline(p, text, size=9.5)
        else:
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            _add_inline(p, text)


def build_submission_docx(docs_dir: Path, out_dir: Path, student_name: str | None = None,
                          student_id: str | None = None) -> dict:
    """Build docs/submission/BMSP_Project_Report.docx and ..._README.docx."""
    name = student_name or "[Student Name]"
    sid = student_id or "[Student ID]"
    report_md = (docs_dir / "report.md").read_text(encoding="utf-8")
    readme_md = (docs_dir.parent / "README.md").read_text(encoding="utf-8")
    idx = report_md.find("## Abstract")
    if idx < 0:
        raise ValueError("report.md has no ## Abstract section")
    report_body = report_md[idx:]
    out_dir.mkdir(parents=True, exist_ok=True)

    doc = _setup_document()
    _add_cover(doc, "Course Design Report", name, sid)
    _add_markdown(doc, report_body, docs_dir)
    rep_docx = out_dir / "BMSP_Project_Report.docx"
    doc.save(str(rep_docx))

    doc2 = _setup_document()
    _add_cover(doc2, "Code Documentation (README)", name, sid)
    readme_body = readme_md
    if readme_body.startswith("# "):
        readme_body = readme_body.split("\n", 1)[1] if "\n" in readme_body else readme_body
    _add_markdown(doc2, readme_body, docs_dir.parent)
    readme_docx = out_dir / "BMSP_Project_README.docx"
    doc2.save(str(readme_docx))
    print(f"DOCX written: {rep_docx} ({rep_docx.stat().st_size} bytes)")
    print(f"DOCX written: {readme_docx} ({readme_docx.stat().st_size} bytes)")
    return {"report_docx": str(rep_docx), "readme_docx": str(readme_docx),
            "report_pdf": str(out_dir / "BMSP_Project_Report.pdf"),
            "readme_pdf": str(out_dir / "BMSP_Project_README.pdf")}


def convert_docx_with_libreoffice(docx_path: Path, out_dir: Path) -> bool:
    """Try a locally available LibreOffice (soffice) command; return True on success."""
    exe = shutil.which("soffice") or shutil.which("libreoffice")
    if not exe:
        return False
    try:
        subprocess.run([exe, "--headless", "--convert-to", "pdf", "--outdir", str(out_dir), str(docx_path)],
                       check=True, capture_output=True, timeout=240)
    except Exception:
        return False
    return (out_dir / (docx_path.stem + ".pdf")).exists()
