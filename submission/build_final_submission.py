"""
Builds the official, editable Microsoft Word submission package
(`submission/FINAL_SUBMISSION_EDITABLE.docx`), exports its exact PDF mirror
(`submission/FINAL_SUBMISSION_DRAFT.pdf`) via Microsoft Word, and updates
`submission/Section_B_Word_Count_Audit.md` from live token counts.
"""

from __future__ import annotations

import os
import re
import subprocess
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import docx
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Mm, Pt, RGBColor

REPO_ROOT = Path(__file__).resolve().parent.parent
SUBMISSION_DIR = REPO_ROOT / "submission"

DOCX_PATH = SUBMISSION_DIR / "FINAL_SUBMISSION_EDITABLE.docx"
PDF_PATH = SUBMISSION_DIR / "FINAL_SUBMISSION_DRAFT.pdf"
WORD_COUNT_AUDIT_PATH = SUBMISSION_DIR / "Section_B_Word_Count_Audit.md"

NAVY = RGBColor(0x0F, 0x17, 0x2A)
BLUE = RGBColor(0x1D, 0x4E, 0xD8)
LINK_BLUE = RGBColor(0x09, 0x69, 0xDA)
DARK_TEXT = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x47, 0x55, 0x69)

HIGHLIGHT_PATTERN = re.compile(
    r"(\[(?:INSERT|CANDIDATE|VERIFY|CONFIRM)[^\]]*\])"
)
INLINE_TOKEN_PATTERN = re.compile(
    r"(\*\*[^*]+\*\*|`[^`]+`|\[[^\]]+\]\(https?://[^\s)]+\)|https?://[^\s<>)]+)"
)


def set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=130, right=130) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color_hex: str = "CBD5E1", sz: str = "4") -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color_hex}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color_hex}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color_hex}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color_hex}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color_hex}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color_hex}"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def prevent_row_split(row) -> None:
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def add_page_number_fields(paragraph) -> None:
    for text, field_name in (("Page ", "PAGE"), (" of ", "NUMPAGES")):
        run_lbl = paragraph.add_run(text)
        run_lbl.font.name = "Calibri"
        run_lbl.font.size = Pt(8.5)
        run_lbl.font.color.rgb = MUTED

        r = paragraph.add_run()
        r.font.name = "Calibri"
        r.font.size = Pt(8.5)
        r.font.color.rgb = MUTED
        fldChar1 = OxmlElement("w:fldChar")
        fldChar1.set(qn("w:fldCharType"), "begin")
        instrText = OxmlElement("w:instrText")
        instrText.set(qn("xml:space"), "preserve")
        instrText.text = f" {field_name} "
        fldChar2 = OxmlElement("w:fldChar")
        fldChar2.set(qn("w:fldCharType"), "separate")
        fldChar3 = OxmlElement("w:fldChar")
        fldChar3.set(qn("w:fldCharType"), "end")
        r._r.extend([fldChar1, instrText, fldChar2, fldChar3])


def add_hyperlink(paragraph, url: str, display_text: Optional[str] = None) -> None:
    part = paragraph.part
    r_id = part.relate_to(
        url, docx.opc.constants.RELATIONSHIP_TYPE.HYPERLINK, is_external=True
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)

    new_run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), "Calibri")
    rFonts.set(qn("w:hAnsi"), "Calibri")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0969DA")
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "20")
    rPr.extend([rFonts, color, u, sz])
    new_run.append(rPr)

    t = OxmlElement("w:t")
    t.text = display_text or url
    new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


