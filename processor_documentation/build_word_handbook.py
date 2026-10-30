#!/usr/bin/env python3
"""
SMVDU TITAN-X Microprocessor Technical Handbook - Microsoft Word (.docx) Generator
Generates a publication-grade, fully justified Microsoft Word document matching the
official institutional visual identity and layout of the PDF handbook.
"""

import os
import sys
import glob
import re
import lxml.html
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION, WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
FIGURES_DIR = os.path.join(SCRIPT_DIR, "figures")
PNG_DIR = os.path.join(SCRIPT_DIR, "figures_png")
ASSETS_DIR = os.path.join(SCRIPT_DIR, "assets")
HTML_PATH = os.path.join(SCRIPT_DIR, "TITAN_X_Technical_Handbook.html")
OUTPUT_DOCX = os.path.join(SCRIPT_DIR, "TITAN_X_Technical_Handbook.docx")
DOWNLOADS_DOCX = "/home/anupam-sarashwat/Downloads/TITAN_X_Technical_Handbook.docx"

# Color Palette
COLOR_GREEN = RGBColor(4, 86, 46)      # #04562e
COLOR_SAFFRON = RGBColor(253, 114, 13) # #fd720d
COLOR_BODY = RGBColor(30, 41, 59)      # #1e293b
COLOR_MUTED = RGBColor(100, 116, 139)  # #64748b
HEX_GREEN = "04562E"
HEX_SAFFRON = "FD720D"
HEX_BG_LIGHT = "F8FAFC"
HEX_BG_ALT = "F1F5F9"
HEX_BORDER = "CBD5E1"

def ensure_png_figures():
    """Ensure all 40 CAD SVG figures are converted to high-res PNGs."""
    os.makedirs(PNG_DIR, exist_ok=True)
    import cairosvg
    svg_files = sorted(glob.glob(os.path.join(FIGURES_DIR, "*.svg")))
    print(f"--> Checking {len(svg_files)} CAD figures for Word embedding...")
    for svg in svg_files:
        png_name = os.path.splitext(os.path.basename(svg))[0] + ".png"
        png_path = os.path.join(PNG_DIR, png_name)
        if not os.path.exists(png_path) or os.path.getsize(png_path) == 0:
            scale = 1.0 if "gods_eye" in png_name else 2.5
            cairosvg.svg2png(url=svg, write_to=png_path, scale=scale)
    print(f"--> All {len(svg_files)} CAD figures ready as PNGs.")

def clean_latex(text):
    """Replace LaTeX macros with clean Unicode mathematical symbols."""
    replacements = [
        (r'\ge', '≥'), (r'\le', '≤'), (r'\times', '×'),
        (r'\cdot', '·'), (r'\approx', '≈'), (r'\ne', '≠'),
        (r'\rightarrow', '→'), (r'\leftarrow', '←'),
        (r'\pm', '±'), (r'\mu', 'μ'), (r'\Omega', 'Ω'),
        (r'\{', '{'), (r'\}', '}'),
        (r'\$', '$'),
    ]
    res = text
    for pat, rep in replacements:
        res = res.replace(pat, rep)
    # Strip boundary dollar signs
    res = re.sub(r'^\$\$(.*?)\$\$$', r'\1', res.strip())
    res = re.sub(r'^\$(.*?)\$$', r'\1', res.strip())
    return res

