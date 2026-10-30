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
import base64
import hashlib
import shutil
import subprocess
import lxml.html
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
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

def ensure_header_banners():
    """Ensure high-resolution header banner PNGs are generated for portrait and landscape."""
    p_out = os.path.join(ASSETS_DIR, "header_banner_portrait.png")
    l_out = os.path.join(ASSETS_DIR, "header_banner_landscape.png")
    if os.path.exists(p_out) and os.path.exists(l_out):
        return

    emblem_path = os.path.join(ASSETS_DIR, "smvdu_emblem.png")
    badge_path = os.path.join(ASSETS_DIR, "titan_x_ic_badge.png")

    with open(emblem_path, "rb") as ef:
        emblem_b64 = base64.b64encode(ef.read()).decode()
    with open(badge_path, "rb") as bf:
        badge_b64 = base64.b64encode(bf.read()).decode()

    def create_header_html(width_px):
        return f'''<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{
    width: {width_px}px;
    height: 180px;
    background: transparent;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}}
.header-row {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    height: 168px;
    padding: 0 4px;
}}
.left-block {{
    display: flex;
    align-items: center;
}}
.left-block img {{
    height: 132px;
    width: auto;
    object-fit: contain;
    margin-right: 28px;
}}
.sep-bar {{
    width: 6px;
    height: 120px;
    background-color: #fd720d;
    margin-right: 28px;
    border-radius: 3px;
}}
.title-block {{
    display: flex;
    flex-direction: column;
    justify-content: center;
}}
.title-main {{
    font-size: 38px;
    font-weight: 800;
    color: #04562e;
    letter-spacing: 0.6px;
    line-height: 1.15;
}}
.title-sub {{
    font-size: 24px;
    font-weight: 600;
    color: #04562e;
    line-height: 1.25;
}}
.title-desc {{
    font-size: 24px;
    font-weight: 500;
    color: #04562e;
    line-height: 1.25;
}}
.center-block {{
    display: flex;
    align-items: center;
    margin-left: auto;
    margin-right: 36px;
}}
.team-block {{
    display: flex;
    flex-direction: column;
    justify-content: center;
}}
.dept-title {{
    font-size: 22px;
    font-weight: 700;
    color: #04562e;
    line-height: 1.25;
}}
.univ-title {{
    font-size: 20px;
    font-weight: 600;
    color: #04562e;
    line-height: 1.25;
}}
.team-sep {{
    height: 4.5px;
    background-color: #fd720d;
    margin: 6px 0;
    width: 100%;
    border-radius: 2px;
}}
.team-text {{
    font-size: 19.5px;
    color: #04562e;
    line-height: 1.25;
}}
.badge-block {{
    display: flex;
    align-items: center;
}}
.badge-block img {{
    height: 138px;
    width: auto;
    object-fit: contain;
}}
.accent-bar {{
    display: flex;
    height: 11px;
    width: 100%;
}}
.bar-orange {{
    width: 14%;
    background-color: #fd720d;
}}
.bar-grad {{
    width: 22px;
    background: linear-gradient(135deg, #fd720d 50%, #04562e 50%);
}}
.bar-green {{
    flex: 1;
    background-color: #04562e;
}}
</style>
</head>
<body>
  <div class="header-row">
    <div class="left-block">
      <img src="data:image/png;base64,{emblem_b64}" />
      <div class="sep-bar"></div>
      <div class="title-block">
        <div class="title-main">SMVDU TITAN X</div>
        <div class="title-sub">5-Core &bull; 64-bit Microprocessor</div>
        <div class="title-desc">Technical Handbook</div>
      </div>
    </div>
    <div class="center-block">
      <div class="sep-bar"></div>
      <div class="team-block">
        <div class="dept-title">School of Electronics & Communication</div>
        <div class="univ-title">Shri Mata Vaishno Devi University, Katra</div>
        <div class="team-sep"></div>
        <div class="team-text"><strong>Team:</strong> Anupam Sarashwat (23BEC014) |</div>
        <div class="team-text">Harsh Mishra (23BEC027) | Om Kumar (23BEC038)</div>
      </div>
    </div>
    <div class="badge-block">
      <img src="data:image/png;base64,{badge_b64}" />
    </div>
  </div>
  <div class="accent-bar">
    <div class="bar-orange"></div>
    <div class="bar-grad"></div>
    <div class="bar-green"></div>
  </div>
</body>
</html>'''

    if not os.path.exists(p_out):
        p_html = os.path.join(ASSETS_DIR, 'header_portrait.html')
        with open(p_html, 'w', encoding='utf-8') as f:
            f.write(create_header_html(2121))
        subprocess.run(['/usr/bin/google-chrome', '--headless=new', f'--screenshot={p_out}', '--window-size=2121,180', '--default-background-color=00000000', p_html], check=True)
        if os.path.exists(p_html):
            os.remove(p_html)

    if not os.path.exists(l_out):
        l_html = os.path.join(ASSETS_DIR, 'header_landscape.html')
        with open(l_html, 'w', encoding='utf-8') as f:
            f.write(create_header_html(3207))
        subprocess.run(['/usr/bin/google-chrome', '--headless=new', f'--screenshot={l_out}', '--window-size=3207,180', '--default-background-color=00000000', l_html], check=True)
        if os.path.exists(l_html):
            os.remove(l_html)