def add_text_with_highlights(
    paragraph,
    text: str,
    bold: bool = False,
    italic: bool = False,
    code: bool = False,
    size_pt: float = 10.0,
    color_rgb: RGBColor = DARK_TEXT,
) -> None:
    parts = HIGHLIGHT_PATTERN.split(text)
    for part in parts:
        if not part:
            continue
        is_hl = bool(HIGHLIGHT_PATTERN.fullmatch(part))
        run = paragraph.add_run(part)
        run.bold = bold or is_hl
        run.italic = italic
        run.font.name = "Consolas" if code else "Calibri"
        run.font.size = Pt(9.0 if code else size_pt)
        run.font.color.rgb = RGBColor(0x00, 0x00, 0x00) if is_hl else color_rgb
        if is_hl:
            run.font.highlight_color = WD_COLOR_INDEX.YELLOW


def add_formatted_runs(paragraph, text: str, base_bold: bool = False, size_pt: float = 10.0) -> None:
    tokens = INLINE_TOKEN_PATTERN.split(text)
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**"):
            inner = tok[2:-2]
            for sub in re.split(r"(`[^`]+`)", inner):
                if not sub:
                    continue
                if sub.startswith("`") and sub.endswith("`"):
                    add_text_with_highlights(paragraph, sub[1:-1], bold=True, code=True, size_pt=size_pt)
                else:
                    add_text_with_highlights(paragraph, sub, bold=True, size_pt=size_pt)
        elif tok.startswith("`") and tok.endswith("`"):
            inner = tok[1:-1]
            add_text_with_highlights(paragraph, inner, bold=base_bold, code=True, size_pt=size_pt)
        elif tok.startswith("[") and "](" in tok and tok.endswith(")"):
            m = re.match(r"^\[([^\]]+)\]\((https?://[^\s)]+)\)$", tok)
            if m:
                add_hyperlink(paragraph, m.group(2), m.group(1))
            else:
                add_text_with_highlights(paragraph, tok, bold=base_bold, size_pt=size_pt)
        elif tok.startswith("http://") or tok.startswith("https://"):
            add_hyperlink(paragraph, tok, tok)
        else:
            add_text_with_highlights(paragraph, tok, bold=base_bold, size_pt=size_pt)


def add_section_heading(doc: Document, title: str, page_break_before: bool = False) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.page_break_before = page_break_before
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True

    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="10" w:space="4" w:color="1D4ED8"/></w:pBdr>'
    )
    pPr.append(pBdr)

    run = p.add_run(title)
    run.bold = True
    run.font.name = "Calibri"
    run.font.size = Pt(15)
    run.font.color.rgb = NAVY


