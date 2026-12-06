"""Editable Word companion to the existing PDF report; no live project operations."""
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

from build_report import PAGES

ROOT = Path(__file__).resolve().parents[2]
GREEN = "183E35"


def cell_text(cell, text, size=9):
    cell.text = str(text).replace(" | ", "; ")
    for para in cell.paragraphs:
        para.paragraph_format.space_after = Pt(1)
        para.paragraph_format.line_spacing = 1.05
        for run in para.runs:
            run.font.name = "Arial"
            run.font.size = Pt(size)


def table(doc, headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    if widths:
        for col, width in zip(t.columns, widths):
            col.width = Inches(width / 72)
    for c, text in zip(t.rows[0].cells, headers):
        cell_text(c, text)
        shade = OxmlElement("w:shd"); shade.set(qn("w:fill"), "EDF2EE")
        c._tc.get_or_add_tcPr().append(shade)
        for r in c.paragraphs[0].runs:
            r.bold = True
    repeat = OxmlElement("w:tblHeader")
    t.rows[0]._tr.get_or_add_trPr().append(repeat)
    for row in rows:
        for c, text in zip(t.add_row().cells, row):
            cell_text(c, text)
    for row in t.rows:
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for c, width in zip(row.cells, widths or [510/len(headers)]*len(headers)):
            c.width = Inches(width/72)
            tcpr = c._tc.get_or_add_tcPr()
            borders = OxmlElement("w:tcBorders")
            bottom = OxmlElement("w:bottom")
            for key, val in [("val", "single"), ("sz", "3"), ("color", "D9D9D9")]:
                bottom.set(qn("w:"+key), val)
            borders.append(bottom); tcpr.append(borders)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)
    return t


def main():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(8.2677); section.page_height = Inches(11.6929)
    section.top_margin = Inches(.66); section.bottom_margin = Inches(.60)
    section.left_margin = Inches(.58); section.right_margin = Inches(.58)
    section.header_distance = Inches(.23); section.footer_distance = Inches(.23)
    for name in ["Normal", "Title", "Heading 1", "Heading 2", "Caption", "Header", "Footer"]:
        style = doc.styles[name]
        style.font.name = "Arial"
        style.font.color.rgb = RGBColor.from_string(GREEN)
        style.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "Arial")
    normal = doc.styles["Normal"]
    normal.font.size = Pt(10.3)
    normal.paragraph_format.line_spacing = 1.08
    normal.paragraph_format.space_after = Pt(6)
    for name, size in [("Title", 26), ("Heading 1", 19), ("Heading 2", 11.5)]:
        st = doc.styles[name]; st.font.size = Pt(size); st.font.bold = True
        st.paragraph_format.space_before = Pt(6)
        st.paragraph_format.space_after = Pt(8)
        st.paragraph_format.keep_with_next = True
    for border in doc.styles["Title"].element.xpath("./w:pPr/w:pBdr"):
        border.getparent().remove(border)
    header = section.header.paragraphs[0]
    header.text = "FIELDNOTE - CS4032 SOFTWARE CONSTRUCTION AND DEVELOPMENT"
    header.runs[0].font.size = Pt(8)
    foot = section.footer.paragraphs[0]
    foot.add_run("Shayan Tariq 24I-3024; Mahrukh Masroor 24I-0778; 06 Dec 2026")
    for r in foot.runs: r.font.size = Pt(8)
    tab = OxmlElement("w:ptab")
    for key, value in [("alignment", "right"), ("relativeTo", "margin"), ("leader", "none")]:
        tab.set(qn("w:"+key), value)
    foot.add_run()._r.append(tab)
    field = OxmlElement("w:fldSimple"); field.set(qn("w:instr"), "PAGE")
    foot._p.append(field)
    for i, (num, title, blocks) in enumerate(PAGES):
        if i: doc.add_page_break()
        k = doc.add_paragraph(f"{num} / PROJECT REPORT")
        k.runs[0].font.size = Pt(8); k.runs[0].bold = True
        k.runs[0].font.color.rgb = RGBColor.from_string("8B611B")
        k.paragraph_format.keep_with_next = True
        doc.add_paragraph(title, "Title" if i == 0 else "Heading 1")
        for b in blocks:
            kind = b[0]
            if kind in {"p", "small", "k", "h"}:
                text = b[1].replace(" | ", "\n")
                if kind == "h":
                    doc.add_paragraph(text, "Heading 2")
                else:
                    para = doc.add_paragraph(text)
                    if kind in {"small", "k"}:
                        for r in para.runs: r.font.size = Pt(8.5)
                        para.paragraph_format.line_spacing = 1.0
                    if kind == "k":
                        para.runs[0].bold = True
                        para.paragraph_format.keep_with_next = True
            elif kind == "t":
                table(doc, b[1], b[2], b[3])
            elif kind == "diagram":
                doc.add_picture(str(ROOT/"tmp/docx/architecture.png"), width=Inches(7.03))
            elif kind == "matrices":
                outer = doc.add_table(rows=1, cols=2); outer.autofit = False
                for col in outer.columns: col.width = Inches(3.5)
                for c, label in zip(outer.rows[0].cells, ["Holdout before tuning", "Holdout after tuning"]):
                    cell_text(c, label, 10)
                    t = c.add_table(rows=5, cols=5)
                    for col, v in enumerate(["Human", "GO", "P", "NO", "IE"]):
                        cell_text(t.cell(0,col), v, 8)
                    for row, v in enumerate(["GO", "P", "NO", "IE"],1):
                        cell_text(t.cell(row,0),v,8)
                        for col in range(1,5): cell_text(t.cell(row,col),"NR",8)
                legend = doc.add_paragraph("Rows: human; columns: system. P = PIVOT; NO = NO-GO; IE = INSUFFICIENT EVIDENCE. NR = not run.")
                for r in legend.runs: r.font.size = Pt(8.5)
    doc.core_properties.title = "Fieldnote - CS4032 project report"
    doc.core_properties.author = "Shayan Tariq and Mahrukh Masroor"
    doc.core_properties.subject = "Editable companion to the ten-page PDF report"
    path = ROOT/"output/docx/fieldnote-final-report.docx"
    path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(path)
    reopened = Document(path)
    assert len(reopened.tables) >= 10
    assert any("Fine-tuning and model comparison" in p.text for p in reopened.paragraphs)
    print(f"Created {path}; {len(reopened.paragraphs)} paragraphs, {len(reopened.tables)} native tables.")


if __name__ == "__main__":
    main()