def setup_header_footer(section, is_landscape=False):
    """Build the official institutional header and footer seamlessly without disjointed boxes or tables."""
    width_in = Inches(10.69) if is_landscape else Inches(7.07)
    
    # ---------------- HEADER ----------------
    header = section.header
    header.is_linked_to_previous = False
    
    # Use existing first paragraph or create
    if len(header.paragraphs) > 0:
        p_hdr = header.paragraphs[0]
    else:
        p_hdr = header.add_paragraph()
    p_hdr.text = ""
    p_hdr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_hdr.paragraph_format.space_before = Pt(0)
    p_hdr.paragraph_format.space_after = Pt(0)
    p_hdr.paragraph_format.line_spacing = 1.0
    
    header_banner_png = os.path.join(ASSETS_DIR, "header_banner_landscape.png" if is_landscape else "header_banner_portrait.png")
    if os.path.exists(header_banner_png):
        r_hdr = p_hdr.add_run()
        r_hdr.add_picture(header_banner_png, width=width_in)
        
    # Remove any extra paragraphs or tables from header._element
    for child in list(header._element):
        if child != p_hdr._p:
            header._element.remove(child)

    # ---------------- FOOTER ----------------
    footer = section.footer
    footer.is_linked_to_previous = False
    
    # Paragraph 0: Edge-to-edge dual-tone accent divider line
    if len(footer.paragraphs) > 0:
        p_fbar = footer.paragraphs[0]
    else:
        p_fbar = footer.add_paragraph()
    p_fbar.text = ""
    p_fbar.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fbar.paragraph_format.space_before = Pt(0)
    p_fbar.paragraph_format.space_after = Pt(3)
    p_fbar.paragraph_format.line_spacing = 1.0
    
    footer_bar_png = os.path.join(ASSETS_DIR, "accent_bar_footer.png")
    if os.path.exists(footer_bar_png):
        r_fbar = p_fbar.add_run()
        r_fbar.add_picture(footer_bar_png, width=width_in, height=Pt(2.8))

    # Paragraph 1: Unified typography with right-aligned tab and dynamic page number
    p_txt = footer.add_paragraph()
    p_txt.paragraph_format.space_before = Pt(0)
    p_txt.paragraph_format.space_after = Pt(0)
    p_txt.paragraph_format.line_spacing = 1.0
    p_txt.paragraph_format.tab_stops.add_tab_stop(width_in, WD_TAB_ALIGNMENT.RIGHT)

    # Left: Book title and institution branding
    r_l1 = p_txt.add_run("SMVDU TITAN X")
    r_l1.font.name = "Segoe UI"
    r_l1.font.size = Pt(7.8)
    r_l1.font.color.rgb = COLOR_GREEN
    r_l1.bold = True

    r_l2 = p_txt.add_run("  |  ")
    r_l2.font.name = "Segoe UI"
    r_l2.font.size = Pt(7.8)
    r_l2.font.color.rgb = COLOR_MUTED

    r_l3 = p_txt.add_run("Technical Handbook")
    r_l3.font.name = "Segoe UI"
    r_l3.font.size = Pt(7.8)
    r_l3.font.color.rgb = COLOR_GREEN

    r_l4 = p_txt.add_run("  |")
    r_l4.font.name = "Segoe UI"
    r_l4.font.size = Pt(7.8)
    r_l4.font.color.rgb = COLOR_SAFFRON
    r_l4.bold = True

    # Tab across to right margin
    p_txt.add_run("\t")

    # Right: Saffron slash and dynamic page number
    r_slash = p_txt.add_run("/ ")
    r_slash.font.name = "Segoe UI"
    r_slash.bold = True
    r_slash.font.size = Pt(9.5)
    r_slash.font.color.rgb = COLOR_SAFFRON

    r_pg = p_txt.add_run("Page ")
    r_pg.font.name = "Segoe UI"
    r_pg.font.size = Pt(7.8)
    r_pg.font.color.rgb = COLOR_GREEN
    r_pg.bold = True

    fld = parse_xml(r'<w:fldSimple %s w:instr="PAGE"/>' % nsdecls('w'))
    r_pg._r.append(fld)

    # Remove any extra paragraphs or tables from footer._element
    for child in list(footer._element):
        if child != p_fbar._p and child != p_txt._p:
            footer._element.remove(child)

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
    ensure_header_banners()
    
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
    sec1.top_margin = Inches(1.10)
    sec1.bottom_margin = Inches(0.85)
    sec1.left_margin = Inches(0.60)
    sec1.right_margin = Inches(0.60)
    sec1.header_distance = Inches(0.35)
    sec1.footer_distance = Inches(0.35)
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
            sec_l.top_margin = Inches(1.05)
            sec_l.bottom_margin = Inches(0.75)
            sec_l.left_margin = Inches(0.50)
            sec_l.right_margin = Inches(0.50)
            sec_l.header_distance = Inches(0.35)
            sec_l.footer_distance = Inches(0.35)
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
            sec_p.top_margin = Inches(1.10)
            sec_p.bottom_margin = Inches(0.85)
            sec_p.left_margin = Inches(0.60)
            sec_p.right_margin = Inches(0.60)
            sec_p.header_distance = Inches(0.35)
            sec_p.footer_distance = Inches(0.35)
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
    shutil.copyfile(OUTPUT_DOCX, DOWNLOADS_DOCX)
    file_size = os.path.getsize(DOWNLOADS_DOCX)
    
    # Copy to Release directory
    release_dir = os.path.join(SCRIPT_DIR, "release")
    if os.path.exists(release_dir):
        release_docx = os.path.join(release_dir, "TITAN_X_Technical_Handbook.docx")
        shutil.copyfile(OUTPUT_DOCX, release_docx)
        print(f"--> Copied Word document to release: {release_docx}")

    # Compute SHA-256
    with open(OUTPUT_DOCX, "rb") as f:
        docx_hash = hashlib.sha256(f.read()).hexdigest()

    print(f"--> Successfully delivered Word document to: {DOWNLOADS_DOCX}")
    print(f"    Size: {file_size:,} bytes ({file_size / (1024*1024):.2f} MB)")
    print(f"    SHA-256: {docx_hash}")
    print(f"    Sections: {len(doc.sections)} (Portrait + Dedicated Landscape)")
    print(f"    Paragraphs: {len(doc.paragraphs)}")
    print(f"    Tables: {len(doc.tables)}")

if __name__ == "__main__":
    build_word_document()