def add_sub_heading(doc: Document, title: str, level: int = 2) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(9 if level == 2 else 6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(title)
    run.bold = True
    run.font.name = "Calibri"
    run.font.size = Pt(12 if level == 2 else 10.5)
    run.font.color.rgb = BLUE if level == 2 else NAVY


def add_body_paragraph(doc: Document, text: str, space_after: float = 4.5, left_indent_in: float = 0.0) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if left_indent_in:
        p.paragraph_format.left_indent = Inches(left_indent_in)
    add_formatted_runs(p, text)


def add_bullet_paragraph(doc: Document, text: str, marker: str = "• ") -> None:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.first_line_indent = Inches(-0.15)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    mrun = p.add_run(marker)
    mrun.bold = True
    mrun.font.name = "Calibri"
    mrun.font.size = Pt(10)
    mrun.font.color.rgb = NAVY
    add_formatted_runs(p, text)


def add_code_block(doc: Document, code_text: str) -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    cell.width = Mm(170)
    set_cell_shading(cell, "F8FAFC")
    set_cell_margins(cell, top=90, bottom=90, left=140, right=140)
    set_table_borders(tbl, color_hex="CBD5E1", sz="4")
    prevent_row_split(tbl.rows[0])

    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.08
    run = p.add_run(code_text.rstrip("\n"))
    run.font.name = "Consolas"
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(4)


def add_markdown_block(doc: Document, md_text: str) -> None:
    lines = md_text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped or stripped == "---":
            i += 1
            continue

        # Code block
        if stripped.startswith("```"):
            code_lines: List[str] = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            add_code_block(doc, "\n".join(code_lines))
            i += 1
            continue

        # Markdown table
        if stripped.startswith("|") and "|" in stripped[1:]:
            table_rows: List[List[str]] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                row_str = lines[i].strip().strip("|")
                cells = [c.strip() for c in row_str.split("|")]
                # Skip separator row (--- / :---)
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                    table_rows.append(cells)
                i += 1
            if table_rows:
                ncols = len(table_rows[0])
                tbl = doc.add_table(rows=len(table_rows), cols=ncols)
                tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
                set_table_borders(tbl, color_hex="CBD5E1", sz="4")
                for r_idx, row_vals in enumerate(table_rows):
                    prevent_row_split(tbl.rows[r_idx])
                    for c_idx in range(min(ncols, len(row_vals))):
                        cell = tbl.cell(r_idx, c_idx)
                        set_cell_margins(cell, top=70, bottom=70, left=100, right=100)
                        if r_idx == 0:
                            set_cell_shading(cell, "F1F5F9")
                        p = cell.paragraphs[0]
                        p.paragraph_format.space_before = Pt(0)
                        p.paragraph_format.space_after = Pt(0)
                        p.paragraph_format.line_spacing = 1.12
                        add_formatted_runs(p, row_vals[c_idx], base_bold=(r_idx == 0), size_pt=9.0)
                sp = doc.add_paragraph()
                sp.paragraph_format.space_after = Pt(4)
            continue

        # Headings inside markdown
        if stripped.startswith("#### "):
            add_sub_heading(doc, stripped[5:].strip(), level=3)
            i += 1
            continue
        if stripped.startswith("### "):
            add_sub_heading(doc, stripped[4:].strip(), level=2)
            i += 1
            continue
        if stripped.startswith("## "):
            add_sub_heading(doc, stripped[3:].strip(), level=2)
            i += 1
            continue
        if stripped.startswith("# "):
            add_sub_heading(doc, stripped[2:].strip(), level=2)
            i += 1
            continue

        # Bullet / Numbered items
        if stripped.startswith("- ") or stripped.startswith("* "):
            add_bullet_paragraph(doc, stripped[2:].strip(), "• ")
            i += 1
            continue

        num_match = re.match(r"^(\d+\.)\s+(.*)$", stripped)
        if num_match:
            add_bullet_paragraph(doc, num_match.group(2).strip(), f"{num_match.group(1)} ")
            i += 1
            continue

        # Normal paragraph (coalesce consecutive plain text lines)
        para_lines = [stripped]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt == "---"
                or nxt.startswith("#")
                or nxt.startswith("```")
                or nxt.startswith("|")
                or nxt.startswith("- ")
                or nxt.startswith("* ")
                or re.match(r"^\d+\.\s+", nxt)
            ):
                break
            para_lines.append(nxt)
            i += 1
        add_body_paragraph(doc, " ".join(para_lines))


