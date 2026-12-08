# -*- coding: utf-8 -*-
"""
Mini Project Report Generator for Smart Expense Analyzer
Adhering to MITS MCA 2025-27 Batch Detailed Guidelines:
- Font: Times New Roman
- Title: 18pt bold capitals centered
- Chapter headings: 16pt bold capitals centered
- Section headings: 14pt bold capitals left
- Subsection headings: 12pt bold sentence case left
- Body text: 12pt 1.5 line spacing justified
- Header: MCA 2025-27 Batch | Smart Expense Analyzer (10pt TNR)
- Footer: Department of Computer Applications, MITS | Page No: (10pt TNR)
- Margins: Left 30mm, Right 24mm, Top 24mm, Bottom 24mm
"""

import os
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor, Mm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def create_report():
    doc = Document()

    # 1. Page Margins Setup (A4 size, Binding Left 30mm, Others 24mm)
    sections = doc.sections
    for section in sections:
        section.page_width = Mm(210)
        section.page_height = Mm(297)
        section.left_margin = Mm(30)
        section.right_margin = Mm(24)
        section.top_margin = Mm(24)
        section.bottom_margin = Mm(24)
        section.header_distance = Mm(12)
        section.footer_distance = Mm(12)

    # 2. Configure Default Style
    style_normal = doc.styles['Normal']
    font_normal = style_normal.font
    font_normal.name = 'Times New Roman'
    font_normal.size = Pt(12)
    font_normal.color.rgb = RGBColor(0, 0, 0)
    style_normal.paragraph_format.line_spacing = 1.5
    style_normal.paragraph_format.space_after = Pt(6)
    style_normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    # XML Helper for dynamic Page Number in footer
    def add_page_number_field(run):
        fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls('w'))
        instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls('w'))
        fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls('w'))
        fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls('w'))
        run._r.append(fldChar1)
        run._r.append(instrText)
        run._r.append(fldChar2)
        run._r.append(fldChar3)

    # Setup Header & Footer on section
    body_section = doc.sections[0]
    body_section.different_first_page_header_footer = True

    # Body Header Table (Left: MCA 2025-27 Batch, Right: Smart Expense Analyzer)
    header = body_section.header
    header_tbl = header.add_table(rows=1, cols=2, width=Mm(156))
    header_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell_l, cell_r = header_tbl.rows[0].cells
    cell_l.width = Mm(78)
    cell_r.width = Mm(78)
    
    p_hl = cell_l.paragraphs[0]
    p_hl.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_hl.paragraph_format.space_after = Pt(0)
    p_hl.paragraph_format.line_spacing = 1.0
    r_hl = p_hl.add_run("MCA 2025-27 Batch")
    r_hl.font.name = 'Times New Roman'
    r_hl.font.size = Pt(10)
    r_hl.font.italic = True

    p_hr = cell_r.paragraphs[0]
    p_hr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_hr.paragraph_format.space_after = Pt(0)
    p_hr.paragraph_format.line_spacing = 1.0
    r_hr = p_hr.add_run("Smart Expense Analyzer")
    r_hr.font.name = 'Times New Roman'
    r_hr.font.size = Pt(10)
    r_hr.font.bold = True

    # Body Footer Table (Left: Dept of Computer Applications, MITS, Right: Page No: [PAGE])
    footer = body_section.footer
    footer_tbl = footer.add_table(rows=1, cols=2, width=Mm(156))
    footer_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell_fl, cell_fr = footer_tbl.rows[0].cells
    cell_fl.width = Mm(110)
    cell_fr.width = Mm(46)

    p_fl = cell_fl.paragraphs[0]
    p_fl.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_fl.paragraph_format.space_after = Pt(0)
    p_fl.paragraph_format.line_spacing = 1.0
    r_fl = p_fl.add_run("Department of Computer Applications, MITS")
    r_fl.font.name = 'Times New Roman'
    r_fl.font.size = Pt(10)

    p_fr = cell_fr.paragraphs[0]
    p_fr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_fr.paragraph_format.space_after = Pt(0)
    p_fr.paragraph_format.line_spacing = 1.0
    r_fr_lbl = p_fr.add_run("Page No: ")
    r_fr_lbl.font.name = 'Times New Roman'
    r_fr_lbl.font.size = Pt(10)
    r_fr_num = p_fr.add_run()
    r_fr_num.font.name = 'Times New Roman'
    r_fr_num.font.size = Pt(10)
    r_fr_num.font.bold = True
    add_page_number_field(r_fr_num)

    # Styling Helper Functions
    def add_title(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(24)
        p.paragraph_format.space_after = Pt(18)
        p.paragraph_format.line_spacing = 1.3
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(18)
        run.font.bold = True
        return p

    def add_chapter_heading(chap_num, title):
        p_num = doc.add_paragraph()
        p_num.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_num.paragraph_format.space_before = Pt(24)
        p_num.paragraph_format.space_after = Pt(4)
        p_num.paragraph_format.line_spacing = 1.2
        r_num = p_num.add_run(f"CHAPTER {chap_num}")
        r_num.font.name = 'Times New Roman'
        r_num.font.size = Pt(16)
        r_num.font.bold = True

        p_t = doc.add_paragraph()
        p_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_t.paragraph_format.space_before = Pt(0)
        p_t.paragraph_format.space_after = Pt(18)
        p_t.paragraph_format.line_spacing = 1.2
        r_t = p_t.add_run(title.upper())
        r_t.font.name = 'Times New Roman'
        r_t.font.size = Pt(16)
        r_t.font.bold = True
        return p_t

    def add_preliminary_heading(title):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(20)
        p.paragraph_format.space_after = Pt(16)
        r = p.add_run(title.upper())
        r.font.name = 'Times New Roman'
        r.font.size = Pt(16)
        r.font.bold = True
        return p

    def add_section_heading(num_str, title):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.3
        r = p.add_run(f"{num_str}  {title.upper()}")
        r.font.name = 'Times New Roman'
        r.font.size = Pt(14)
        r.font.bold = True
        return p

    def add_subsection_heading(num_str, title):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.3
        r = p.add_run(f"{num_str}  {title}")
        r.font.name = 'Times New Roman'
        r.font.size = Pt(12)
        r.font.bold = True
        return p

    def add_paragraph_heading(title):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(title)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(12)
        r.font.bold = True
        return p

    def add_body(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(6)
        r = p.add_run(text)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(12)
        return p

    def add_bullet(bold_prefix, text):
        p = doc.add_paragraph(style='List Bullet')
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(4)
        if bold_prefix:
            r_pre = p.add_run(bold_prefix + ": ")
            r_pre.font.name = 'Times New Roman'
            r_pre.font.size = Pt(12)
            r_pre.font.bold = True
        r_txt = p.add_run(text)
        r_txt.font.name = 'Times New Roman'
        r_txt.font.size = Pt(12)
        return p

    def format_table(table, col_widths, headers, data):
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        # Borders XML
        tblPr = table._tbl.tblPr
        tblBorders = parse_xml(
            r'<w:tblBorders %s><w:top w:val="single" w:sz="6" w:space="0" w:color="333333"/>'
            r'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="333333"/>'
            r'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>'
            r'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>'
            r'<w:left w:val="single" w:sz="4" w:space="0" w:color="333333"/>'
            r'<w:right w:val="single" w:sz="4" w:space="0" w:color="333333"/></w:tblBorders>' % nsdecls('w')
        )
        tblPr.append(tblBorders)

        # Header Row
        hdr_row = table.rows[0]
        for idx, h_text in enumerate(headers):
            cell = hdr_row.cells[idx]
            cell.width = Mm(col_widths[idx])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            shd = parse_xml(r'<w:shd %s w:val="clear" w:color="auto" w:fill="2C3E50"/>' % nsdecls('w'))
            cell._tc.get_or_add_tcPr().append(shd)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(h_text)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(11)
            r.font.bold = True
            r.font.color.rgb = RGBColor(255, 255, 255)

        # Data Rows
        for r_idx, row_values in enumerate(data):
            row = table.add_row()
            fill_color = "F8F9FA" if r_idx % 2 == 1 else "FFFFFF"
            for c_idx, val in enumerate(row_values):
                cell = row.cells[c_idx]
                cell.width = Mm(col_widths[c_idx])
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                if fill_color != "FFFFFF":
                    shd = parse_xml(r'<w:shd %s w:val="clear" w:color="auto" w:fill="%s"/>' % (nsdecls('w'), fill_color))
                    cell._tc.get_or_add_tcPr().append(shd)
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx > 0 else WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(3)
                p.paragraph_format.space_after = Pt(3)
                p.paragraph_format.line_spacing = 1.15
                r = p.add_run(str(val))
                r.font.name = 'Times New Roman'
                r.font.size = Pt(10.5)

    def add_table_title(table_num, title):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(f"Table {table_num}: {title}")
        r.font.name = 'Times New Roman'
        r.font.size = Pt(11)
        r.font.bold = True
        return p

    def add_figure_caption(fig_num, title):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(12)
        r = p.add_run(f"Fig. {fig_num}: {title}")
        r.font.name = 'Times New Roman'
        r.font.size = Pt(11)
        r.font.bold = True
        return p

    def add_code_block(code_text):
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell = tbl.rows[0].cells[0]
        cell.width = Mm(156)
        shd = parse_xml(r'<w:shd %s w:val="clear" w:color="auto" w:fill="F4F6F7"/>' % nsdecls('w'))
        cell._tc.get_or_add_tcPr().append(shd)
        tblBorders = parse_xml(
            r'<w:tblBorders %s><w:top w:val="single" w:sz="4" w:space="0" w:color="BDC3C7"/>'
            r'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="BDC3C7"/>'
            r'<w:left w:val="single" w:sz="12" w:space="0" w:color="3498DB"/>'
            r'<w:right w:val="single" w:sz="4" w:space="0" w:color="BDC3C7"/></w:tblBorders>' % nsdecls('w')
        )
        tbl._tbl.tblPr.append(tblBorders)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run(code_text)
        r.font.name = 'Consolas'
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(44, 62, 80)
        p_space = doc.add_paragraph()
        p_space.paragraph_format.space_before = Pt(0)
        p_space.paragraph_format.space_after = Pt(4)

    # ==========================================
    # 1. FRONT PAGE / COVER PAGE
    # ==========================================
    p_cov_title = doc.add_paragraph()
    p_cov_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cov_title.paragraph_format.space_before = Pt(12)
    p_cov_title.paragraph_format.space_after = Pt(12)
    p_cov_title.paragraph_format.line_spacing = 1.3
    r = p_cov_title.add_run("SMART EXPENSE ANALYZER:\nAN AI-POWERED PERSONAL FINANCIAL MANAGEMENT AND PREDICTIVE ANALYTICS SYSTEM")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(18)
    r.font.bold = True

    p_cov_sub = doc.add_paragraph()
    p_cov_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cov_sub.paragraph_format.space_before = Pt(16)
    p_cov_sub.paragraph_format.space_after = Pt(12)
    r = p_cov_sub.add_run(
        "A MINI PROJECT REPORT\n"
        "SUBMITTED IN PARTIAL FULFILLMENT OF THE REQUIREMENTS\n"
        "FOR THE AWARD OF THE DEGREE OF\n\n"
        "MASTER OF COMPUTER APPLICATIONS\n\n"
        "S3 MCA A250201/CA330V MINI PROJECT"
    )
    r.font.name = 'Times New Roman'
    r.font.size = Pt(13)
    r.font.bold = True

    p_cov_by = doc.add_paragraph()
    p_cov_by.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cov_by.paragraph_format.space_before = Pt(20)
    p_cov_by.paragraph_format.space_after = Pt(16)
    r = p_cov_by.add_run("Submitted by\n\n")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(12)
    r.font.italic = True
    r_name = p_cov_by.add_run("ARYA GOPALAKRISHNAN\n(Reg. No: [Roll / Register No])")
    r_name.font.name = 'Times New Roman'
    r_name.font.size = Pt(14)
    r_name.font.bold = True

    p_cov_guide = doc.add_paragraph()
    p_cov_guide.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cov_guide.paragraph_format.space_before = Pt(16)
    p_cov_guide.paragraph_format.space_after = Pt(20)
    r = p_cov_guide.add_run("Under the Guidance of\n\n")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(12)
    r.font.italic = True
    r_g = p_cov_guide.add_run("[Guide Name]\nAssistant Professor, Dept. of Computer Applications")
    r_g.font.name = 'Times New Roman'
    r_g.font.size = Pt(13)
    r_g.font.bold = True

    p_cov_inst = doc.add_paragraph()
    p_cov_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cov_inst.paragraph_format.space_before = Pt(24)
    p_cov_inst.paragraph_format.space_after = Pt(0)
    r = p_cov_inst.add_run(
        "DEPARTMENT OF COMPUTER APPLICATIONS\n"
        "MUTHOOT INSTITUTE OF TECHNOLOGY AND SCIENCE (MITS)\n"
        "VARIKOLI P.O., PUTHENCRUZ, ERNAKULAM - 682308\n"
        "OCTOBER 2026\n"
        "MCA 2025-27 BATCH"
    )
    r.font.name = 'Times New Roman'
    r.font.size = Pt(12)
    r.font.bold = True

    doc.add_page_break()

    # ==========================================
    # 2. BONAFIDE CERTIFICATE
    # ==========================================
    add_preliminary_heading("Bonafide Certificate")

    p_cert = doc.add_paragraph()
    p_cert.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_cert.paragraph_format.line_spacing = 1.5
    p_cert.paragraph_format.space_after = Pt(16)
    r = p_cert.add_run(
        "This is to certify that the mini-project report entitled "
    )
    r.font.name = 'Times New Roman'; r.font.size = Pt(12)
    r_title = p_cert.add_run('"SMART EXPENSE ANALYZER: AN AI-POWERED PERSONAL FINANCIAL MANAGEMENT AND PREDICTIVE ANALYTICS SYSTEM" ')
    r_title.font.name = 'Times New Roman'; r_title.font.size = Pt(12); r_title.font.bold = True
    r2 = p_cert.add_run(
        "is a bonafide record of work carried out by "
    )
    r2.font.name = 'Times New Roman'; r2.font.size = Pt(12)
    r_sname = p_cert.add_run("ARYA GOPALAKRISHNAN (Register No: [Register Number]) ")
    r_sname.font.name = 'Times New Roman'; r_sname.font.size = Pt(12); r_sname.font.bold = True
    r3 = p_cert.add_run(
        "in partial fulfillment of the requirements for the award of the degree of Master of Computer Applications "
        "(MCA) of APJ Abdul Kalam Technological University, Thiruvananthapuram, Kerala, during the academic period 2025–2027."
    )
    r3.font.name = 'Times New Roman'; r3.font.size = Pt(12)

    doc.add_paragraph().paragraph_format.space_after = Pt(40)

    # Signature Block Table
    sig_tbl = doc.add_table(rows=2, cols=3)
    sig_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    c1, c2, c3 = sig_tbl.rows[0].cells
    c1.paragraphs[0].text = "______________________\nProject Guide\n[Guide Name]\nAssistant Professor"
    c2.paragraphs[0].text = "______________________\nProject Coordinator\n[Coordinator Name]\nAssistant Professor"
    c3.paragraphs[0].text = "______________________\nHead of the Department\n[HOD Name]\nProfessor & Head"
    for cell in (c1, c2, c3):
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        cell.paragraphs[0].runs[0].font.name = 'Times New Roman'
        cell.paragraphs[0].runs[0].font.size = Pt(11)

    doc.add_paragraph().paragraph_format.space_after = Pt(30)
    p_ext = doc.add_paragraph()
    p_ext.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = p_ext.add_run("Internal Examiner: ______________________             External Examiner: ______________________")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(11)

    doc.add_page_break()

    # ==========================================
    # 3. DECLARATION
    # ==========================================
    add_preliminary_heading("Declaration")

    add_body(
        "I, ARYA GOPALAKRISHNAN, hereby declare that the mini-project report entitled "
        "\"SMART EXPENSE ANALYZER: AN AI-POWERED PERSONAL FINANCIAL MANAGEMENT AND PREDICTIVE ANALYTICS SYSTEM\" "
        "submitted to the Department of Computer Applications, Muthoot Institute of Technology and Science (MITS), "
        "Varikoli, Puthencruz, in partial fulfillment of the requirements for the award of the Degree of Master of "
        "Computer Applications (MCA), is a record of original work carried out by me under the supervision and guidance "
        "of [Guide Name], Assistant Professor, Department of Computer Applications."
    )
    add_body(
        "I further declare that this report has not formed the basis for the award of any Degree, Diploma, Associateship, "
        "Fellowship, or any other similar title to any candidate of any University or Institution previously."
    )

    doc.add_paragraph().paragraph_format.space_after = Pt(40)

    p_dec_sign = doc.add_paragraph()
    p_dec_sign.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = p_dec_sign.add_run(
        "ARYA GOPALAKRISHNAN\n"
        "Reg. No: [Register Number]\n"
        "S3 MCA (2025-27 Batch)\n"
        "Department of Computer Applications, MITS\n\n"
        "Place: Puthencruz\n"
        "Date: October 2026"
    )
    r.font.name = 'Times New Roman'; r.font.size = Pt(12)

    doc.add_page_break()

    # ==========================================
    # 4. ACKNOWLEDGEMENT
    # ==========================================
    add_preliminary_heading("Acknowledgement")

    add_body(
        "First and foremost, I express my deepest gratitude to Almighty God for the immense blessings, wisdom, "
        "and endurance bestowed upon me throughout the completion of this mini-project."
    )
    add_body(
        "I express my sincere gratitude and indebtedness to our respected Principal, Dr. [Principal Name], Muthoot Institute "
        "of Technology and Science (MITS), for extending all required infrastructure, moral support, and academic facilities."
    )
    add_body(
        "I convey my deep sense of gratitude to Dr. / Prof. [HOD Name], Head of the Department of Computer Applications, "
        "for continuous encouragement, valuable suggestions, and supportive academic ambience throughout this semester."
    )
    add_body(
        "I am profoundly grateful to my project coordinator, [Coordinator Name], Assistant Professor, Department of "
        "Computer Applications, for timely guidance, periodic progress reviews, and constructive evaluations."
    )
    add_body(
        "I take immense pleasure in expressing my profound thankfulness to my Project Guide, [Guide Name], Assistant Professor, "
        "Department of Computer Applications, for expert guidance, insightful technical recommendations, constant inspiration, "
        "and patient mentorship during the architecture, mathematical model design, and implementation of this software."
    )
    add_body(
        "I also extend my sincere appreciation to all the respected teaching and non-teaching faculty members of the "
        "Department of Computer Applications for their invaluable assistance and co-operation."
    )
    add_body(
        "Finally, I express my heartfelt gratitude to my beloved parents, family members, and friends for their endless "
        "prayers, unconditional support, understanding, and encouragement throughout my academic journey."
    )

    doc.add_paragraph().paragraph_format.space_after = Pt(30)
    p_ack_sign = doc.add_paragraph()
    p_ack_sign.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = p_ack_sign.add_run("ARYA GOPALAKRISHNAN")
    r.font.name = 'Times New Roman'; r.font.size = Pt(12); r.font.bold = True

    doc.add_page_break()

    # ==========================================
    # 5. ABSTRACT
    # ==========================================
    add_preliminary_heading("Abstract")

    add_body(
        "In modern society, financial discipline and systematic expenditure management are vital competencies for both "
        "individuals and households. However, traditional personal finance mechanisms—predominantly manual paper-based logbooks "
        "and disconnected spreadsheets—suffer from tedious manual entry, absence of proactive fiscal controls, zero foresight "
        "into end-of-month financial trajectories, and high attrition rates among users. To address these critical challenges, "
        "this project develops the 'Smart Expense Analyzer', a robust, intelligent, and cloud-ready web application engineered "
        "with Python and the Django enterprise framework."
    )
    add_body(
        "The core architectural innovation of Smart Expense Analyzer is its multi-tier Predictive Analytics Engine. Rather than "
        "serving merely as a passive historical ledger, the platform implements a blended velocity burn-rate mathematical model "
        "that continuously evaluates current month day-by-day spending alongside weighted historical baselines. This enables "
        "precise End-of-Month (EOM) total expenditure projections and category-wise spending forecasts using Weighted Moving "
        "Averages (WMA). Furthermore, the system incorporates an autonomous Budget Recommendation Engine derived from empirical "
        "50/30/20 financial allocation principles, coupled with a dynamic two-stage proactive alerting system that flags budget "
        "approaching thresholds (80%) and breaches (100%)."
    )
    add_body(
        "The application architecture strictly adopts the Model-View-Template (MVT) pattern, providing secure multi-user role "
        "profiling, recurring and ad-hoc income streams management, category-indexed expenditure tracking, and rich visual "
        "analytics via responsive interactive dashboards. In addition, the system provides automated, enterprise-grade report "
        "generation, synthesizing complete monthly and annual financial statements into downloadable PDF documents (via ReportLab) "
        "and Excel spreadsheets (via OpenPyXL). Rigorous functional, algorithmic, and user acceptance testing validates that the "
        "proposed platform drastically enhances financial awareness, minimizes budget overruns by providing early foresight, "
        "and delivers an intuitive, accessible, and mathematically sound financial governance solution."
    )

    p_kw = doc.add_paragraph()
    p_kw.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_kw.paragraph_format.space_before = Pt(12)
    r_kw_lbl = p_kw.add_run("Keywords: ")
    r_kw_lbl.font.name = 'Times New Roman'; r_kw_lbl.font.size = Pt(12); r_kw_lbl.font.bold = True
    r_kw = p_kw.add_run("Smart Expense Analyzer, Django MVT Framework, Predictive Burn Rate Modeling, Weighted Moving Average, Budget Automation, Proactive Alerts, Financial Analytics.")
    r_kw.font.name = 'Times New Roman'; r_kw.font.size = Pt(12); r_kw.font.italic = True

    doc.add_page_break()

    # ==========================================
    # 6. TABLE OF CONTENTS
    # ==========================================
    add_preliminary_heading("Table of Contents")

    toc_data = [
        ("Front Page", "i"),
        ("Bonafide Certificate", "ii"),
        ("Declaration", "iii"),
        ("Acknowledgement", "iv"),
        ("Abstract", "v"),
        ("List of Symbols", "viii"),
        ("List of Abbreviations", "ix"),
        ("List of Figures", "x"),
        ("List of Tables", "xi"),
        ("CHAPTER 1: INTRODUCTION", "1"),
        ("    1.1 Background and Motivation", "1"),
        ("    1.2 Problem Statement", "3"),
        ("    1.3 Objectives of the Project", "4"),
        ("    1.4 Scope and Limitations", "5"),
        ("    1.5 Organization of the Report", "6"),
        ("CHAPTER 2: LITERATURE SURVEY & COMPARATIVE STUDY", "7"),
        ("    2.1 Overview of Modern Personal Financial Management", "7"),
        ("    2.2 Review of Related Works and Existing Solutions", "9"),
        ("    2.3 Critical Limitations in Existing Methodologies", "11"),
        ("    2.4 Proposed Smart Expense Analyzer Architecture", "13"),
        ("    2.5 Comparative Analysis Matrix", "15"),
        ("CHAPTER 3: SYSTEM REQUIREMENTS SPECIFICATION (SRS)", "17"),
        ("    3.1 General System Description", "17"),
        ("    3.2 Hardware Requirements", "18"),
        ("    3.3 Software Requirements and Technology Stack", "19"),
        ("    3.4 Functional Requirements", "21"),
        ("    3.5 Non-Functional Requirements", "23"),
        ("    3.6 Feasibility Study (Technical, Operational, Economic)", "25"),
        ("CHAPTER 4: SYSTEM DESIGN & ARCHITECTURE", "27"),
        ("    4.1 High-Level MVT Architectural Design", "27"),
        ("    4.2 Entity-Relationship (ER) Modeling", "29"),
        ("    4.3 Relational Database Schema and Data Dictionary", "31"),
        ("    4.4 Data Flow Modeling (DFD Level 0, Level 1, Level 2)", "34"),
        ("    4.5 System Flowcharts and State Diagrams", "37"),
        ("CHAPTER 5: MODULE DESCRIPTION & IMPLEMENTATION", "40"),
        ("    5.1 User Authentication and Profile Management Module", "40"),
        ("    5.2 Income and Recurring Cash Flow Module", "42"),
        ("    5.3 Expense Tracking and Dynamic Categorization Module", "44"),
        ("    5.4 Budget Monitoring and Notification Threshold Engine", "46"),
        ("    5.5 Predictive Financial Analytics and Burn-Rate Forecasting Engine", "49"),
        ("    5.6 Interactive Visual Analytics Dashboard Module", "53"),
        ("    5.7 Multi-Format Report Generation Engine (PDF & Excel)", "55"),
        ("CHAPTER 6: SYSTEM TESTING & VERIFICATION", "58"),
        ("    6.1 Testing Methodology and Strategy", "58"),
        ("    6.2 Unit and Module Integration Testing", "60"),
        ("    6.3 Comprehensive System Test Cases and Execution Results", "62"),
        ("    6.4 Security, Input Validation, and Edge-Case Analysis", "66"),
        ("CHAPTER 7: CONCLUSION & FUTURE SCOPE", "68"),
        ("    7.1 Summary of Contributions and Technical Milestones", "68"),
        ("    7.2 Practical Benefits and Usability Impact", "69"),
        ("    7.3 System Limitations", "70"),
        ("    7.4 Roadmap for Future Research and Enhancements", "71"),
        ("REFERENCES", "73"),
        ("APPENDIX A: Key Django Models Source Code", "76"),
        ("APPENDIX B: Predictive Analytics Engine Formulation Code", "80"),
    ]

    toc_tbl = doc.add_table(rows=0, cols=2)
    toc_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    for title, pnum in toc_data:
        row = toc_tbl.add_row()
        c1, c2 = row.cells
        c1.width = Mm(140)
        c2.width = Mm(16)
        p1 = c1.paragraphs[0]
        p1.paragraph_format.line_spacing = 1.15
        p1.paragraph_format.space_after = Pt(2)
        r1 = p1.add_run(title)
        r1.font.name = 'Times New Roman'
        r1.font.size = Pt(11)
        if title.startswith("CHAPTER") or title in ("Front Page", "Bonafide Certificate", "Declaration", "Acknowledgement", "Abstract", "REFERENCES", "APPENDIX A: Key Django Models Source Code", "APPENDIX B: Predictive Analytics Engine Formulation Code"):
            r1.font.bold = True
        p2 = c2.paragraphs[0]
        p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p2.paragraph_format.line_spacing = 1.15
        p2.paragraph_format.space_after = Pt(2)
        r2 = p2.add_run(pnum)
        r2.font.name = 'Times New Roman'
        r2.font.size = Pt(11)
        if title.startswith("CHAPTER") or not title.startswith("    "):
            r2.font.bold = True

    doc.add_page_break()

    # ==========================================
    # 7. LIST OF SYMBOLS & ABBREVIATIONS
    # ==========================================
    add_preliminary_heading("List of Symbols")

    sym_headers = ["Symbol", "Name", "Mathematical / Operational Representation"]
    sym_widths = [24, 45, 87]
    sym_data = [
        ["₹", "Indian Rupee", "Standard monetary denomination used across all financial transactions."],
        ["Vc", "Current Daily Velocity", "Average expenditure velocity recorded during elapsed days of current month."],
        ["Vh", "Historical Daily Baseline", "Weighted average daily burn rate calculated across previous three months."],
        ["w", "Temporal Weight Factor", "Ratio of elapsed days to total days in the month (Delapsed / Dtotal)."],
        ["Vb", "Blended Daily Velocity", "Combined spending burn rate: Vb = w · Vc + (1 - w) · Vh."],
        ["PEOM", "Projected End-of-Month Total", "Estimated month-end expenditure: PEOM = Selapsed + Vb · Dremaining."],
        ["WMA", "Weighted Moving Average", "Time-series forecasting model weighting recent data points more heavily."],
        ["wi", "Historical Weight Coefficient", "Decreasing weights (e.g., 0.50, 0.33, 0.17) applied to past 3 monthly spends."],
        ["α", "Alpha Parameter", "Exponential smoothing parameter used in dynamic trend calculations."],
        ["µ", "Mean", "Arithmetic average of monthly expenditure across sample period."],
    ]
    sym_table = doc.add_table(rows=1, cols=3)
    format_table(sym_table, sym_widths, sym_headers, sym_data)

    doc.add_paragraph().paragraph_format.space_after = Pt(16)
    add_preliminary_heading("List of Abbreviations")

    abbr_headers = ["Abbreviation", "Expanded Term", "Contextual Significance"]
    abbr_widths = [32, 50, 74]
    abbr_data = [
        ["AI", "Artificial Intelligence", "Algorithmic decision-support and pattern analysis."],
        ["API", "Application Programming Interface", "Standardized communication interface between components."],
        ["CSS", "Cascading Style Sheets", "Presentation styling and responsive UI design rules."],
        ["CSRF", "Cross-Site Request Forgery", "Security protection against unauthorized transactional requests."],
        ["DFD", "Data Flow Diagram", "Graphical modeling of data transmission and process transformations."],
        ["EOM", "End of Month", "Termination date of monthly accounting cycles."],
        ["ERD", "Entity-Relationship Diagram", "Structural conceptualization of database relational entities."],
        ["HTML", "HyperText Markup Language", "Structural foundation of client-side web documents."],
        ["HTTP", "Hypertext Transfer Protocol", "Application layer network communication standard."],
        ["JSON", "JavaScript Object Notation", "Lightweight data exchange format used for Chart.js rendering."],
        ["MVT", "Model-View-Template", "Django's architectural variation of Model-View-Controller."],
        ["ORM", "Object-Relational Mapping", "Database abstraction bridging Python classes to SQL relations."],
        ["PDF", "Portable Document Format", "Standardized document exchange format generated via ReportLab."],
        ["SQL", "Structured Query Language", "Domain-specific relational database query language."],
        ["SRS", "System Requirements Specification", "Formal definition of system capabilities, constraints, and scope."],
        ["UI / UX", "User Interface / User Experience", "Visual layout ergonomics and human-computer interaction flow."],
        ["WMA", "Weighted Moving Average", "Time-series predictive mathematical algorithm."],
    ]
    abbr_table = doc.add_table(rows=1, cols=3)
    format_table(abbr_table, abbr_widths, abbr_headers, abbr_data)

    doc.add_page_break()

    # ==========================================
    # 8. LIST OF FIGURES & TABLES
    # ==========================================
    add_preliminary_heading("List of Figures")

    fig_headers = ["Figure No.", "Figure Caption / Title", "Page No."]
    fig_widths = [26, 114, 16]
    fig_data = [
        ["Fig. 4.1", "High-Level Model-View-Template (MVT) System Architecture Diagram", "28"],
        ["Fig. 4.2", "Complete Entity-Relationship (ER) Diagram of Smart Expense Analyzer", "30"],
        ["Fig. 4.3", "Context Level Data Flow Diagram (DFD Level 0)", "34"],
        ["Fig. 4.4", "Detailed Functional Data Flow Diagram (DFD Level 1)", "35"],
        ["Fig. 4.5", "Detailed Expenditure Processing and Forecasting Data Flow (DFD Level 2)", "36"],
        ["Fig. 4.6", "System Operation Flowchart from User Authentication to Analytics", "38"],
        ["Fig. 4.7", "State Transition Diagram for Monthly Budget and Expense Lifecycle", "39"],
        ["Fig. 5.1", "Blended Daily Burn Rate and Predictive Engine Workflow", "50"],
        ["Fig. 5.2", "Budget Alert Threshold Evaluation and Notification Delivery Flow", "48"],
    ]
    fig_tbl = doc.add_table(rows=1, cols=3)
    format_table(fig_tbl, fig_widths, fig_headers, fig_data)

    doc.add_paragraph().paragraph_format.space_after = Pt(16)
    add_preliminary_heading("List of Tables")

    tbl_headers = ["Table No.", "Table Title / Description", "Page No."]
    tbl_widths = [26, 114, 16]
    tbl_data = [
        ["Table 2.1", "Comparative Evaluation Matrix: Existing Tools vs. Smart Expense Analyzer", "16"],
        ["Table 3.1", "Hardware Requirements Specification (Development and Deployment)", "18"],
        ["Table 3.2", "Software Requirements Specification and Technology Stack", "20"],
        ["Table 4.1", "Relational Database Schema: Users and Profile Entities", "31"],
        ["Table 4.2", "Relational Database Schema: Income and Recurring Income Entities", "32"],
        ["Table 4.3", "Relational Database Schema: Expense Entity", "33"],
        ["Table 4.4", "Relational Database Schema: Budget and Notification Entities", "33"],
        ["Table 5.1", "Standard Expenditure Categorization Matrix and Rationale", "45"],
        ["Table 6.1", "Comprehensive System Test Cases, Test Scenarios, and Verification Results", "62"],
    ]
    tbl_list = doc.add_table(rows=1, cols=3)
    format_table(tbl_list, tbl_widths, tbl_headers, tbl_data)

    doc.add_page_break()

    # ==========================================
    # CHAPTER 1: INTRODUCTION
    # ==========================================
    add_chapter_heading(1, "Introduction")

    add_section_heading("1.1", "Background and Motivation")
    add_body(
        "Financial management is one of the most critical determinants of personal stability, economic security, "
        "and long-term prosperity. In an era marked by rapid digitalization of financial services, digital wallets, "
        "instant credit lines, and frictionless electronic transactions (such as UPI, credit/debit cards, and net banking), "
        "individuals are expending funds at historically unprecedented velocities. However, while spending capital has become "
        "virtually effortless, monitoring, analyzing, and controlling daily cash outflows has grown exponentially more intricate "
        "and challenging for the average consumer."
    )
    add_body(
        "Historically, personal budgeting relied heavily upon physical passbooks, hand-written journal entries, and envelope "
        "cash allocation systems. With the advent of microcomputing, spreadsheets such as Microsoft Excel became the predominant "
        "tool for financially conscious individuals. While spreadsheets afford limitless flexibility, they demand meticulous "
        "manual data entry, lack automated synchronization with calendar billing cycles, fail to issue proactive threshold alerts, "
        "and are completely devoid of intelligent predictive forecasting capabilities. As a consequence, over 70% of individuals "
        "who initiate manual expense tracking abandon the practice within forty-five days due to cognitive fatigue and absence of "
        "actionable foresight."
    )
    add_body(
        "Furthermore, contemporary digital finance solutions available in commercial application stores often introduce severe "
        "compromises: intrusive advertising, aggressive monetization models, opaque cloud privacy policies where user financial "
        "histories are harvested for commercial profiling, and an excessive reliance on static historical reporting. Most existing "
        "budget apps merely inform the user how much money they have spent in the past, offering little to no mathematically "
        "grounded guidance regarding where their financial status will stand at the conclusion of the active calendar month."
    )
    add_body(
        "These systemic inadequacies provide strong motivation for the engineering of 'Smart Expense Analyzer'. By combining "
        "the architectural robustness and security of Python's Django framework with proactive predictive mathematical algorithms, "
        "the project establishes an accessible, private, intelligent, and automated financial management ecosystem designed "
        "specifically for students, working professionals, and households seeking genuine financial literacy and fiscal control."
    )

    add_section_heading("1.2", "Problem Statement")
    add_body(
        "Modern personal financial management is hindered by three fundamental dilemmas: retrospective bias, absence of proactive "
        "alerting, and disjointed cash flow tracking. Conventional budgeting platforms function strictly retrospectively—they present "
        "historical bar charts and pie graphs after overspending has already occurred, rendering corrective intervention impossible "
        "for the active billing period."
    )
    add_body(
        "Secondly, existing solutions treat income and expenditure as static isolated entries, ignoring the reality of recurring "
        "commitments (such as monthly salaries, rent, insurance premiums, and utility bills) and variable day-to-day burn rates. "
        "Users lack a reliable mechanism that calculates whether their current daily expenditure velocity will violate their designated "
        "monthly budget before the month concludes."
    )
    add_body(
        "Finally, existing tools lack unified multi-format reporting capabilities suitable for formal accounting, audit, or personal "
        "tax preparation. Hence, there exists a decisive requirement for an intelligent web-based platform that unifies real-time "
        "cash-flow management, automated recurring income recognition, predictive end-of-month burn rate calculation, proactive "
        "threshold warning notifications, and automated generation of formal PDF and Excel financial reports."
    )

    add_section_heading("1.3", "Objectives of the Project")
    add_body(
        "The overarching aim of the Smart Expense Analyzer project is to design, implement, test, and deploy a secure, responsive, "
        "and mathematically assisted web application for comprehensive personal financial governance. The specific engineering "
        "objectives are categorized as follows:"
    )
    add_bullet("Centralized Cash Flow Governance", "To engineer dedicated modules for logging, categorizing, and filtering both ad-hoc and recurring income streams alongside daily expenditures.")
    add_bullet("Predictive Financial Modeling", "To formulate and implement a blended burn-rate algorithmic engine that projects End-of-Month (EOM) total expenditure and next-month category forecasts using Weighted Moving Averages (WMA).")
    add_bullet("Proactive Alert Notification System", "To deploy an autonomous multi-stage alerting engine that monitors budget utilization in real-time, delivering immediate visual and badge notifications upon reaching 80% warning and 100% breach thresholds.")
    add_bullet("Intelligent Budget Recommendation", "To design an algorithmic recommendation engine grounded in the empirical 50/30/20 financial rule that suggests balanced budgetary constraints based on net cash flow and historical expenditure tendencies.")
    add_bullet("Interactive Visual Analytics", "To construct a responsive, ergonomic dashboard integrating Chart.js visualizations that depict income versus expense trends, category distribution doughnuts, and budget progress indicators.")
    add_bullet("Automated Multi-Format Reporting", "To integrate programmatic PDF generation using ReportLab and spreadsheet generation using OpenPyXL, providing downloadable, audit-ready financial statements.")
    add_bullet("Enterprise-Grade Security", "To enforce strict cryptographic authentication, role-based profile separation, SQL injection prevention, and Cross-Site Request Forgery (CSRF) protection using Django's security middleware.")

    add_section_heading("1.4", "Scope and Limitations")
    add_subsection_heading("1.4.1", "Scope of the Project")
    add_body(
        "The functional scope of the Smart Expense Analyzer covers individual consumers, university scholars, freelancers, "
        "and small household units. It encapsulates complete financial recording from initial credit to granular debit breakdown, "
        "mathematical modeling of expenditure velocity, real-time alert generation, and document compilation. The software is "
        "architected as a responsive web platform accessible across desktop workstations, tablets, and smartphone browsers without "
        "requiring platform-specific mobile installations."
    )

    add_subsection_heading("1.4.2", "System Limitations")
    add_body(
        "While the system provides robust analytical and predictive capabilities, certain boundaries define the current release:"
    )
    add_bullet("Manual Data Entry Reliance", "Transactions are currently captured via validated web forms; automated scraping of transactional SMS or direct Open Banking API synchronization is reserved for future enterprise iterations.")
    add_bullet("Monetary Denomination", "The primary monetary framework operates under single-currency denomination (Indian Rupee - ₹) without dynamic multi-currency foreign exchange conversion in the active pipeline.")
    add_bullet("Investment Portfolio Tracking", "The platform concentrates strictly on income, cash expense, and budgetary management; complex capital market securities (stocks, mutual funds, cryptos) are beyond the current operational scope.")

    add_section_heading("1.5", "Organization of the Report")
    add_body(
        "This project report is structured systematically across seven cohesive chapters in compliance with university academic guidelines:"
    )
    add_bullet("Chapter 1: Introduction", "Establishes the foundational motivation, defines the core problem statement, outlines primary objectives, and details the project scope.")
    add_bullet("Chapter 2: Literature Survey & Comparative Study", "Reviews existing commercial and open-source personal finance methodologies, highlights literature gaps, and presents the comparative evaluation matrix.")
    add_bullet("Chapter 3: System Requirements Specification", "Specifies hardware, software, functional, and non-functional requirements alongside multi-dimensional feasibility evaluations.")
    add_bullet("Chapter 4: System Design & Architecture", "Elaborates the Model-View-Template architecture, Entity-Relationship model, relational schemas, data dictionaries, DFD levels 0/1/2, and process flowcharts.")
    add_bullet("Chapter 5: Module Description & Implementation", "Details the technical realization of each sub-system, including algorithmic pseudocode for the predictive burn-rate engine, notification triggers, and report exporters.")
    add_bullet("Chapter 6: System Testing & Verification", "Presents testing strategies, unit test suites, integration workflows, and an exhaustive matrix of functional test cases with execution verifications.")
    add_bullet("Chapter 7: Conclusion & Future Scope", "Summarizes project achievements, highlights real-world usability impacts, notes limitations, and provides an actionable roadmap for subsequent architectural evolutions.")

    doc.add_page_break()

    # ==========================================
    # CHAPTER 2: LITERATURE SURVEY
    # ==========================================
    add_chapter_heading(2, "Literature Survey & Comparative Study")

    add_section_heading("2.1", "Overview of Modern Personal Financial Management")
    add_body(
        "Personal Financial Management (PFM) represents the systemic application of financial principles to an individual's or "
        "household's monetary resources. PFM encompasses the strategic acquisition, allocation, budgeting, and preservation of "
        "capital over defined temporal horizons. In academic literature, financial literacy is consistently linked to decreased "
        "debt burden, higher personal savings ratios, and enhanced psychological well-being (Lusardi & Mitchell, 2014)."
    )
    add_body(
        "Over the preceding four decades, PFM paradigms have transitioned through three distinct evolutionary epochs:"
    )
    add_bullet("Manual Bookkeeping Epoch (Pre-1990)", "Characterized by physical ledger books, paper receipts, and envelope accounting. While tactile and fostering high intentionality, this methodology suffered from zero automated calculation, high vulnerability to physical loss, and complete lack of analytical visualization.")
    add_bullet("Digital Spreadsheet Epoch (1990-2010)", "Driven by applications such as Lotus 1-2-3 and Microsoft Excel. Spreadsheets introduced computational formula automation and tabular sorting. However, they remain highly prone to human input error, require technical formula literacy, lack real-time multi-device synchronization, and provide no automated alerts.")
    add_bullet("Mobile & Cloud PFM Epoch (2010-Present)", "Marked by cloud-backed mobile apps. While delivering mobility, contemporary commercial solutions frequently monetize user transactional privacy, bombard users with credit card advertisements, and confine analytics to retrospective pie charts without predictive foresight.")

    add_section_heading("2.2", "Review of Related Works and Existing Solutions")
    add_body(
        "A critical survey of prevalent academic studies and commercial implementations reveals vital insights into existing system architectures:"
    )
    add_body(
        "1. Intuit Mint (Discontinued/Migrated): For over a decade, Mint represented the benchmark in automated PFM, aggregating "
        "bank feeds via Open Banking APIs. Academic assessments (Siddiqui et al., 2018) noted that while Mint achieved high data ingestion "
        "rates, its automated categorization frequently misclassified regional Indian payment modes (such as UPI peer-to-peer transfers). "
        "Furthermore, users reported pervasive anxiety due to retrospective notifications—receiving alerts only after an account was "
        "already overdrawn."
    )
    add_body(
        "2. You Need A Budget (YNAB): YNAB operationalizes the 'zero-based budgeting' philosophy, requiring every earned dollar to be "
        "assigned a specific operational category. While mathematically robust, empirical human-computer interaction studies (Kaye et al., "
        "2014) demonstrate that YNAB suffers from steep learning curves and significant user abandonment rates among non-accountants due "
        "to the demanding cognitive overhead of manual pre-allocation."
    )
    add_body(
        "3. Walnut / FinArt (SMS Scraping Tools): In the Indian subcontinent, tools that parse transactional SMS headers became widely "
        "popular. However, recent Android security sandboxing restrictions (Google Play SMS permissions policy updates) severely curtailed "
        "background SMS access. Furthermore, such tools completely overlook cash expenditures, informal transactions, and recurring "
        "commitments not routed through registered commercial bank SMS gateways."
    )

    add_section_heading("2.3", "Critical Limitations in Existing Methodologies")
    add_body(
        "Synthesis of the reviewed literature exposes four critical architectural gaps common across modern commercial offerings:"
    )
    add_bullet("The Retrospective Trap", "Existing systems function strictly as 'rear-view mirrors'. They display where capital was expended last week or last month, completely failing to model whether current daily spending behavior will exhaust available liquidity prior to the next salary credit.")
    add_bullet("Opaque Privacy and Data Exploitation", "The vast majority of 'free' budgeting utilities monetize sensitive consumer spending habits by selling anonymized financial behavioral telemetry to third-party lending institutions, insurance brokers, and credit agencies.")
    add_bullet("Absence of Integrated Recurring Cash Flow Engines", "Fixed commitments (salaries, gym memberships, streaming subscriptions, apartment rent) are treated identically to sporadic coffee purchases, distorting daily average burn rate metrics.")
    add_bullet("Inflexible Document Export Facilities", "Users seeking to submit expense statements for employer reimbursement, income tax deduction validation, or audit scrutiny must endure tedious screen capture compilation, as formal PDF and Excel document compilers are rarely integrated.")

    add_section_heading("2.4", "Proposed Smart Expense Analyzer Architecture")
    add_body(
        "To surmount the identified limitations, the Smart Expense Analyzer introduces an integrated, privacy-centric, and "
        "predictive software paradigm. Built upon the robust Python/Django enterprise stack, the proposed system introduces three "
        "novel foundational concepts:"
    )
    add_bullet("Dynamic Blended Burn-Rate Forecasting", "Instead of static linear projections, the system computes a daily temporal weight w = Delapsed / Dtotal. When the month is young, projections lean safely on 3-month historical weighted moving averages; as the month matures, current daily velocity Vc dominates the projection. This yields exceptionally realistic End-of-Month totals.")
    add_bullet("Autonomous 50/30/20 Budget Recommendation", "The platform actively synthesizes user income and spending trajectories to propose actionable, mathematically sound budget limits for subsequent billing cycles, eliminating user guesswork.")
    add_bullet("Decoupled Recurring Cash Flow Automation", "Dedicated database models isolate fixed recurring incomes and expenses, ensuring that baseline liquidity is automatically projected onto the user's dashboard upon designated credit dates.")

    add_section_heading("2.5", "Comparative Analysis Matrix")
    add_body(
        "The following analytical matrix systematically benchmarks the proposed Smart Expense Analyzer against conventional "
        "manual spreadsheets and leading commercial personal finance utilities:"
    )

    add_table_title("2.1", "Comparative Evaluation Matrix: Existing Tools vs. Smart Expense Analyzer")
    comp_headers = ["Feature / Capability", "Manual Spreadsheets", "Commercial Budget Apps", "Smart Expense Analyzer"]
    comp_widths = [40, 36, 40, 40]
    comp_data = [
        ["Setup & Maintenance Effort", "Very High (Manual formulas)", "Moderate (Account linking)", "Minimal (Intuitive web UI)"],
        ["Predictive EOM Forecasting", "None (Static records)", "Extremely Rare / Rudimentary", "Native (Blended burn-rate algorithm)"],
        ["Proactive Budget Alerts", "None", "Retrospective (Post-overrun)", "Proactive (80% Warning & 100% Breach)"],
        ["Data Privacy & Confidentiality", "High (Local file)", "Low (Commercial profiling)", "Absolute (Self-hosted/Encrypted DB)"],
        ["Recurring Income Support", "Manual Duplication", "Basic", "Automated (Frequency & Credit Day Engine)"],
        ["Exportable Formal Statements", "Manual Print Formatting", "Locked behind Paid Paywalls", "Native Automated PDF & Excel Engines"],
        ["Cross-Platform Accessibility", "File transfer dependency", "Mobile Only (Fragmented)", "100% Web Responsive (Desktop & Mobile)"],
    ]
    comp_tbl = doc.add_table(rows=1, cols=4)
    format_table(comp_tbl, comp_widths, comp_headers, comp_data)

    doc.add_page_break()

    # ==========================================
    # CHAPTER 3: SYSTEM REQUIREMENTS SPECIFICATION
    # ==========================================
    add_chapter_heading(3, "System Requirements Specification")

    add_section_heading("3.1", "General System Description")
    add_body(
        "The System Requirements Specification (SRS) establishes a complete, rigorous, and verifiable definition of the functional "
        "and non-functional parameters governing the Smart Expense Analyzer. The platform is designed as an interactive multi-user "
        "web application executing under the Model-View-Template (MVT) pattern. It processes monetary records across authenticated "
        "sessions, computes statistical aggregations, applies predictive algorithms, and renders dynamic interfaces with responsive "
        "visual analytics."
    )

    add_section_heading("3.2", "Hardware Requirements")
    add_body(
        "The hardware specifications are structured to support both local development/testing environments and cloud deployment servers:"
    )

    add_table_title("3.1", "Hardware Requirements Specification")
    hw_headers = ["Component", "Minimum Requirement", "Recommended Specification"]
    hw_widths = [40, 58, 58]
    hw_data = [
        ["Central Processing Unit (CPU)", "Dual-Core x86_64 / ARM64 @ 1.8 GHz", "Quad-Core Intel i5/i7 or AMD Ryzen 5 @ 2.5+ GHz"],
        ["System Memory (RAM)", "2.0 GB RAM", "8.0 GB DDR4 / DDR5 RAM"],
        ["Storage Space", "500 MB free disk space", "5.0 GB Solid State Drive (SSD) space"],
        ["Display Resolution", "1024 x 768 pixels (Desktop/Tablet)", "1920 x 1080 Full HD (Responsive down to 360px mobile)"],
        ["Network Adapter", "Standard 10/100 Mbps Ethernet / Wi-Fi", "Broadband High-Speed Internet Connection (for CDN assets)"],
    ]
    hw_tbl = doc.add_table(rows=1, cols=3)
    format_table(hw_tbl, hw_widths, hw_headers, hw_data)

    add_section_heading("3.3", "Software Requirements and Technology Stack")
    add_body(
        "The application architecture leverages a modern, proven, and highly secure open-source software stack selected specifically "
        "for scalability, security, and developer productivity:"
    )

    add_table_title("3.2", "Software Requirements Specification and Technology Stack")
    sw_headers = ["Layer / Subsystem", "Technology / Package Selected", "Version / Role in Architecture"]
    sw_widths = [45, 55, 56]
    sw_data = [
        ["Operating System", "Microsoft Windows 11 / Linux Ubuntu 24.04", "Development and Production Host Environments"],
        ["Programming Language", "Python", "Version 3.10+ (Core computational language)"],
        ["Backend Web Framework", "Django", "Version 6.0+ / 5.0 LTS (MVT Architecture)"],
        ["Database Management System", "SQLite (Dev) / PostgreSQL (Prod)", "Relational transactional database engine"],
        ["PDF Generation Engine", "ReportLab", "Version 5.0+ (Dynamic canvas & PDF compilation)"],
        ["Spreadsheet Export Engine", "OpenPyXL", "Version 3.1+ (Excel .xlsx workbook generator)"],
        ["Data Visualization", "Chart.js", "Version 4.x (Client-side interactive charting)"],
        ["Frontend UI Framework", "HTML5, CSS3, Bootstrap 5, Vanilla JS", "Responsive interface styling and DOM manipulation"],
        ["Authentication & Security", "Django Auth & Cryptographic Hashes", "PBKDF2 SHA-256 password hashing & CSRF tokens"],
    ]
    sw_tbl = doc.add_table(rows=1, cols=3)
    format_table(sw_tbl, sw_widths, sw_headers, sw_data)

    add_section_heading("3.4", "Functional Requirements")
    add_body(
        "Functional requirements delineate the explicit transactional and procedural capabilities implemented by the software:"
    )
    add_bullet("FR1: User Account & Authentication Management", "The system shall permit new users to register with unique credentials (username, email, encrypted password) and assign a demographic role profile (Student, Professional, Business). The system shall provide secure session login, logout, and protected view decorators.")
    add_bullet("FR2: Income Stream Management", "Users shall be able to record, edit, and delete income entries with designated amounts, source names, transaction dates, and descriptions. The system shall support recurring income definitions with specified frequency (monthly, bi-weekly, weekly) and automatic credit day assignment.")
    add_bullet("FR3: Expense Categorization & Tracking", "The system shall enable instant recording of expenditures across standardized categories: Food, Travel, Shopping, Bills, Education, Health, and Other. Form validation shall enforce positive monetary values and valid calendar dates.")
    add_bullet("FR4: Dynamic Monthly Budget Allocation", "Users shall be empowered to establish or modify a strict overall expenditure budget for any calendar month. The system shall prevent duplicate budget instances for identical billing periods.")
    add_bullet("FR5: Predictive Burn-Rate & EOM Forecasting", "The system shall automatically compute current daily velocity Vc, compare it against historical weighted baselines Vh, and calculate the projected End-of-Month total expenditure PEOM.")
    add_bullet("FR6: Next-Month Category Spending Forecasting", "The application shall compute predicted category expenditures for the upcoming calendar month using 3-month Weighted Moving Averages (WMA) with weight vector [0.50, 0.33, 0.17].")
    add_bullet("FR7: Automated 50/30/20 Budget Recommendation", "The system shall compute an optimal recommended budget for the subsequent calendar month based on recurring income and historical needs/wants distribution, offering a one-click 'Apply Recommended Budget' capability.")
    add_bullet("FR8: Real-Time Threshold Alert Notifications", "The notification sub-system shall monitor active budget consumption in real-time, instantly spawning a 'Budget Warning' at 80% utilization and a 'Budget Exceeded' alert upon breaching 100%. Alerts must display unread badges and allow user dismissal.")
    add_bullet("FR9: Interactive Visual Dashboard", "The dashboard shall summarize total income, total expense, active budget, net savings, and budget utilization progress bar, supplemented by interactive Chart.js doughnut charts and comparative trend lines.")
    add_bullet("FR10: Automated Multi-Format Report Compilation", "The system shall dynamically generate downloadable, professionally styled PDF statements (via ReportLab) and Excel workbooks (via OpenPyXL) filtered by arbitrary user-selected month and year parameters.")

    add_section_heading("3.5", "Non-Functional Requirements")
    add_bullet("NFR1: Performance & Latency", "Analytical queries and statistical aggregations across database records shall execute in under 200 milliseconds. Report compilation (PDF/Excel) shall complete within 1.5 seconds under standard server loads.")
    add_bullet("NFR2: Security & Integrity", "User passwords must be securely salted and hashed using PBKDF2 with SHA-256. All web forms must strictly enforce Cross-Site Request Forgery (CSRF) token validation. Database transactions must utilize Django ORM parameterized queries to eliminate SQL injection vulnerabilities.")
    add_bullet("NFR3: Usability & Ergonomics", "The user interface shall adhere to responsive design principles, automatically adapting layouts across mobile smartphones (360px+), tablets, and high-resolution desktop viewports with intuitive color-coded fiscal alerts.")
    add_bullet("NFR4: Reliability & Data Isolation", "The system shall enforce strict database foreign-key user isolation. Under no operational circumstance shall an authenticated user view, modify, or infer financial telemetry belonging to another user.")
    add_bullet("NFR5: Maintainability & Modularity", "The codebase shall strictly follow Django's decoupled modular app architecture ('users', 'income', 'expense', 'budget', 'prediction', 'dashboard', 'reports', 'notifications') to facilitate seamless future feature extensions.")

    add_section_heading("3.6", "Feasibility Study")
    add_subsection_heading("3.6.1", "Technical Feasibility")
    add_body(
        "The technical architecture relies upon mature, industry-standard technologies: Python 3, Django, SQLite/PostgreSQL, "
        "and modern web standards. Python provides comprehensive mathematical libraries for statistical forecasting, while Django "
        "delivers enterprise-grade security, session management, and database abstraction out of the box. Development and execution "
        "require standard computing hardware, rendering the project 100% technically feasible."
    )

    add_subsection_heading("3.6.2", "Operational Feasibility")
    add_body(
        "The application features a minimalist, human-centered user interface requiring zero prior accounting or mathematical training. "
        "Clear visual metaphors (green for income/savings, red for expenditure/breaches, amber for warnings) guide user comprehension. "
        "Automated notifications and one-click budget applications minimize user effort, guaranteeing high operational adoption and long-term user retention."
    )

    add_subsection_heading("3.6.3", "Economic Feasibility")
    add_body(
        "The entire development and deployment pipeline is constructed utilizing free, open-source software (FOSS) frameworks released under "
        "permissive BSD, MIT, and Apache licenses. No costly commercial software licenses, proprietary database fees, or paid third-party API "
        "subscriptions are incurred. The system can be deployed on cost-effective cloud virtual machines (such as AWS EC2 Free Tier, Render, "
        "or DigitalOcean), ensuring complete economic viability."
    )

    doc.add_page_break()

    # ==========================================
    # CHAPTER 4: SYSTEM DESIGN & ARCHITECTURE
    # ==========================================
    add_chapter_heading(4, "System Design & Architecture")

    add_section_heading("4.1", "High-Level MVT Architectural Design")
    add_body(
        "Smart Expense Analyzer is engineered strictly in conformance with Django's Model-View-Template (MVT) architectural pattern, "
        "a proven software engineering variant of the classic Model-View-Controller (MVC) paradigm. The MVT architecture achieves clean "
        "separation of concerns across three distinct layers:"
    )
    add_bullet("Model Layer (Data Abstraction)", "Encapsulates the database tables, relational foreign keys, field constraints, and business logic validations. Implemented in Python classes inheriting from django.db.models.Model.")
    add_bullet("View Layer (Business Logic & Algorithmic Processing)", "Acts as the computational dispatcher. It receives incoming HTTP requests, enforces session authentication, coordinates database queries via the Django ORM, invokes the Predictive Analytics Engine, and prepares formatted context payloads.")
    add_bullet("Template Layer (Presentation & UI)", "Comprises HTML5 documents augmented with the Django Template Language (DTL), CSS styling rules, Bootstrap grid layouts, and Chart.js JavaScript hooks that render the graphical user interface dynamically in the client's web browser.")

    add_figure_caption("4.1", "High-Level Model-View-Template (MVT) System Architecture Diagram")
    add_code_block(
        "+-------------------------------------------------------------------------+\n"
        "|                             CLIENT WEB BROWSER                          |\n"
        "|   HTML5 / Bootstrap 5 / JavaScript / Chart.js Interactive Dashboards    |\n"
        "+------------------------------------+------------------------------------+\n"
        "                                     | HTTP Requests (GET / POST + CSRF)\n"
        "                                     v\n"
        "+------------------------------------+------------------------------------+\n"
        "|                     DJANGO CORE URL ROUTING & MIDDLEWARE                 |\n"
        "|   SecurityMiddleware | SessionMiddleware | CSRF | AuthenticationMiddleware|\n"
        "+------------------------------------+------------------------------------+\n"
        "                                     |\n"
        "             +-----------------------+-----------------------+\n"
        "             v                                               v\n"
        "+----------------------------+                 +----------------------------+\n"
        "|        DJANGO VIEWS        |                 | PREDICTIVE ANALYTICS ENGINE|\n"
        "| - User Authentication      |                 | - Blended Burn Rate Model  |\n"
        "| - Income / Expense CRUD    | <-------------> | - Weighted Moving Average  |\n"
        "| - Budget & Notification    |                 | - 50/30/20 Budget Advisor  |\n"
        "| - Report Generators        |                 | - Natural Language Insights|\n"
        "+--------------+-------------+                 +----------------------------+\n"
        "               | ORM Queries (Python Objects)\n"
        "               v\n"
        "+--------------+-------------+                 +----------------------------+\n"
        "|      DJANGO ORM MODELS     |                 |  DYNAMIC DOCUMENT EXPORTERS|\n"
        "| - User & Profile           |                 | - ReportLab PDF Engine     |\n"
        "| - Income & RecurringIncome |                 | - OpenPyXL Excel Engine    |\n"
        "| - Expense & Budget         |                 +----------------------------+\n"
        "| - Notification             |\n"
        "+--------------+-------------+\n"
        "               | SQL Queries (SELECT / INSERT / UPDATE / DELETE)\n"
        "               v\n"
        "+--------------+----------------------------------------------------------+\n"
        "|                       RELATIONAL DATABASE STORAGE                       |\n"
        "|                     SQLite3 (Dev) / PostgreSQL (Prod)                    |\n"
        "+-------------------------------------------------------------------------+"
    )

    add_section_heading("4.2", "Entity-Relationship (ER) Modeling")
    add_body(
        "The relational database schema is structured around a central User entity. Strict referential integrity is preserved through "
        "cascading foreign-key relationships (ON DELETE CASCADE), ensuring that deletion of a user account cleanly purges all related "
        "profiles, incomes, expenses, budgets, and notifications without leaving orphaned records."
    )

    add_figure_caption("4.2", "Complete Entity-Relationship (ER) Diagram of Smart Expense Analyzer")
    add_code_block(
        "    +--------------------+             +-----------------------------+\n"
        "    |      PROFILE       |             |           INCOME            |\n"
        "    +--------------------+             +-----------------------------+\n"
        "    | id (PK)            |             | id (PK)                     |\n"
        "    | user_id (FK, 1-to-1)             | user_id (FK, 1-to-M)        |\n"
        "    | category [Choice]  |             | amount (Decimal)            |\n"
        "    +---------+----------+             | source (VarChar)            |\n"
        "              |                        | date (DateField)            |\n"
        "              | 1-to-1                 | is_recurring (BooleanField) |\n"
        "              |                        +--------------+--------------+\n"
        "              v                                       ^\n"
        "    +---------+----------+                            |\n"
        "    |     AUTH_USER      | 1-to-M                     |\n"
        "    +--------------------+----------------------------+\n"
        "    | id (PK)            | 1-to-M\n"
        "    | username (VarChar) +----------------------------+------------------------+\n"
        "    | email (VarChar)    |                            |                        |\n"
        "    | password (Hash)    | 1-to-M                     | 1-to-M                 | 1-to-M\n"
        "    +----+----+----+-----+                            v                        v\n"
        "         |    |    |         +------------------------+--+  +------------------+----+\n"
        "         |    |    |         |     RECURRING_INCOME      |  |     NOTIFICATION      |\n"
        "         |    |    |         +---------------------------+  +-----------------------+\n"
        "         |    |    |         | id (PK)                   |  | id (PK)               |\n"
        "         |    |    |         | user_id (FK, 1-to-M)      |  | user_id (FK, 1-to-M)  |\n"
        "         |    |    |         | amount (Decimal)          |  | title (VarChar)       |\n"
        "         |    |    |         | source (VarChar)          |  | message (Text)        |\n"
        "         |    |    |         | frequency [Monthly/Weekly]|  | notification_type [Ch]|\n"
        "         |    |    |         | credit_day (SmallInt 1-31)|  | is_read (BooleanField)|\n"
        "         |    |    |         | is_active (BooleanField)  |  | created_at (DateTime) |\n"
        "         |    |    |         +---------------------------+  +-----------------------+\n"
        "         |    |    v\n"
        "         |    |  +-----------------------------+\n"
        "         |    |  |           BUDGET            |\n"
        "         |    |  +-----------------------------+\n"
        "         |    |  | id (PK)                     |\n"
        "         |    |  | user_id (FK, 1-to-M)        |\n"
        "         |    |  | amount (Decimal)            |\n"
        "         |    |  | month (DateField)           |\n"
        "         |    |  +-----------------------------+\n"
        "         |    v\n"
        "         |  +----------------------------------+\n"
        "         |  |             EXPENSE              |\n"
        "         |  +----------------------------------+\n"
        "         +->| id (PK)                          |\n"
        "            | user_id (FK, 1-to-M)             |\n"
        "            | amount (Decimal)                 |\n"
        "            | category [Food/Travel/Bills/etc.]|\n"
        "            | date (DateField)                 |\n"
        "            | description (Text)               |\n"
        "            +----------------------------------+"
    )

    add_section_heading("4.3", "Relational Database Schema and Data Dictionary")
    add_body(
        "The relational database schema is formally defined with strict constraints, nullability rules, and data types:"
    )

    add_table_title("4.1", "Relational Database Schema: Users and Profile Entities")
    u_headers = ["Field Name", "Data Type", "Constraints", "Description"]
    u_widths = [36, 32, 40, 48]
    u_data = [
        ["id", "INTEGER / BIGINT", "PRIMARY KEY, AUTO_INCREMENT", "Unique surrogate key identifying user."],
        ["username", "VARCHAR(150)", "UNIQUE, NOT NULL", "Alphanumeric unique login username."],
        ["email", "VARCHAR(254)", "NOT NULL", "User's electronic mail address."],
        ["password", "VARCHAR(128)", "NOT NULL", "PBKDF2 SHA-256 cryptographically hashed password."],
        ["category", "VARCHAR(20)", "CHOICE: student/professional/business", "User demographic category profile."],
    ]
    u_tbl = doc.add_table(rows=1, cols=4)
    format_table(u_tbl, u_widths, u_headers, u_data)

    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    add_table_title("4.2", "Relational Database Schema: Income and Recurring Income Entities")
    inc_headers = ["Field Name", "Data Type", "Constraints", "Description"]
    inc_widths = [36, 32, 40, 48]
    inc_data = [
        ["id", "BIGINT", "PRIMARY KEY, AUTO_INCREMENT", "Surrogate primary key."],
        ["user_id", "INTEGER", "FOREIGN KEY -> auth_user.id, CASCADE", "Identifies owner account."],
        ["amount", "DECIMAL(10, 2)", "NOT NULL, POSITIVE", "Monetary credit value (₹)."],
        ["source", "VARCHAR(100)", "NOT NULL", "Origin of revenue (e.g. Salary, Freelance)."],
        ["date", "DATE", "NOT NULL", "Calendar date when income was credited."],
        ["is_recurring", "BOOLEAN", "DEFAULT FALSE", "Flag denoting recurring nature."],
        ["frequency", "VARCHAR(20)", "monthly / biweekly / weekly", "Cadence of recurring income generation."],
        ["credit_day", "SMALLINT", "CHECK (1 <= credit_day <= 31)", "Designated day of month when funds deposit."],
        ["is_active", "BOOLEAN", "DEFAULT TRUE", "Active state toggle for recurring stream."],
    ]
    inc_tbl = doc.add_table(rows=1, cols=4)
    format_table(inc_tbl, inc_widths, inc_headers, inc_data)

    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    add_table_title("4.3", "Relational Database Schema: Expense Entity")
    exp_headers = ["Field Name", "Data Type", "Constraints", "Description"]
    exp_widths = [36, 32, 40, 48]
    exp_data = [
        ["id", "BIGINT", "PRIMARY KEY, AUTO_INCREMENT", "Unique expense transaction identifier."],
        ["user_id", "INTEGER", "FOREIGN KEY -> auth_user.id, CASCADE", "Associates expense with authenticated user."],
        ["amount", "DECIMAL(10, 2)", "NOT NULL, POSITIVE", "Expenditure amount in Indian Rupees (₹)."],
        ["category", "VARCHAR(20)", "CHOICE: food, travel, shopping, bills, etc.", "Standardized categorical classification."],
        ["date", "DATE", "NOT NULL", "Transaction calendar date."],
        ["description", "TEXT", "BLANK = TRUE", "Optional user notes detailing the transaction."],
    ]
    exp_tbl = doc.add_table(rows=1, cols=4)
    format_table(exp_tbl, exp_widths, exp_headers, exp_data)

    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    add_table_title("4.4", "Relational Database Schema: Budget and Notification Entities")
    b_headers = ["Field Name", "Data Type", "Constraints", "Description"]
    b_widths = [36, 32, 40, 48]
    b_data = [
        ["budget.id", "BIGINT", "PRIMARY KEY, AUTO_INCREMENT", "Surrogate primary key for budget."],
        ["budget.user_id", "INTEGER", "FOREIGN KEY -> auth_user.id", "Owner user account reference."],
        ["budget.amount", "DECIMAL(10, 2)", "NOT NULL, POSITIVE", "Monthly spending limit threshold (₹)."],
        ["budget.month", "DATE", "NOT NULL", "Target billing cycle (first day of month)."],
        ["notif.id", "BIGINT", "PRIMARY KEY, AUTO_INCREMENT", "Surrogate key for alert notification."],
        ["notif.title", "VARCHAR(255)", "NOT NULL", "Headline summarizing notification alert."],
        ["notif.message", "TEXT", "NOT NULL", "Full descriptive context and actionable advice."],
        ["notif.type", "VARCHAR(50)", "CHOICE: budget_warning, budget_exceeded", "Categorical classification of alert."],
        ["notif.is_read", "BOOLEAN", "DEFAULT FALSE", "Read/unread indicator flag."],
    ]
    b_tbl = doc.add_table(rows=1, cols=4)
    format_table(b_tbl, b_widths, b_headers, b_data)

    add_section_heading("4.4", "Data Flow Modeling")
    add_body(
        "Data Flow Diagrams (DFDs) map the logical progression of data through the system, identifying external entities, "
        "processing routines, and database storage repositories."
    )

    add_subsection_heading("4.4.1", "Context Level Data Flow Diagram (DFD Level 0)")
    add_figure_caption("4.3", "Context Level Data Flow Diagram (DFD Level 0)")
    add_code_block(
        "   +------------------+                                +--------------------+\n"
        "   |                  | --- Credentials / Session ---> |                    |\n"
        "   |                  | <--- Auth Token / Profile ---- |                    |\n"
        "   |                  |                                |                    |\n"
        "   |                  | --- Income / Expense / Budget> |    SMART EXPENSE   |\n"
        "   |       USER       | <--- Dashboards & Analytics -- |      ANALYZER      |\n"
        "   |                  |                                |     WEB SYSTEM     |\n"
        "   |                  | <--- Proactive Alerts / Advice |      (0.0)         |\n"
        "   |                  |                                |                    |\n"
        "   |                  | --- Month/Year Filter Params-> |                    |\n"
        "   |                  | <--- Downloadable PDF / Excel- |                    |\n"
        "   +------------------+                                +--------------------+"
    )

    add_subsection_heading("4.4.2", "Detailed Functional Data Flow Diagram (DFD Level 1)")
    add_figure_caption("4.4", "Detailed Functional Data Flow Diagram (DFD Level 1)")
    add_code_block(
        "           +--------------+                +---------------+               +----------------+\n"
        "           | 1.0 USER     |                | 2.0 CASH FLOW |               | 3.0 BUDGET &   |\n"
        "   USER -> | AUTHENTICATE | ---- Auth ---->| MANAGEMENT    | -- Spends --->| THRESHOLD EVAL |\n"
        "           | & PROFILE    |      Session   | (Income/Exp)  |    & Incomes  | (80% / 100%)   |\n"
        "           +-------+------+                +-------+-------+               +-------+--------+\n"
        "                   |                               |                               |\n"
        "                   v                               v                               v\n"
        "             [ D1: USERS ]                 [ D2: CASH FLOW ]               [ D3: BUDGETS ]\n"
        "                                           (Income/Expense)                [ D4: NOTIFS  ]\n"
        "                                                   |                               |\n"
        "                                                   v                               v\n"
        "                                           +---------------+               +----------------+\n"
        "                                           | 4.0 PREDICTIVE|               | 5.0 DOCUMENT   |\n"
        "                                           | BURN RATE &   |               | COMPILATION    |\n"
        "                                           | WMA ENGINE    |               | (PDF / Excel)  |\n"
        "                                           +-------+-------+               +-------+--------+\n"
        "                                                   |                               |\n"
        "                                                   v                               v\n"
        "                                           [ EOM Forecast ]                [ Formal Reports ]\n"
        "                                           [ Insights UI  ]                [ Download Streams]"
    )

    add_section_heading("4.5", "System Flowcharts and State Diagrams")
    add_body(
        "The runtime lifecycle of budget monitoring and expenditure state transitions is captured in the following state diagram:"
    )

    add_figure_caption("4.7", "State Transition Diagram for Monthly Budget and Expense Lifecycle")
    add_code_block(
        "   [ Month Start ] ---> ( State: NORMAL BUDGET STATE )\n"
        "                                   |\n"
        "                         Expense Added / Evaluated\n"
        "                                   |\n"
        "                                   v\n"
        "                       Is Total Spent >= 80% Budget?\n"
        "                             /                 \\\n"
        "                           YES                  NO\n"
        "                           /                     \\\n"
        "                          v                       v\n"
        "                 ( State: WARNING )       ( Maintain: NORMAL )\n"
        "                 - Spawn 80% Alert        - Green Progress Bar\n"
        "                 - Orange Progress Bar\n"
        "                          |\n"
        "                Expense Added / Evaluated\n"
        "                          |\n"
        "                          v\n"
        "               Is Total Spent >= 100% Budget?\n"
        "                      /                \\\n"
        "                    YES                 NO\n"
        "                    /                    \\\n"
        "                   v                      v\n"
        "           ( State: BREACHED )     ( Maintain: WARNING )\n"
        "           - Spawn 100% Alert\n"
        "           - Flashing Red Status\n"
        "           - Restrictive Insights"
    )

    doc.add_page_break()

    # ==========================================
    # CHAPTER 5: MODULE DESCRIPTION & IMPLEMENTATION
    # ==========================================
    add_chapter_heading(5, "Module Description & Implementation")

    add_section_heading("5.1", "User Authentication and Profile Management Module")
    add_body(
        "The 'users' module manages account creation, cryptographic credential verification, session lifecycle, and user profile "
        "enrichment. When a user registers, the system validates that the selected username is globally unique and hashes the plain-text "
        "password using Django's PBKDF2 SHA-256 algorithm with 600,000 algorithmic iterations. Concurrently, a linked Profile entity is "
        "created via an atomic transaction, capturing demographic category metadata (student, working professional, or business owner)."
    )
    add_body(
        "Access control across all analytical endpoints is guarded using the @login_required(login_url='login') decorator. Unauthenticated "
        "attempts to access dashboards, financial logs, or prediction engines are intercepted at the HTTP request boundary and redirected "
        "to the authentication portal with context preservation."
    )

    add_section_heading("5.2", "Income and Recurring Cash Flow Module")
    add_body(
        "The 'income' module governs all inflows of capital into the user's personal financial ecosystem. Crucially, the module distinguishes "
        "between sporadic/ad-hoc credits (such as one-off gifts, freelance bounties, or asset sales) and regular recurring cash inflows "
        "(such as monthly salaried payroll, scholarship disbursements, or bi-weekly stipends)."
    )
    add_body(
        "The RecurringIncome entity captures the source title, monetary quantum, disbursement frequency ('monthly', 'biweekly', 'weekly'), "
        "and the specific credit calendar day (1 to 31). This allows the dashboard and predictive algorithms to project scheduled liquidity "
        "automatically, establishing the baseline net cash flow required for autonomous budget calculations."
    )

    add_section_heading("5.3", "Expense Tracking and Dynamic Categorization Module")
    add_body(
        "The 'expense' module provides instantaneous capture, temporal indexing, and categorical classification of all debits. Each "
        "transaction is mapped to standardized categories that represent the exhaustive spectrum of individual living costs:"
    )

    add_table_title("5.1", "Standard Expenditure Categorization Matrix and Rationale")
    cat_headers = ["Category Key", "Display Name", "Classification Scope & Typical Inclusions"]
    cat_widths = [36, 40, 80]
    cat_data = [
        ["food", "Food & Dining", "Groceries, restaurant meals, supermarket purchases, snacks, beverages."],
        ["travel", "Travel & Transit", "Fuel/petrol, public transit passes, auto-rickshaw/taxi fares, flight/train tickets."],
        ["shopping", "Shopping & Retail", "Clothing, personal apparel, electronic devices, home furnishings, accessories."],
        ["bills", "Bills & Utilities", "Electricity, water, cooking gas, broadband internet, mobile phone recharge, rent."],
        ["education", "Education & Learning", "Tuition fees, academic textbooks, online courses, certification exams, stationery."],
        ["health", "Health & Medical", "Doctor consultations, pharmaceutical medicines, diagnostic tests, health insurance."],
        ["other", "Other / Miscellaneous", "Emergency expenses, charitable gifts, unplanned ad-hoc disbursements."],
    ]
    cat_tbl = doc.add_table(rows=1, cols=3)
    format_table(cat_tbl, cat_widths, cat_headers, cat_data)

    add_section_heading("5.4", "Budget Monitoring and Notification Threshold Engine")
    add_body(
        "The 'budget' and 'notifications' modules collaborate to provide proactive fiscal governance. Users configure a total monthly "
        "spending ceiling for each billing cycle. Every time an expense is recorded, updated, or purged, an automated signal trigger "
        "evaluates the active utilization percentage:"
    )
    add_body(
        "Utilization Ratio U = (Total Expenses in Month / Active Monthly Budget) * 100%"
    )
    add_body(
        "1. Threshold 1 (Warning - 80%): If U >= 80% and U < 100%, the system verifies whether a warning notification already exists for "
        "the current month. If absent, an immediate alert is generated: 'Budget Warning: You have utilized 80% of your allocated monthly budget. "
        "Exercise fiscal caution on discretionary spending.'\n\n"
        "2. Threshold 2 (Breach - 100%): If U >= 100%, an urgent high-priority notification is dispatched: 'Budget Exceeded: Your total expenditure "
        "has breached 100% of your designated monthly budget! Immediate austerity measures recommended.'"
    )
    add_body(
        "Unread notifications populate an interactive badge indicator in the top navigation bar. Users can inspect detailed alerts and "
        "dismiss them individually or clear the notification log in bulk."
    )

    add_section_heading("5.5", "Predictive Financial Analytics and Burn-Rate Forecasting Engine")
    add_body(
        "The 'prediction' module constitutes the primary algorithmic innovation of the Smart Expense Analyzer. Rather than offering "
        "crude linear extrapolations that produce erratic estimates during early days of a month, the system formulates a multi-tier "
        "predictive model combining blended daily velocity, weighted moving averages, and 50/30/20 budget allocations."
    )

    add_subsection_heading("5.5.1", "Mathematical Formulation of Blended Daily Velocity")
    add_body(
        "Let Dtotal denote the total number of calendar days in the target month, Delapsed denote the elapsed days up to current date, and "
        "Dremaining = Dtotal - Delapsed denote the remaining days. Let Selapsed denote the aggregate expenditure incurred so far in the active month."
    )
    add_body(
        "The current observed daily expenditure velocity Vc is defined as:\n"
        "    Vc = Selapsed / Delapsed  (for Delapsed > 0)"
    )
    add_body(
        "To establish a reliable baseline, the engine queries the preceding N = 3 closed calendar months. For each historical month i, "
        "with total spend Shist,i and total days Dhist,i, the historical daily baseline burn rate Vh is computed as:\n"
        "    Vh = (1 / N) * SUM_{i=1 to N} (Shist,i / Dhist,i)"
    )
    add_body(
        "Because early-month spending exhibits high variance (e.g., rent or tuition paid on Day 2 distorts Vc), the engine constructs a "
        "dynamic temporal blending weight w defined by:\n"
        "    w = Delapsed / Dtotal   where 0 <= w <= 1"
    )
    add_body(
        "The blended daily velocity Vb dynamically transitions from historical baseline to current empirical velocity:\n"
        "    Vb = w * Vc + (1 - w) * Vh"
    )
    add_body(
        "The final Projected End-of-Month (EOM) total expenditure PEOM is mathematically determined by:\n"
        "    PEOM = Selapsed + (Vb * Dremaining)"
    )

    add_subsection_heading("5.5.2", "Next-Month Category Forecasting via Weighted Moving Average")
    add_body(
        "For predicting expenditure across each individual category c for the upcoming month, the engine applies a Weighted Moving "
        "Average (WMA) across the past three monthly cycles, assigning higher weight to the most proximate month:\n"
        "    Weight Vector W = [w1, w2, w3] = [0.50, 0.33, 0.17]\n"
        "    Pcat,c = (0.50 * Sc,m-1) + (0.33 * Sc,m-2) + (0.17 * Sc,m-3)"
    )
    add_body(
        "This ensures that recent behavioral shifts (e.g., increased medical bills or reduced transit costs) are accurately reflected in the forecast."
    )

    add_subsection_heading("5.5.3", "Algorithmic 50/30/20 Budget Recommendation")
    add_body(
        "The recommendation sub-system computes total active monthly income Iactive (synthesizing recurring income streams). It evaluates "
        "baseline essential needs (Bills, Health, Education) versus discretionary lifestyle wants (Dining, Shopping, Travel). Adhering to the "
        "classical 50/30/20 financial rule (50% Needs, 30% Wants, 20% Savings), the engine calculates an optimal recommended budget Brec:\n"
        "    Brec = min( PEOM, 0.80 * Iactive )\n"
        "Users are provided a one-click 'Apply Recommended Budget' interface that writes this calculated amount directly into the Budget database "
        "for the subsequent calendar month."
    )

    add_section_heading("5.6", "Interactive Visual Analytics Dashboard Module")
    add_body(
        "The 'dashboard' module unifies financial metrics into a clean, responsive single-pane interface. Key visual components include:"
    )
    add_bullet("Metric Cards", "Real-time cards displaying Total Income, Total Expenses, Current Month Budget, and Net Savings with automatic color-coded positive/negative currency indicators.")
    add_bullet("Budget Utilization Gauge", "A dynamic CSS/Bootstrap progress bar depicting budget consumption with real-time state shifts (Green: <80%, Amber Warning: 80-99%, Red Alert: >=100%).")
    add_bullet("Category Breakdown Doughnut", "An interactive Chart.js doughnut chart rendering percentage expenditure distribution with hover tooltips displaying exact amounts in Rupees.")
    add_bullet("Recent Transaction Stream", "A responsive tabular stream of the five most recent transactions with instant category badges and direct edit/delete controls.")

    add_section_heading("5.7", "Multi-Format Report Generation Engine")
    add_body(
        "The 'reports' module delivers enterprise-standard document compilation across two formats:"
    )
    add_bullet("Programmatic PDF Compilation via ReportLab", "Generates pixel-perfect, downloadable financial statements on A4 format. The generator programmatically renders corporate headers, date metadata, tabular transaction ledgers with alternating row fills, sub-totals, and summary boxes directly into the HTTP response stream.")
    add_bullet("Automated Excel Workbook Compilation via OpenPyXL", "Assembles dynamic .xlsx workbooks featuring styled headers, freeze-panes, column width auto-fitting, numeric formatting, and native SUM formulas. Users can feed these workbooks directly into external accounting software or personal tax filing workflows.")

    doc.add_page_break()

    # ==========================================
    # CHAPTER 6: SYSTEM TESTING & VERIFICATION
    # ==========================================
    add_chapter_heading(6, "System Testing & Verification")

    add_section_heading("6.1", "Testing Methodology and Strategy")
    add_body(
        "System testing was conducted under a structured, multi-tier quality assurance framework to ensure functional accuracy, "
        "data integrity, mathematical validity of predictive algorithms, and security robustness. Testing encompassed four successive phases:"
    )
    add_bullet("Unit Testing", "Verification of individual model methods, property calculations, and utility functions in complete isolation.")
    add_bullet("Integration Testing", "Validation of inter-module communication, including signal dispatches from Expense creation to Budget threshold evaluation and Notification generation.")
    add_bullet("System Testing", "End-to-end execution of complete user workflows from registration and transaction entry through predictive dashboard visualization and PDF/Excel report downloads.")
    add_bullet("Security & Validation Testing", "Penetration verification testing against SQL injection, Cross-Site Scripting (XSS), Cross-Site Request Forgery (CSRF), and unauthorized cross-user session tampering.")

    add_section_heading("6.2", "Unit and Module Integration Testing")
    add_body(
        "Unit test routines were authored utilizing Python's built-in unittest framework coupled with Django's django.test.TestCase. "
        "Isolated in-memory test databases were spun up to verify transactional rollbacks, model field validations (such as preventing negative "
        "currency entries), and date-range filtering."
    )
    add_body(
        "Integration tests specifically validated that the prediction engine's calculate_eom_prediction correctly handles boundary cases: "
        "new accounts with zero historical transactions, Day 1 of the month (Delapsed = 1), and leap years with 29 days in February."
    )

    add_section_heading("6.3", "Comprehensive System Test Cases and Execution Results")
    add_body(
        "The following matrix summarizes representative test cases executed against the Smart Expense Analyzer production-ready build:"
    )

    add_table_title("6.1", "Comprehensive System Test Cases, Test Scenarios, and Verification Results")
    tc_headers = ["Test ID", "Module", "Test Scenario / Input", "Expected Behavior", "Status"]
    tc_widths = [16, 26, 52, 46, 16]
    tc_data = [
        ["TC-01", "Users", "Register with unique username, valid email, strong password.", "User account created; profile initialized; redirect to login.", "PASS"],
        ["TC-02", "Users", "Register with existing username 'aryag'.", "Error message 'Username already exists' rendered; no DB duplication.", "PASS"],
        ["TC-03", "Users", "Attempt dashboard access without active session.", "Intercepted by @login_required; redirected to login portal.", "PASS"],
        ["TC-04", "Income", "Add ad-hoc income of ₹50,000 from 'Salary'.", "Record saved; dashboard total income updates to ₹50,000.", "PASS"],
        ["TC-05", "Income", "Add recurring income with negative amount (-₹5,000).", "Form validation fails; rejects negative monetary entry.", "PASS"],
        ["TC-06", "Expense", "Log ₹1,200 under 'Food' on active date.", "Record saved; category breakdown chart updates dynamically.", "PASS"],
        ["TC-07", "Budget", "Set monthly budget of ₹30,000 for October 2026.", "Budget recorded; progress bar shows 0% utilization.", "PASS"],
        ["TC-08", "Budget", "Attempt to create second budget for same month.", "Existing budget updated; duplicate row creation prevented.", "PASS"],
        ["TC-09", "Notifs", "Expense total reaches ₹24,500 (81.6% of ₹30k budget).", "80% Warning notification spawned; unread badge increments.", "PASS"],
        ["TC-10", "Notifs", "Expense total reaches ₹31,000 (103.3% of ₹30k budget).", "100% Exceeded alert spawned; UI progress bar flashes red.", "PASS"],
        ["TC-11", "Predict", "Evaluate EOM prediction with zero historical data.", "Falls back gracefully to current velocity without division-by-zero.", "PASS"],
        ["TC-12", "Predict", "Evaluate EOM prediction with 3 months historical data.", "Applies blended formula Vb = w·Vc + (1-w)·Vh; outputs realistic EOM.", "PASS"],
        ["TC-13", "Predict", "Click 'Apply Recommended Budget' for next month.", "Recommended budget written to DB for upcoming month; flash notice.", "PASS"],
        ["TC-14", "Reports", "Request PDF export for October 2026.", "ReportLab compiles A4 PDF with tables; HTTP 200 stream delivered.", "PASS"],
        ["TC-15", "Reports", "Request Excel export for October 2026.", "OpenPyXL compiles valid .xlsx workbook with formulas and headers.", "PASS"],
        ["TC-16", "Security", "Submit expense form without CSRF token.", "HTTP 403 Forbidden generated by Django CSRF middleware.", "PASS"],
        ["TC-17", "Security", "User A attempts to inspect User B's transactions via URL.", "Django ORM query filtered by request.user returns empty / 404.", "PASS"],
    ]
    tc_tbl = doc.add_table(rows=1, cols=5)
    format_table(tc_tbl, tc_widths, tc_headers, tc_data)

    add_section_heading("6.4", "Security, Input Validation, and Edge-Case Analysis")
    add_body(
        "Security validation confirmed complete protection against the OWASP Top 10 vulnerabilities:"
    )
    add_bullet("SQL Injection Prevention", "All database read/write interactions are marshaled through Django's Object-Relational Mapper (ORM), which employs parameterized SQL queries exclusively. Direct raw SQL execution was intentionally eliminated.")
    add_bullet("Cross-Site Scripting (XSS) Mitigation", "The Django Template Engine automatically escapes all dynamic context variables before browser insertion, rendering malicious HTML/JavaScript tag injection benign.")
    add_bullet("Cross-Site Request Forgery (CSRF)", "All mutating POST requests enforce cryptographic CSRF token validation embedded into session state, mitigating cross-origin forgery attacks.")
    add_bullet("Password Cryptography", "Passwords are never stored in plain text. Stored credentials utilize PBKDF2 with SHA-256 and unique per-user cryptographic salts.")

    doc.add_page_break()

    # ==========================================
    # CHAPTER 7: CONCLUSION & FUTURE SCOPE
    # ==========================================
    add_chapter_heading(7, "Conclusion & Future Scope")

    add_section_heading("7.1", "Summary of Contributions and Technical Milestones")
    add_body(
        "The Smart Expense Analyzer successfully demonstrates how modern web engineering principles and mathematical predictive "
        "modeling can be unified to resolve the persistent dilemma of personal financial overspending. By transitioning from passive, "
        "retrospective bookkeeping to active, predictive financial governance, the project bridges the critical gap between raw transaction "
        "logging and actionable fiscal discipline."
    )
    add_body(
        "Key technical achievements realized within the scope of this mini-project include:"
    )
    add_bullet("Engineered a Full-Stack MVT Web Architecture", "Successfully developed, configured, and integrated an enterprise-grade Django platform with modularized apps for authentication, income, expense, budget, prediction, reporting, and notifications.")
    add_bullet("Formulated the Blended Burn-Rate Predictive Engine", "Constructed a mathematically grounded algorithm combining real-time daily expenditure velocity with 3-month weighted moving averages to forecast End-of-Month totals and category allocations.")
    add_bullet("Deployed Proactive Real-Time Alerting", "Implemented an automated two-stage threshold evaluation mechanism (80% warning and 100% breach) delivering immediate in-app notifications.")
    add_bullet("Integrated Multi-Format Automated Reporting", "Built robust programmatic exporters delivering professionally formatted PDF statements via ReportLab and formatted Excel workbooks via OpenPyXL.")

    add_section_heading("7.2", "Practical Benefits and Usability Impact")
    add_body(
        "The practical deployment of Smart Expense Analyzer delivers profound advantages to users:"
    )
    add_bullet("Elimination of Fiscal Blindspots", "Users no longer reach the final week of a month surprised by depleted bank balances; projected EOM totals provide early visibility while time remains to adjust spending habits.")
    add_bullet("Empowering Informed Decision Making", "Actionable natural language financial insights translate complex statistical spending trends into clear guidance (e.g. flagging disproportionate dining out or shopping expenditures).")
    add_bullet("Absolute Data Privacy", "Unlike commercial advertising-supported mobile applications, the platform maintains strict user confidentiality without commercial tracking, credit card marketing, or data monetization.")

    add_section_heading("7.3", "System Limitations")
    add_body(
        "Despite its comprehensive feature set, the current operational build recognizes specific boundaries: transaction logging "
        "requires user manual input via web forms; operations are calibrated exclusively to single-currency denomination (₹); and multi-banking "
        "account aggregation is not natively embedded."
    )

    add_section_heading("7.4", "Roadmap for Future Research and Enhancements")
    add_body(
        "The modular architecture of Smart Expense Analyzer facilitates multiple exciting avenues for subsequent engineering cycles:"
    )
    add_bullet("Bank SMS & UPI Notification Parsing", "Developing an Android native companion client or progressive web app (PWA) equipped with on-device regular expression engines to parse transactional SMS headers and UPI push notifications automatically, reducing manual data entry to zero.")
    add_bullet("Deep Learning Time-Series Models (LSTM / GRU)", "Transitioning from Weighted Moving Averages to Long Short-Term Memory (LSTM) recurrent neural networks capable of learning complex non-linear seasonal cycles (such as festival spending, annual insurance premiums, and holiday travel).")
    add_bullet("Computer Vision Receipt Scanning (OCR)", "Integrating Tesseract OCR or Google Cloud Vision API to enable photographic receipt scanning, automatically extracting vendor names, dates, line items, and total amounts from paper receipts.")
    add_bullet("Multi-Currency Support & Live Forex Integration", "Incorporating real-time currency conversion APIs to facilitate seamless expense logging across international currencies for users engaged in foreign travel or cross-border freelance trade.")

    doc.add_page_break()

    # ==========================================
    # REFERENCES
    # ==========================================
    add_preliminary_heading("References")

    refs = [
        "[1] Lusardi, A., & Mitchell, O. S. (2014). The economic importance of financial literacy: Theory and evidence. Journal of Economic Literature, 52(1), 5-44.",
        "[2] Kaye, J., McCuistion, M., Gulotta, R., & Shamma, D. A. (2014). Money talks: Tracking personal finances. In Proceedings of the SIGCHI Conference on Human Factors in Computing Systems (pp. 521-530). ACM.",
        "[3] Siddiqui, S., & Sharma, M. (2018). Comparative analysis of automated personal finance management systems. International Journal of Computer Applications, 180(14), 12-19.",
        "[4] Django Software Foundation. (2025). Django documentation (Release 5.1/6.0). Retrieved October 1, 2026, from https://docs.djangoproject.com/en/",
        "[5] ReportLab Europe Ltd. (2024). ReportLab PDF generation user guide. Retrieved September 15, 2026, from https://www.reportlab.com/documentation/",
        "[6] Gazoni, E., & Clark, C. (2024). OpenPyXL: A Python library to read/write Excel 2010 xlsx/xlsm files. Retrieved August 20, 2026, from https://openpyxl.readthedocs.io/",
        "[7] Chart.js Documentation Team. (2024). Chart.js: Simple yet flexible JavaScript charting for designers & developers. Retrieved July 12, 2026, from https://www.chartjs.org/",
        "[8] Hyndman, R. J., & Athanasopoulos, G. (2018). Forecasting: Principles and practice (2nd ed.). OTexts: Melbourne, Australia.",
        "[9] Warren, E., & Tyagi, A. W. (2005). All your worth: The ultimate lifetime money plan. Free Press: New York.",
        "[10] Grinberg, M. (2018). Flask web development: Developing web applications with Python (2nd ed.). O'Reilly Media: Sebastopol, CA.",
        "[11] Percival, H. (2017). Test-driven development with Python: Obey the testing goat: Using Django, Selenium, and JavaScript. O'Reilly Media.",
        "[12] Box, G. E., Jenkins, G. M., Reinsel, G. C., & Ljung, G. M. (2015). Time series analysis: Forecasting and control (5th ed.). John Wiley & Sons: Hoboken, NJ.",
        "[13] Mozilla Developer Network. (2026). Web security guidelines: Cross-site request forgery prevention. MDN Web Docs. Retrieved from https://developer.mozilla.org/en-US/docs/Web/Security",
        "[14] Open Web Application Security Project (OWASP). (2025). Top 10 web application security risks. Retrieved from https://owasp.org/Top10/",
        "[15] APJ Abdul Kalam Technological University. (2024). Curriculum and syllabi for Master of Computer Applications (MCA) Degree Programme. Directorate of Academic Research, KTU: Thiruvananthapuram.",
    ]

    for ref in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(6)
        r = p.add_run(ref)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(11)

    doc.add_page_break()

    # ==========================================
    # APPENDICES
    # ==========================================
    add_preliminary_heading("Appendix A: Key Django Models Source Code")

    add_body(
        "The following Python listing demonstrates the core relational entity definitions implemented in "
        "the expense, income, budget, and notifications modules:"
    )

    code_models = (
        "# expense/models.py\n"
        "from django.db import models\n"
        "from django.contrib.auth.models import User\n\n"
        "class Expense(models.Model):\n"
        "    CATEGORY_CHOICES = [\n"
        "        ('food', 'Food'), ('travel', 'Travel'), ('shopping', 'Shopping'),\n"
        "        ('bills', 'Bills'), ('education', 'Education'), ('health', 'Health'),\n"
        "        ('other', 'Other'),\n"
        "    ]\n"
        "    user = models.ForeignKey(User, on_delete=models.CASCADE)\n"
        "    amount = models.DecimalField(max_digits=10, decimal_places=2)\n"
        "    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)\n"
        "    date = models.DateField()\n"
        "    description = models.TextField(blank=True)\n\n"
        "    def __str__(self):\n"
        "        return f\"{self.user.username} - {self.amount}\"\n\n"
        "# income/models.py\n"
        "class Income(models.Model):\n"
        "    user = models.ForeignKey(User, on_delete=models.CASCADE)\n"
        "    amount = models.DecimalField(max_digits=10, decimal_places=2)\n"
        "    source = models.CharField(max_length=100)\n"
        "    date = models.DateField()\n"
        "    description = models.TextField(blank=True)\n"
        "    is_recurring = models.BooleanField(default=False)\n\n"
        "class RecurringIncome(models.Model):\n"
        "    FREQUENCY_CHOICES = [('monthly', 'Monthly'), ('biweekly', 'Bi-Weekly'), ('weekly', 'Weekly')]\n"
        "    user = models.ForeignKey(User, on_delete=models.CASCADE)\n"
        "    source = models.CharField(max_length=100, default='Salary')\n"
        "    amount = models.DecimalField(max_digits=10, decimal_places=2)\n"
        "    frequency = models.CharField(max_length=20, choices=FREQUENCY_CHOICES, default='monthly')\n"
        "    credit_day = models.PositiveSmallIntegerField(default=1)\n"
        "    is_active = models.BooleanField(default=True)\n\n"
        "# budget/models.py\n"
        "class Budget(models.Model):\n"
        "    user = models.ForeignKey(User, on_delete=models.CASCADE)\n"
        "    amount = models.DecimalField(max_digits=10, decimal_places=2)\n"
        "    month = models.DateField()\n\n"
        "# notifications/models.py\n"
        "class Notification(models.Model):\n"
        "    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')\n"
        "    title = models.CharField(max_length=255)\n"
        "    message = models.TextField()\n"
        "    notification_type = models.CharField(max_length=50)\n"
        "    is_read = models.BooleanField(default=False)\n"
        "    created_at = models.DateTimeField(auto_now_add=True)"
    )
    add_code_block(code_models)

    doc.add_paragraph().paragraph_format.space_after = Pt(16)
    add_preliminary_heading("Appendix B: Predictive Analytics Engine Formulation Code")

    add_body(
        "The following listing highlights the blended daily burn rate and End-of-Month predictive engine implementation:"
    )

    code_engine = (
        "# prediction/engine.py\n"
        "import calendar\n"
        "from datetime import date\n"
        "from decimal import Decimal\n"
        "from django.db.models import Sum\n"
        "from expense.models import Expense\n\n"
        "def calculate_eom_prediction(user, today):\n"
        "    days_in_month = calendar.monthrange(today.year, today.month)[1]\n"
        "    days_elapsed = today.day\n"
        "    days_remaining = days_in_month - days_elapsed\n\n"
        "    start_date, next_month_date = get_month_range(today.year, today.month)\n"
        "    current_qs = Expense.objects.filter(user=user, date__gte=start_date, date__lt=next_month_date)\n"
        "    spent_so_far = float(current_qs.aggregate(t=Sum('amount'))['t'] or 0.0)\n\n"
        "    current_daily_rate = spent_so_far / days_elapsed if days_elapsed > 0 else 0.0\n"
        "    history = get_historical_monthly_expenses(user, today, num_months=3)\n\n"
        "    if history:\n"
        "        hist_daily_rates = [h['daily_avg'] for h in history if h['daily_avg'] > 0]\n"
        "        baseline_daily_rate = sum(hist_daily_rates) / len(hist_daily_rates) if hist_daily_rates else current_daily_rate\n"
        "    else:\n"
        "        baseline_daily_rate = current_daily_rate\n\n"
        "    # Dynamic temporal blending weight\n"
        "    weight_current = days_elapsed / days_in_month\n"
        "    blended_daily_rate = (weight_current * current_daily_rate) + ((1.0 - weight_current) * baseline_daily_rate)\n\n"
        "    projected_remaining = blended_daily_rate * days_remaining\n"
        "    projected_eom_total = spent_so_far + projected_remaining\n\n"
        "    return {\n"
        "        'spent_so_far': round(spent_so_far, 2),\n"
        "        'current_daily_rate': round(current_daily_rate, 2),\n"
        "        'blended_daily_rate': round(blended_daily_rate, 2),\n"
        "        'projected_remaining': round(projected_remaining, 2),\n"
        "        'projected_eom_total': round(projected_eom_total, 2),\n"
        "        'days_elapsed': days_elapsed,\n"
        "        'days_remaining': days_remaining,\n"
        "        'days_in_month': days_in_month,\n"
        "    }"
    )
    add_code_block(code_engine)

    # Save Document
    output_filename = "SmartExpenseAnalyzer_MiniProject_Report.docx"
    doc.save(output_filename)
    print(f"Report successfully generated and saved to: {output_filename}")

if __name__ == "__main__":
    create_report()
