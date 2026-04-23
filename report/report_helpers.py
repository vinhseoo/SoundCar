"""
report_helpers.py
Các hàm dùng chung cho tất cả chapter.
"""
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ─── Màu sắc ─────────────────────────────────────────────────────────────────
C_DARK_BLUE  = (31,  78,  121)
C_BLUE       = (68,  114, 196)
C_MID_BLUE   = (0,   70,  127)
C_WHITE      = (255, 255, 255)
C_BLACK      = (0,   0,   0)

def set_font(run, name="Times New Roman", size=13, bold=False,
             italic=False, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    if color:
        run.font.color.rgb = RGBColor(*color)
    r = run._r
    rPr = r.get_or_add_rPr()
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)
    rFonts.set(qn("w:cs"),    name)
    rPr.insert(0, rFonts)

def para(doc, text="", align=WD_ALIGN_PARAGRAPH.JUSTIFY,
         size=13, bold=False, italic=False, space_before=0,
         space_after=6, color=None, first_line_indent=None, line_spacing=None):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after  = Pt(space_after)
    if first_line_indent is not None:
        pf.first_line_indent = Cm(first_line_indent)
    if line_spacing is not None:
        pf.line_spacing = Pt(line_spacing)
    if text:
        run = p.add_run(text)
        set_font(run, size=size, bold=bold, italic=italic, color=color)
    return p

def heading1(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(18)
    p.paragraph_format.space_after  = Pt(8)
    p.paragraph_format.line_spacing = Pt(20)
    run = p.add_run(text)
    set_font(run, size=15, bold=True, color=C_DARK_BLUE)
    return p

def heading2(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after  = Pt(6)
    run = p.add_run(text)
    set_font(run, size=13, bold=True, color=C_BLUE)
    return p

def heading3(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after  = Pt(4)
    run = p.add_run(text)
    set_font(run, size=13, bold=True, italic=True, color=C_MID_BLUE)
    return p

def body(doc, text, indent=True):
    """Đoạn văn thụt đầu dòng 1cm, căn đều 2 bên, cỡ 12."""
    p = para(doc, text, size=12, space_before=2, space_after=6,
             first_line_indent=1.0 if indent else None,
             line_spacing=18)
    return p

def body2(doc, text):
    """Đoạn văn không thụt đầu dòng (dùng sau tiêu đề con)."""
    return body(doc, text, indent=False)

def bullet(doc, text, level=0):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after  = Pt(3)
    p.paragraph_format.left_indent  = Cm(1.2 + level * 0.8)
    p.paragraph_format.line_spacing = Pt(17)
    run = p.add_run(("   " * level) + text)
    set_font(run, size=12)
    return p

def numbered(doc, text, level=0):
    p = doc.add_paragraph(style="List Number")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after  = Pt(3)
    p.paragraph_format.left_indent  = Cm(1.2 + level * 0.8)
    p.paragraph_format.line_spacing = Pt(17)
    run = p.add_run(text)
    set_font(run, size=12)
    return p

def code_block(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after  = Pt(6)
    p.paragraph_format.left_indent  = Cm(1)
    p.paragraph_format.line_spacing = Pt(14)
    run = p.add_run(text)
    run.font.name = "Courier New"
    run.font.size = Pt(9.5)
    run.font.color.rgb = RGBColor(0x1e, 0x1e, 0x2e)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"),   "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"),  "F0F4F8")
    p._p.get_or_add_pPr().append(shd)
    return p

def caption(doc, text):
    """Chú thích bảng/hình — in nghiêng, căn giữa."""
    p = para(doc, text, align=WD_ALIGN_PARAGRAPH.CENTER,
             size=11, italic=True, space_before=2, space_after=8)
    return p

def spacer(doc, lines=1):
    for _ in range(lines):
        para(doc, "", space_before=0, space_after=2)

def add_table(doc, headers, rows, col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    # Header
    hdr = table.rows[0]
    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"),   "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"),  "1F4E79")
        cell._tc.get_or_add_tcPr().append(shd)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after  = Pt(2)
        run = p.add_run(h)
        set_font(run, size=11, bold=True, color=C_WHITE)
    # Data
    for ri, row in enumerate(rows):
        tr = table.rows[ri + 1]
        fill = "EBF3FF" if ri % 2 == 0 else "FFFFFF"
        for ci, val in enumerate(row):
            cell = tr.cells[ci]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            shd = OxmlElement("w:shd")
            shd.set(qn("w:val"),   "clear")
            shd.set(qn("w:color"), "auto")
            shd.set(qn("w:fill"),  fill)
            cell._tc.get_or_add_tcPr().append(shd)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after  = Pt(1)
            run = p.add_run(str(val))
            set_font(run, size=11)
    if col_widths:
        for i, w in enumerate(col_widths):
            for row in table.rows:
                row.cells[i].width = Cm(w)
    spacer(doc)
    return table