def add_placeholder_box(doc: Document, label: str, image_path: Optional[Path] = None) -> None:
    if image_path and image_path.exists():
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(6)
        run = p.add_run()
        run.add_picture(str(image_path), width=Inches(5.8))
        return

    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    cell.width = Mm(170)
    set_cell_shading(cell, "FFFBEB")
    set_cell_margins(cell, top=100, bottom=100, left=140, right=140)
    set_table_borders(tbl, color_hex="D97706", sz="6")
    prevent_row_split(tbl.rows[0])

    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    add_text_with_highlights(p, label, bold=True, size_pt=9.5)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def audit_section_b_counts(sec_b_md: str) -> None:
    blocks = re.split(r"(?=^## Q1 — |^### Q\d+\.)", sec_b_md, flags=re.M)
    rows: List[Tuple[str, str, int, str]] = []
    for b in blocks:
        b = b.strip()
        if not (b.startswith("## Q1 — ") or b.startswith("### Q")):
            continue
        lines = b.splitlines()
        title = lines[0].lstrip("# ").strip()
        body = "\n".join(lines[1:]).strip()
        body_clean = re.sub(r"^#{1,6}\s*", "", body, flags=re.M)
        body_clean = re.sub(r"^```\w*\s*$|^---\s*$", "", body_clean, flags=re.M)
        wc = len(re.findall(r"\S+", body_clean))
        item_id = "Q1 (Cart)" if title.startswith("Q1 — ") else title.split(".", 1)[0]
        status = "PASS" if wc <= 150 else "OVER"
        rows.append((item_id, title, wc, status))

    audit_lines = [
        "# Section B Word Count & Compliance Audit",
        "",
        "Automated word-count check for Section B (`Q1 — Cart Mutation: Technical Justification` and `Q4`–`Q20`) against the **150 words maximum per answer** guideline.",
        "",
        "| Item ID | Question Title | Word Count | Limit | Status |",
        "| :--- | :--- | :---: | :---: | :---: |",
    ]
    for item_id, title, wc, status in rows:
        audit_lines.append(f"| {item_id} | {title} | {wc} | <= 150 | {status} |")
        assert wc <= 150, f"{item_id} exceeds 150 words ({wc})"

    audit_lines.extend(
        [
            "",
            "## Compliance Verification",
            f"- Total Section B technical answers audited: **{len(rows)}** (Q1 Cart Mutation Justification + Q4–Q20).",
            "- Behavioral & Fit Evaluation (Situations A–D): Verbatim choice numbers and choice statements preserved cleanly without lengthy justifications.",
            "- Every descriptive technical answer is verified strictly `<= 150` words.",
        ]
    )
    WORD_COUNT_AUDIT_PATH.write_text("\n".join(audit_lines) + "\n", encoding="utf-8")