def set_cell_margins(cell, top=60, bottom=60, left=100, right=100):
    """Set cell padding in dxa (1 pt = 20 dxa)."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def set_cell_shading(cell, color_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    tcPr.append(shd)

def setup_header_footer(section, is_landscape=False):
    """Build the official institutional header and footer with dynamic pagination."""
    width_in = Inches(10.69) if is_landscape else Inches(7.07)
    
    # ---------------- HEADER ----------------
    header = section.header
    header.is_linked_to_previous = False
    
    # Clear default paragraph
    for p in header.paragraphs:
        p.text = ""
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
    
    # 3-Column Header Table
    tbl = header.add_table(1, 3, width_in)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    
    tblPr = tbl._tbl.tblPr
    tblBorders = parse_xml(f'''
        <w:tblBorders {nsdecls("w")}>
            <w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/><w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>
        </w:tblBorders>
    ''')
    tblPr.append(tblBorders)
    
    if is_landscape:
        tbl.columns[0].width = Inches(4.5)
        tbl.columns[1].width = Inches(5.1)
        tbl.columns[2].width = Inches(1.09)
    else:
        tbl.columns[0].width = Inches(3.3)
        tbl.columns[1].width = Inches(2.9)
        tbl.columns[2].width = Inches(0.87)
        
    emblem_png = os.path.join(ASSETS_DIR, "smvdu_emblem.png")
    badge_png = os.path.join(ASSETS_DIR, "titan_x_ic_badge.png")
    header_bar_png = os.path.join(ASSETS_DIR, "accent_bar_header.png")
    footer_bar_png = os.path.join(ASSETS_DIR, "accent_bar_footer.png")
    
    # Cell 0: Emblem & Titles
    c0 = tbl.cell(0, 0)
    p0 = c0.paragraphs[0]
    p0.paragraph_format.space_before = Pt(0)
    p0.paragraph_format.space_after = Pt(0)
    p0.paragraph_format.line_spacing = 1.05
    if os.path.exists(emblem_png):
        r_img = p0.add_run()
        r_img.add_picture(emblem_png, height=Inches(0.40))
        r_sep = p0.add_run("   |   ")
        r_sep.font.color.rgb = COLOR_SAFFRON
        r_sep.bold = True
    r_t1 = p0.add_run("SMVDU TITAN X\n")
    r_t1.bold = True
    r_t1.font.size = Pt(10.5)
    r_t1.font.color.rgb = COLOR_GREEN
    r_t2 = p0.add_run("      5-Core • 64-bit Microprocessor\n")
    r_t2.font.size = Pt(7.2)
    r_t2.font.color.rgb = COLOR_GREEN
    r_t3 = p0.add_run("      Technical Handbook")
    r_t3.font.size = Pt(7.2)
    r_t3.font.color.rgb = COLOR_GREEN

    # Cell 1: University & Team
    c1 = tbl.cell(0, 1)
    p1 = c1.paragraphs[0]
    p1.paragraph_format.space_before = Pt(0)
    p1.paragraph_format.space_after = Pt(0)
    p1.paragraph_format.line_spacing = 1.05
    r_u1 = p1.add_run("School of Electronics & Communication\n")
    r_u1.bold = True
    r_u1.font.size = Pt(7.2)
    r_u1.font.color.rgb = COLOR_GREEN
    r_u2 = p1.add_run("Shri Mata Vaishno Devi University, Katra\n")
    r_u2.font.size = Pt(6.8)
    r_u2.font.color.rgb = COLOR_GREEN
    r_team = p1.add_run("Team: Anupam Sarashwat | Harsh Mishra | Om Kumar")
    r_team.font.size = Pt(6.2)
    r_team.font.color.rgb = COLOR_GREEN

    # Cell 2: Badge
    c2 = tbl.cell(0, 2)
    p2 = c2.paragraphs[0]
    p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p2.paragraph_format.space_before = Pt(0)
    p2.paragraph_format.space_after = Pt(0)
    if os.path.exists(badge_png):
        r_b = p2.add_run()
        r_b.add_picture(badge_png, height=Inches(0.40))
        
    # Header Accent Divider Bar
    p_bar = header.add_paragraph()
    p_bar.paragraph_format.space_before = Pt(3)
    p_bar.paragraph_format.space_after = Pt(0)
    if os.path.exists(header_bar_png):
        r_bar = p_bar.add_run()
        r_bar.add_picture(header_bar_png, width=width_in, height=Pt(2.8))

    # ---------------- FOOTER ----------------
    footer = section.footer
    footer.is_linked_to_previous = False
    for p in footer.paragraphs:
        p.text = ""
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)

    # Footer Accent Divider Bar
    p_fbar = footer.add_paragraph()
    p_fbar.paragraph_format.space_before = Pt(0)
    p_fbar.paragraph_format.space_after = Pt(3)
    if os.path.exists(footer_bar_png):
        r_fbar = p_fbar.add_run()
        r_fbar.add_picture(footer_bar_png, width=width_in, height=Pt(2.8))

    # 2-Column Footer Table
    ftbl = footer.add_table(1, 2, width_in)
    ftbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    ftblBorders = parse_xml(f'''
        <w:tblBorders {nsdecls("w")}>
            <w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/><w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>
        </w:tblBorders>
    ''')
    ftbl._tbl.tblPr.append(ftblBorders)
    
    if is_landscape:
        ftbl.columns[0].width = Inches(7.5)
        ftbl.columns[1].width = Inches(3.19)
    else:
        ftbl.columns[0].width = Inches(4.5)
        ftbl.columns[1].width = Inches(2.57)

    fc0 = ftbl.cell(0, 0)
    fp0 = fc0.paragraphs[0]
    fp0.paragraph_format.space_before = Pt(0)
    fp0.paragraph_format.space_after = Pt(0)
    fr0 = fp0.add_run("SMVDU TITAN X  |  Technical Handbook  |")
    fr0.font.size = Pt(7.8)
    fr0.font.color.rgb = COLOR_GREEN
    fr0.bold = True

    fc1 = ftbl.cell(0, 1)
    fp1 = fc1.paragraphs[0]
    fp1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    fp1.paragraph_format.space_before = Pt(0)
    fp1.paragraph_format.space_after = Pt(0)
    fr_slash = fp1.add_run("/ ")
    fr_slash.bold = True
    fr_slash.font.size = Pt(9.5)
    fr_slash.font.color.rgb = COLOR_SAFFRON
    fr1 = fp1.add_run("Page ")
    fr1.font.size = Pt(7.8)
    fr1.font.color.rgb = COLOR_GREEN
    fr1.bold = True
    fld = parse_xml(r'<w:fldSimple %s w:instr="PAGE"/>' % nsdecls('w'))
    fr1._r.append(fld)

def add_formatted_runs(p, node, bold=False, italic=False, code=False):
    """Recursively append formatted runs from HTML elements."""
    if node.text:
        text = clean_latex(node.text)
        r = p.add_run(text)
        r.bold = bold
        r.italic = italic
        if code:
            r.font.name = "Consolas"
            r.font.size = Pt(8.0)
            r.font.color.rgb = COLOR_GREEN
    for child in node:
        c_bold = bold or child.tag in ['strong', 'b']
        c_italic = italic or child.tag in ['em', 'i']
        c_code = code or child.tag == 'code'
        add_formatted_runs(p, child, c_bold, c_italic, c_code)
        if child.tail:
            text = clean_latex(child.tail)
            r = p.add_run(text)
            r.bold = bold
            r.italic = italic
            if code:
                r.font.name = "Consolas"
                r.font.size = Pt(8.0)
                r.font.color.rgb = COLOR_GREEN

def add_callout(doc, element, border_color=HEX_SAFFRON, bg_color=HEX_BG_LIGHT, is_landscape=False):
    """Add a shaded callout box with a thick left colored border, fully justified."""
    width_in = Inches(10.69) if is_landscape else Inches(7.07)
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl.columns[0].width = width_in
    
    # Left border only
    borders = parse_xml(f'''
        <w:tblBorders {nsdecls("w")}>
            <w:top w:val="none"/>
            <w:left w:val="single" w:sz="24" w:space="0" w:color="{border_color}"/>
            <w:bottom w:val="none"/>
            <w:right w:val="none"/>
            <w:insideH w:val="none"/>
            <w:insideV w:val="none"/>
        </w:tblBorders>
    ''')
    tbl._tbl.tblPr.append(borders)
    
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, bg_color)
    set_cell_margins(cell, top=100, bottom=100, left=140, right=140)
    
    # Extract paragraphs inside element
    sub_ps = element.xpath('.//p')
    if not sub_ps:
        sub_ps = [element]
        
    for idx, p_el in enumerate(sub_ps):
        if idx == 0:
            p = cell.paragraphs[0]
        else:
            p = cell.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.15
        add_formatted_runs(p, p_el)

def add_cad_figure(doc, fig_div, is_landscape=False):
    """Render a semiconductor CAD figure block with pre-guide, image, caption, and post-guide."""
    width_in = Inches(10.4) if is_landscape else Inches(6.8)
    
    # Pre-figure Learning Objective Guide
    pre_guides = fig_div.xpath('.//div[contains(@class, "pre-guide")]')
    if pre_guides:
        add_callout(doc, pre_guides[0], border_color=HEX_GREEN, bg_color=HEX_BG_LIGHT, is_landscape=is_landscape)
        doc.add_paragraph().paragraph_format.space_after = Pt(2)
        
    # CAD Vector Figure Image
    imgs = fig_div.xpath('.//img')
    if imgs:
        src = imgs[0].get("src", "")
        svg_name = os.path.basename(src)
        png_name = os.path.splitext(svg_name)[0] + ".png"
        png_path = os.path.join(PNG_DIR, png_name)
        if os.path.exists(png_path):
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_before = Pt(4)
            p_img.paragraph_format.space_after = Pt(3)
            r = p_img.add_run()
            r.add_picture(png_path, width=width_in)
            
    # Caption
    captions = fig_div.xpath('.//div[contains(@class, "cad-caption")]')
    if captions:
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(2)
        p_cap.paragraph_format.space_after = Pt(4)
        add_formatted_runs(p_cap, captions[0])

    # Post-figure Interpretation Guide
    post_guides = fig_div.xpath('.//div[contains(@class, "post-guide")]')
    if post_guides:
        add_callout(doc, post_guides[0], border_color=HEX_SAFFRON, bg_color=HEX_BG_LIGHT, is_landscape=is_landscape)
        doc.add_paragraph().paragraph_format.space_after = Pt(4)

def add_table(doc, table_el, is_landscape=False):
    """Convert an HTML table into a styled Word table with green headers and zebra striping."""
    rows = table_el.xpath('.//tr')
    if not rows:
        return
        
    # Determine max columns
    max_cols = max(len(r.xpath('./th | ./td')) for r in rows)
    width_in = Inches(10.69) if is_landscape else Inches(7.07)
    
    tbl = doc.add_table(rows=len(rows), cols=max_cols)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    
    # Table borders
    borders = parse_xml(f'''
        <w:tblBorders {nsdecls("w")}>
            <w:top w:val="single" w:sz="6" w:space="0" w:color="{HEX_BORDER}"/>
            <w:bottom w:val="single" w:sz="6" w:space="0" w:color="{HEX_BORDER}"/>
            <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{HEX_BORDER}"/>
            <w:insideV w:val="none"/>
            <w:left w:val="none"/>
            <w:right w:val="none"/>
        </w:tblBorders>
    ''')
    tbl._tbl.tblPr.append(borders)
    
    col_w = int(width_in / max_cols)
    for col in tbl.columns:
        col.width = col_w
        
    for r_idx, r_el in enumerate(rows):
        cells_el = r_el.xpath('./th | ./td')
        is_header = bool(r_el.xpath('./th')) or (r_idx == 0 and r_el.getparent().tag == 'thead')
        row_obj = tbl.rows[r_idx]
        
        # Row properties
        trPr = row_obj._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        if is_header:
            trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
            
        for c_idx in range(max_cols):
            cell_obj = row_obj.cells[c_idx]
            set_cell_margins(cell_obj, top=60, bottom=60, left=80, right=80)
            
            if is_header:
                set_cell_shading(cell_obj, HEX_GREEN)
            else:
                shading_color = HEX_BG_LIGHT if r_idx % 2 == 1 else "FFFFFF"
                set_cell_shading(cell_obj, shading_color)
                
            if c_idx < len(cells_el):
                c_el = cells_el[c_idx]
                p = cell_obj.paragraphs[0]
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.05
                
                # Align based on style
                style_attr = c_el.get("style", "").lower()
                if "text-align: center" in style_attr:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                elif "text-align: right" in style_attr:
                    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                else:
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    
                add_formatted_runs(p, c_el, bold=is_header)
                if is_header:
                    for r in p.runs:
                        r.font.color.rgb = RGBColor(255, 255, 255)
                        r.font.size = Pt(8.0)
                        r.bold = True
                else:
                    for r in p.runs:
                        if not r.font.size:
                            r.font.size = Pt(8.0)

    # Space after table
    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(0)
    p_sp.paragraph_format.space_after = Pt(4)

def build_word_document():
    print("--> Starting SMVDU TITAN-X Technical Handbook (.docx) compilation...")
    ensure_png_figures()
    
    if not os.path.exists(HTML_PATH):
        print(f"Error: Missing compiled HTML: {HTML_PATH}", file=sys.stderr)
        sys.exit(1)
        
    tree = lxml.html.parse(HTML_PATH)
    body = tree.xpath('//body')[0]
    
    doc = Document()
    
    # Configure Initial Portrait Section
    sec1 = doc.sections[0]
    sec1.orientation = WD_ORIENT.PORTRAIT
    sec1.page_width = Inches(8.27)
    sec1.page_height = Inches(11.69)
    sec1.top_margin = Inches(1.0)
    sec1.bottom_margin = Inches(0.8)
    sec1.left_margin = Inches(0.6)
    sec1.right_margin = Inches(0.6)
    setup_header_footer(sec1, is_landscape=False)
    
    current_landscape = False
    
    elements = list(body)
    print(f"--> Processing {len(elements)} structural elements into Word document...")
    
    for el in elements:
        tag = el.tag
        
        # 1. Landscape Section Container
        if tag == 'div' and 'landscape-page' in el.get('class', ''):
            # Switch to Landscape Section
            sec_l = doc.add_section(WD_SECTION.NEW_PAGE)
            sec_l.orientation = WD_ORIENT.LANDSCAPE
            sec_l.page_width = Inches(11.69)
            sec_l.page_height = Inches(8.27)
            sec_l.top_margin = Inches(0.75)
            sec_l.bottom_margin = Inches(0.65)
            sec_l.left_margin = Inches(0.5)
            sec_l.right_margin = Inches(0.5)
            setup_header_footer(sec_l, is_landscape=True)
            current_landscape = True
            
            # Process figure inside landscape page
            for sub_el in el:
                if 'cad-figure' in sub_el.get('class', ''):
                    add_cad_figure(doc, sub_el, is_landscape=True)
                elif sub_el.tag == 'p':
                    p = doc.add_paragraph()
                    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                    add_formatted_runs(p, sub_el)
                    
            # Switch back to Portrait Section
            sec_p = doc.add_section(WD_SECTION.NEW_PAGE)
            sec_p.orientation = WD_ORIENT.PORTRAIT
            sec_p.page_width = Inches(8.27)
            sec_p.page_height = Inches(11.69)
            sec_p.top_margin = Inches(1.0)
            sec_p.bottom_margin = Inches(0.8)
            sec_p.left_margin = Inches(0.6)
            sec_p.right_margin = Inches(0.6)
            setup_header_footer(sec_p, is_landscape=False)
            current_landscape = False
            continue
            
        # 2. Standalone CAD Figure
        if tag == 'div' and 'cad-figure' in el.get('class', ''):
            add_cad_figure(doc, el, is_landscape=current_landscape)
            continue
            
        # 3. Headings
        if tag == 'h1':
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(14)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            add_formatted_runs(p, el, bold=True)
            for r in p.runs:
                r.font.size = Pt(15.0)
                r.font.color.rgb = COLOR_GREEN
                r.bold = True
            continue
            
        if tag == 'h2':
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(11)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            add_formatted_runs(p, el, bold=True)
            for r in p.runs:
                r.font.size = Pt(12.5)
                r.font.color.rgb = COLOR_GREEN
                r.bold = True
            continue
            
        if tag == 'h3':
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(9)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.keep_with_next = True
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            add_formatted_runs(p, el, bold=True)
            for r in p.runs:
                r.font.size = Pt(10.5)
                r.font.color.rgb = COLOR_GREEN
                r.bold = True
            continue
            
        if tag == 'h4':
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(7)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.keep_with_next = True
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            add_formatted_runs(p, el, bold=True)
            for r in p.runs:
                r.font.size = Pt(9.5)
                r.font.color.rgb = RGBColor(51, 65, 85)
                r.bold = True
            continue
            
        # 4. Blockquotes (Architecture 5-Part Sequence)
        if tag == 'blockquote':
            add_callout(doc, el, border_color=HEX_SAFFRON, bg_color=HEX_BG_LIGHT, is_landscape=current_landscape)
            doc.add_paragraph().paragraph_format.space_after = Pt(3)
            continue
            
        # 5. Tables
        if tag == 'table':
            add_table(doc, el, is_landscape=current_landscape)
            continue
            
        # 6. Unordered Lists (ul)
        if tag == 'ul':
            lis = el.xpath('./li')
            for li in lis:
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Inches(0.25)
                p.paragraph_format.space_before = Pt(1)
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.line_spacing = 1.15
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                r_bullet = p.add_run("•  ")
                r_bullet.bold = True
                r_bullet.font.color.rgb = COLOR_GREEN
                add_formatted_runs(p, li)
            continue
            
        # 7. Ordered Lists (ol)
        if tag == 'ol':
            lis = el.xpath('./li')
            for idx, li in enumerate(lis, 1):
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Inches(0.25)
                p.paragraph_format.space_before = Pt(1)
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.line_spacing = 1.15
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                r_num = p.add_run(f"{idx}.  ")
                r_num.bold = True
                r_num.font.color.rgb = COLOR_GREEN
                add_formatted_runs(p, li)
            continue
            
        # 8. Code Blocks (pre)
        if tag == 'pre':
            code_text = el.text_content().strip()
            width_in = Inches(10.69) if current_landscape else Inches(7.07)
            tbl = doc.add_table(rows=1, cols=1)
            tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            tbl.autofit = False
            tbl.columns[0].width = width_in
            borders = parse_xml(f'''
                <w:tblBorders {nsdecls("w")}>
                    <w:top w:val="single" w:sz="4" w:space="0" w:color="{HEX_BORDER}"/>
                    <w:left w:val="single" w:sz="12" w:space="0" w:color="{HEX_GREEN}"/>
                    <w:bottom w:val="single" w:sz="4" w:space="0" w:color="{HEX_BORDER}"/>
                    <w:right w:val="single" w:sz="4" w:space="0" w:color="{HEX_BORDER}"/>
                    <w:insideH w:val="none"/><w:insideV w:val="none"/>
                </w:tblBorders>
            ''')
            tbl._tbl.tblPr.append(borders)
            cell = tbl.cell(0, 0)
            set_cell_shading(cell, HEX_BG_ALT)
            set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(code_text)
            r.font.name = "Consolas"
            r.font.size = Pt(7.8)
            r.font.color.rgb = RGBColor(15, 23, 42)
            doc.add_paragraph().paragraph_format.space_after = Pt(3)
            continue
            
        # 9. Horizontal Rules (hr)
        if tag == 'hr':
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(4)
            pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="4" w:space="1" w:color="{HEX_BORDER}"/></w:pBdr>')
            p._p.get_or_add_pPr().append(pBdr)
            continue
            
        # 10. Standard Paragraph (p)
        if tag == 'p':
            # Skip empty paragraphs or page breaks
            if not el.text_content().strip():
                continue
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.15
            # MANDATORY REQUIREMENT: FULL JUSTIFICATION
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            add_formatted_runs(p, el)
            for r in p.runs:
                if not r.font.size:
                    r.font.size = Pt(9.0)
                if not r.font.name:
                    r.font.name = "Calibri"
            continue

    # Save Word document
    print(f"--> Saving compiled Word document to: {OUTPUT_DOCX}")
    doc.save(OUTPUT_DOCX)
    
    # Copy to Downloads directory
    import shutil
    shutil.copyfile(OUTPUT_DOCX, DOWNLOADS_DOCX)
    file_size = os.path.getsize(DOWNLOADS_DOCX)
    print(f"--> Successfully delivered Word document to: {DOWNLOADS_DOCX}")
    print(f"    Size: {file_size:,} bytes ({file_size / (1024*1024):.2f} MB)")
    print(f"    Sections: {len(doc.sections)} (Portrait + Dedicated Landscape)")
    print(f"    Paragraphs: {len(doc.paragraphs)}")
    print(f"    Tables: {len(doc.tables)}")

if __name__ == "__main__":
    build_word_document()
