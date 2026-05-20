"""DOCX generation tools using python-docx.

Generates professional technical documents with:
- Cover page with project title and metadata
- Auto-generated table of contents with page numbers
- Heading hierarchy (Heading 1-3)
- Tables, images, appendices
- Consistent Chinese formatting (仿宋 body, 黑体 headings)
- Page numbering
"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml


def _set_cell_shading(cell, color: str):
    """Set cell background color."""
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _add_page_number(doc: Document):
    """Add page numbers to footer."""
    for section in doc.sections:
        footer = section.footer
        footer.is_linked_to_previous = False
        paragraph = footer.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

        run = paragraph.add_run()
        fld_char_begin = parse_xml(
            f'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>'
        )
        run._r.append(fld_char_begin)

        run2 = paragraph.add_run()
        instr = parse_xml(
            f'<w:instrText {nsdecls("w")} xml:space="preserve"> PAGE </w:instrText>'
        )
        run2._r.append(instr)

        run3 = paragraph.add_run()
        fld_char_end = parse_xml(
            f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>'
        )
        run3._r.append(fld_char_end)


def _add_toc(doc: Document):
    """Add a table of contents field."""
    paragraph = doc.add_paragraph()
    run = paragraph.add_run()

    fld_char_begin = parse_xml(
        f'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>'
    )
    run._r.append(fld_char_begin)

    run2 = paragraph.add_run()
    instr = parse_xml(
        f'<w:instrText {nsdecls("w")} xml:space="preserve">'
        f' TOC \\o "1-3" \\h \\z \\u </w:instrText>'
    )
    run2._r.append(instr)

    run3 = paragraph.add_run()
    fld_char_separate = parse_xml(
        f'<w:fldChar {nsdecls("w")} w:fldCharType="separate"/>'
    )
    run3._r.append(fld_char_separate)

    run4 = paragraph.add_run("(右键 → 更新域 以生成目录)")
    run4.font.size = Pt(10)
    run4.font.color.rgb = RGBColor(128, 128, 128)

    run5 = paragraph.add_run()
    fld_char_end = parse_xml(
        f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>'
    )
    run5._r.append(fld_char_end)


def generate_technical_document(filepath: str, params: dict) -> str:
    """Generate a complete technical document in DOCX format.

    Args:
        filepath: Output .docx file path
        params: Document specification:
            - title: Document title (appears on cover)
            - subtitle: Optional subtitle
            - author: Author name
            - date: Date string
            - chapters: List of dicts with heading, level (1-3), content paragraphs
            - tables: List of dicts with title, headers, rows
            - appendices: List of dicts with heading, content
    """
    doc = Document()

    # Page setup
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(2.5)

    # Set default font
    style = doc.styles['Normal']
    font = style.font
    font.name = '仿宋'
    font.size = Pt(12)
    style.element.rPr.rFonts.set(qn('w:eastAsia'), '仿宋')

    # Configure heading styles
    for i in range(1, 4):
        heading_style = doc.styles[f'Heading {i}']
        heading_font = heading_style.font
        heading_font.name = '黑体'
        heading_style.element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
        heading_font.color.rgb = RGBColor(0, 0, 0)
        if i == 1:
            heading_font.size = Pt(18)
        elif i == 2:
            heading_font.size = Pt(14)
        else:
            heading_font.size = Pt(13)

    title = params.get("title", "技术文档")
    subtitle = params.get("subtitle", "")
    author = params.get("author", "")
    date_str = params.get("date", "")

    # Cover page
    for _ in range(6):
        doc.add_paragraph()

    title_para = doc.add_paragraph()
    title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_run = title_para.add_run(title)
    title_run.font.size = Pt(26)
    title_run.font.name = '黑体'
    title_run.element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
    title_run.bold = True

    if subtitle:
        doc.add_paragraph()
        sub_para = doc.add_paragraph()
        sub_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        sub_run = sub_para.add_run(subtitle)
        sub_run.font.size = Pt(16)
        sub_run.font.name = '黑体'
        sub_run.element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')

    for _ in range(4):
        doc.add_paragraph()

    if author:
        a_para = doc.add_paragraph()
        a_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        a_run = a_para.add_run(author)
        a_run.font.size = Pt(14)

    if date_str:
        d_para = doc.add_paragraph()
        d_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        d_run = d_para.add_run(date_str)
        d_run.font.size = Pt(12)

    doc.add_page_break()

    # Table of Contents
    toc_heading = doc.add_paragraph("目录")
    toc_heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
    toc_heading.style = doc.styles['Heading 1']
    _add_toc(doc)
    doc.add_page_break()

    # Chapters
    chapters = params.get("chapters", [
        {"heading": "第一章 概述", "level": 1, "content": ["内容待补充。"]},
    ])

    for chapter in chapters:
        heading_text = chapter.get("heading", "")
        level = chapter.get("level", 1)
        content = chapter.get("content", [])

        heading = doc.add_heading(heading_text, level=level)

        for para_text in content:
            p = doc.add_paragraph(para_text)
            p.paragraph_format.first_line_indent = Cm(0.74)
            p.paragraph_format.line_spacing = 1.5

    # Tables
    tables = params.get("tables", [])
    for table_spec in tables:
        tbl_title = table_spec.get("title", "")
        headers = table_spec.get("headers", [])
        rows = table_spec.get("rows", [])

        if tbl_title:
            doc.add_paragraph(tbl_title, style='Caption')

        if not headers:
            continue

        table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
        table.style = 'Table Grid'

        # Header row
        for i, header_text in enumerate(headers):
            cell = table.rows[0].cells[i]
            cell.text = header_text
            _set_cell_shading(cell, "D9E2F3")
            for paragraph in cell.paragraphs:
                paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                for run in paragraph.runs:
                    run.bold = True
                    run.font.size = Pt(10)

        # Data rows
        for r, row in enumerate(rows):
            for c, cell_text in enumerate(row):
                if c < len(headers):
                    table.rows[r + 1].cells[c].text = str(cell_text)

        doc.add_paragraph()

    # Appendices
    appendices = params.get("appendices", [])
    if appendices:
        doc.add_page_break()
        doc.add_heading("附录", level=1)
        for appendix in appendices:
            doc.add_heading(appendix.get("heading", "附录"), level=2)
            for para in appendix.get("content", []):
                p = doc.add_paragraph(para)
                p.paragraph_format.first_line_indent = Cm(0.74)

    _add_page_number(doc)
    doc.save(filepath)
    return filepath