def build_docx() -> None:
    sec0_md = (SUBMISSION_DIR / "Section_0.md").read_text(encoding="utf-8")
    sec_b_md = (SUBMISSION_DIR / "Section_B_Written_Answers.md").read_text(encoding="utf-8")
    q21_md = (SUBMISSION_DIR / "Q21_Technical_Article.md").read_text(encoding="utf-8")

    # Remove duplicate top headings from markdown snippets (we emit exact official headings)
    sec0_body = re.sub(r"^#\s+Section 0:.*?\n", "", sec0_md, count=1).strip()
    sec_b_body = re.sub(r"^#\s+Section B:.*?\n", "", sec_b_md, count=1).strip()
    q21_body = q21_md.replace("{{candidate_name}}", "[INSERT FULL NAME]").strip()

    audit_section_b_counts(sec_b_md)

    doc = Document()

    # Configure A4 page & margins cleanly
    section = doc.sections[0]
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.top_margin = Mm(18)
    section.bottom_margin = Mm(18)
    section.left_margin = Mm(18)
    section.right_margin = Mm(18)

    # Configure footer with dynamic Page X of Y
    footer = section.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    lrun = fp.add_run("Frugal Testing × BuildNexTech — AI-Native Software Engineer Intern   |   ")
    lrun.font.name = "Calibri"
    lrun.font.size = Pt(8.5)
    lrun.font.color.rgb = MUTED
    add_page_number_fields(fp)

    # Minimal Candidate Identification Header (Page 1 top — no standalone blank cover page or TOC)
    hdr_p = doc.add_paragraph()
    hdr_p.paragraph_format.space_before = Pt(0)
    hdr_p.paragraph_format.space_after = Pt(2)
    r_title = hdr_p.add_run("Frugal Testing × BuildNexTech — AI-Native Software Engineer Intern")
    r_title.bold = True
    r_title.font.name = "Calibri"
    r_title.font.size = Pt(16)
    r_title.font.color.rgb = NAVY

    sub_p = doc.add_paragraph()
    sub_p.paragraph_format.space_before = Pt(0)
    sub_p.paragraph_format.space_after = Pt(8)
    r_sub = sub_p.add_run("Consolidated Technical Screening Submission")
    r_sub.font.name = "Calibri"
    r_sub.font.size = Pt(11)
    r_sub.font.color.rgb = MUTED

    id_rows = [
        ("Full Name", "[INSERT FULL NAME]"),
        ("College / University", "[INSERT COLLEGE / UNIVERSITY NAME]"),
        ("Degree & Branch", "[INSERT DEGREE & BRANCH]"),
        ("Roll Number / Student ID", "[INSERT ROLL NUMBER / STUDENT ID]"),
        ("Email & Phone", "[INSERT EMAIL ADDRESS]  |  [INSERT PHONE NUMBER]"),
        ("Target Submission Filename", "[INSERT NAME_OF_CANDIDATE]_[INSERT COLLEGENAME]_[INSERT ROLL_NUMBER].pdf"),
    ]
    id_tbl = doc.add_table(rows=len(id_rows), cols=2)
    id_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(id_tbl, color_hex="CBD5E1", sz="4")
    for idx, (k, v) in enumerate(id_rows):
        prevent_row_split(id_tbl.rows[idx])
        c0, c1 = id_tbl.cell(idx, 0), id_tbl.cell(idx, 1)
        c0.width = Mm(52)
        c1.width = Mm(122)
        set_cell_shading(c0, "F1F5F9")
        set_cell_margins(c0, top=55, bottom=55, left=90, right=90)
        set_cell_margins(c1, top=55, bottom=55, left=90, right=90)
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_after = Pt(0)
        add_formatted_runs(p0, f"**{k}**", size_pt=9.5)
        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(0)
        add_formatted_runs(p1, v, size_pt=9.5)

    # 1. Section 0: Pre-Evaluation Disclosures & Alignment
    add_section_heading(doc, "Section 0: Pre-Evaluation Disclosures & Alignment")
    add_markdown_block(doc, sec0_body)

    # 2. Section A: Practical Anti-AI Engineering & Automation (EXACT PDF Page 3 Layout)
    add_section_heading(doc, "Section A: Practical Anti-AI Engineering & Automation")
    section_a_items = [
        (
            "Q1. Dynamic HTML5 Canvas State Drifts & Asynchronous Race Interceptions",
            "[INSERT Q1 GOOGLE DRIVE FOLDER LINK]",
            "Must contain your complete raw source code scripts for Q1 and a single, sequentially combined workflow video.",
        ),
        (
            "Q2. Cryptographic Replay Testing, Stateful Nonces & Hash-Chain API Chaining",
            "[INSERT Q2 GOOGLE DRIVE FOLDER LINK]",
            "Must contain your complete raw source code scripts for Q2 and a single, sequentially combined workflow video.",
        ),
        (
            "Q3. Sealed Closed-Boundary Shadow DOM Pathfinding & Accessibility Tree Refactoring",
            "[INSERT Q3 GOOGLE DRIVE FOLDER LINK]",
            "Must contain your complete engineering artifacts/scripts for Q3 and a single, sequentially combined workflow video.",
        ),
    ]
    for q_title, link_placeholder, contents_stmt in section_a_items:
        add_sub_heading(doc, q_title, level=2)
        p_link = doc.add_paragraph()
        p_link.paragraph_format.space_after = Pt(2)
        p_link.paragraph_format.keep_with_next = True
        add_formatted_runs(p_link, f"**Google Drive Folder Link:** {link_placeholder}")
        p_contents = doc.add_paragraph()
        p_contents.paragraph_format.space_after = Pt(8)
        add_formatted_runs(p_contents, f"**Folder Contents:** {contents_stmt}")

    # 3. Section B: Core Competencies, AI Reasoning & Scenarios
    add_section_heading(doc, "Section B: Core Competencies, AI Reasoning & Scenarios")
    add_markdown_block(doc, sec_b_body)

    # 4. Behavioral & Fit Evaluation (Psychological Alignment Profiles)
    add_section_heading(doc, "Behavioral & Fit Evaluation (Psychological Alignment Profiles)")
    behavioral_items = [
        (
            "Situation A: The Undocumented Legacy Crash",
            "Choice i",
            "I isolate the module, set up a local sandbox container, trace through the execution logs line-by-line, and consult the underlying system specifications to write a clean, long-term structural fix.",
        ),
        (
            "Situation B: Autonomous AI Agent Alignment Conflicts",
            "Choice i",
            "I pause the agent's deployment loop, perform a deep audit of the system prompt architecture, and embed strict structural constraints and stylistic linting rules to enforce absolute compliance with team conventions.",
        ),
        (
            "Situation C: Technical Ambiguity vs. Speed to Market",
            "Choice ii",
            "I deploy a simple end-to-end prototype structure immediately into the environment, using live system executions and iterative test failures to dynamically discover the true requirements and refine the code architecture on the fly.",
        ),
        (
            "Situation D: The Code-Coverage Metric Divergence",
            "Choice i",
            "I proactively raise the issue, challenge the absolute coverage metric, and advocate for shifting the team's focus toward deeper contract, mutation, and integration testing frameworks.",
        ),
    ]
    for sit_title, choice_num, choice_stmt in behavioral_items:
        add_sub_heading(doc, sit_title, level=2)
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.line_spacing = 1.15
        add_formatted_runs(
            p,
            f"[CANDIDATE TO CONFIRM SELECTION] **Selected Preference — {choice_num}:** {choice_stmt}",
        )

    # 5. Q21. Professional Technical Article Task
    add_section_heading(doc, "Q21. Professional Technical Article Task")
    add_markdown_block(doc, q21_body)

    # 6. Q22. Profile & Technical Portfolio Compilation
    add_section_heading(doc, "Q22. Profile & Technical Portfolio Compilation")
    add_sub_heading(doc, "1. Professional Credentials and Portfolio Links", level=2)
    creds = [
        "**Full Name:** [INSERT FULL NAME]",
        "**LinkedIn Profile Link:** [INSERT LINKEDIN PROFILE LINK]",
        "**Resume Download Link (PDF Format):** [INSERT RESUME PDF LINK]",
        "**Technical Repositories & Profiles (GitHub, LeetCode, HackerRank, etc.):**",
        "- GitHub Profile: https://github.com/akriti1305",
        "- Assignment Repository: https://github.com/akriti1305/Frugal-Testing-Assignment ([VERIFY REPOSITORY VISIBILITY — PRIVATE OR PUBLIC])",
        "- Additional Technical Profiles (LeetCode, HackerRank, Portfolio): [INSERT OTHER EXISTING TECHNICAL PROFILE LINKS, IF APPLICABLE]",
        "**Outstanding System Projects:** [INSERT PROJECT NAME, SHORT DESCRIPTION AND PROJECT LINK]",
    ]
    for c_line in creds:
        if c_line.startswith("- "):
            add_bullet_paragraph(doc, c_line[2:])
        else:
            add_body_paragraph(doc, c_line, space_after=4)

    add_sub_heading(doc, "2. Social Engagement Task", level=2)
    social_dir = SUBMISSION_DIR / "evidence" / "social_media"

    add_sub_heading(doc, "LinkedIn", level=3)
    linkedin_entries = [
        ("1. Frugal Testing", "https://www.linkedin.com/company/frugaltesting/", "01_linkedin_frugal.png", "[INSERT SCREENSHOT: FRUGAL TESTING LINKEDIN FOLLOW AND ENGAGEMENT]"),
        ("2. Rupesh Garg", "https://www.linkedin.com/in/rupeshgarg/", "02_linkedin_rupesh.png", "[INSERT SCREENSHOT: RUPESH GARG LINKEDIN FOLLOW AND ENGAGEMENT]"),
        ("3. Bharti Garg", "https://www.linkedin.com/in/bharti81/", "03_linkedin_bharti.png", "[INSERT SCREENSHOT: BHARTI GARG LINKEDIN FOLLOW AND ENGAGEMENT]"),
        ("4. BuildNexTech (BNXT)", "https://www.linkedin.com/company/buildnextech/", "04_linkedin_bnxt.png", "[INSERT SCREENSHOT: BUILDNEXTECH LINKEDIN FOLLOW AND ENGAGEMENT]"),
        ("5. LinkedIn Newsletter", "https://www.linkedin.com/newsletters/7142392448583876608/", "05_linkedin_newsletter.png", "[INSERT SCREENSHOT: LINKEDIN NEWSLETTER SUBSCRIPTION OR ENGAGEMENT]"),
    ]
    for label, url, fname, ph in linkedin_entries:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        add_formatted_runs(p, f"**{label}:** ")
        add_hyperlink(p, url, url)
        add_placeholder_box(doc, ph, social_dir / fname)

    other_socials = [
        ("Facebook", "Frugal Testing Facebook", "https://www.facebook.com/FrugalTest", "06_facebook.png", "[INSERT SCREENSHOT: FACEBOOK FOLLOW AND ENGAGEMENT]"),
        ("Instagram", "Frugal Testing Instagram", "https://instagram.com/frugaltesting", "07_instagram.png", "[INSERT SCREENSHOT: INSTAGRAM FOLLOW AND ENGAGEMENT]"),
        ("YouTube", "Frugal Testing YouTube Channel", "https://www.youtube.com/channel/UCjikgYGfeqU4ZPKQNm1V5tg/featured", "08_youtube.png", "[INSERT SCREENSHOT: YOUTUBE SUBSCRIPTION AND ENGAGEMENT]"),
    ]
    for grp, label, url, fname, ph in other_socials:
        add_sub_heading(doc, grp, level=3)
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        add_formatted_runs(p, f"**{label}:** ")
        add_hyperlink(p, url, url)
        add_placeholder_box(doc, ph, social_dir / fname)

    add_sub_heading(doc, "Official Websites", level=3)
    website_entries = [
        ("Frugal Testing", "https://frugaltesting.com/", "09_website_frugal.png", "[INSERT SCREENSHOT: FRUGAL TESTING WEBSITE VISIT]"),
        ("BuildNexTech", "https://buildnextech.com/", "10_website_bnxt.png", "[INSERT SCREENSHOT: BUILDNEXTECH WEBSITE VISIT]"),
    ]
    for label, url, fname, ph in website_entries:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        add_formatted_runs(p, f"**{label}:** ")
        add_hyperlink(p, url, url)
        add_placeholder_box(doc, ph, social_dir / fname)

    # 7. Q23. Video Evaluation Presentation (Video CV) — VERY END OF DOCUMENT
    add_section_heading(doc, "Q23. Video Evaluation Presentation (Video CV)")
    p_vcv = doc.add_paragraph()
    p_vcv.paragraph_format.space_after = Pt(6)
    add_formatted_runs(
        p_vcv,
        "**Google Drive Video CV Link:** [INSERT Q23 PERSONAL VIDEO CV GOOGLE DRIVE LINK]",
    )

    doc.save(str(DOCX_PATH))
    print(f"Saved editable Word document: {DOCX_PATH}")


def export_pdf_via_word() -> None:
    ps_script = f"""
    $word = $null
    $doc = $null
    try {{
        $word = New-Object -ComObject Word.Application
        $word.Visible = $false
        $word.DisplayAlerts = 0
        $doc = $word.Documents.Open("{str(DOCX_PATH)}", $false, $true)
        $doc.ExportAsFixedFormat("{str(PDF_PATH)}", 17)
        $doc.Close([ref]$false)
        $word.Quit()
    }} finally {{
        if ($doc -ne $null) {{ [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($doc) }}
        if ($word -ne $null) {{ [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) }}
    }}
    """
    subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps_script],
        check=True,
    )
    print(f"Exported draft PDF via Microsoft Word: {PDF_PATH}")


if __name__ == "__main__":
    build_docx()
    export_pdf_via_word()

