#!/usr/bin/env python3
"""
SMVDU TITAN-X Technical Reference Manual Rebuild & Compilation Script
Synthesizes Reference Patterns from TI TMS320C6454, Wolfspeed XM3, NEORV32, and DV Workflow.
"""

import os
import re
import sys
import time
import json
import shutil
import base64
import hashlib
import subprocess
import urllib.request
import markdown
import websocket

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SECTION_DIR = os.path.join(SCRIPT_DIR, "sections")
FIGURES_DIR = os.path.join(SCRIPT_DIR, "figures")
TOOLS_DIR = os.path.join(SCRIPT_DIR, "tools")
OUTPUT_MD = os.path.join(SCRIPT_DIR, "TITAN_X_Technical_Handbook.md")
OUTPUT_HTML = os.path.join(SCRIPT_DIR, "TITAN_X_Technical_Handbook.html")
OUTPUT_PDF = os.path.join(SCRIPT_DIR, "TITAN_X_Technical_Handbook.pdf")
DOWNLOADS_PDF = "/home/anupam-sarashwat/Downloads/TITAN_X_Technical_Handbook.pdf"

SECTION_FILES = [
    "section_00_title_toc.md",
    "section_01_spec_sheet.md",
    "section_02_chip_architecture.md",
    "section_03_core_pipeline.md",
    "section_05_memory_interconnect.md",
    "section_04_interrupts_boot.md",
    "section_06_integrated_peripherals.md",
    "section_07_standalone_ip.md",
    "section_08_verification_evidence.md",
    "section_09_appendices.md",
]

def build_cad_figures():
    print("--> Generating Semiconductor CAD Vector Figures...")
    gen_script = os.path.join(TOOLS_DIR, "generate_all_figures.py")
    res = subprocess.run([sys.executable, gen_script], capture_output=True, text=True)
    if res.returncode != 0:
        print(f"Error generating CAD figures: {res.stderr}", file=sys.stderr)
        sys.exit(res.returncode)
    print(res.stdout.strip())

    print("--> Running Automated CAD Diagram Linter Gatekeeper...")
    lint_script = os.path.join(TOOLS_DIR, "lint_cad_diagrams.py")
    res_lint = subprocess.run([sys.executable, lint_script], capture_output=True, text=True)
    if res_lint.returncode != 0:
        print("CAD Linter Gatekeeper FAILED:\n" + res_lint.stdout + "\n" + res_lint.stderr, file=sys.stderr)
        sys.exit(res_lint.returncode)
    print(res_lint.stdout.strip())

    # Compile standalone A1 Master Architecture Poster PDF
    poster_script = os.path.join(TOOLS_DIR, "generate_gods_eye_poster.py")
    res_poster = subprocess.run([sys.executable, poster_script], capture_output=True, text=True)
    if res_poster.returncode == 0:
        print("--> Standalone A1 Master Architecture Poster PDF updated.")

def assemble_markdown():
    print("--> Assembling modular sections...")
    sections_content = []
    for sf in SECTION_FILES:
        sp = os.path.join(SECTION_DIR, sf)
        if not os.path.exists(sp):
            print(f"Error: Missing section file: {sp}", file=sys.stderr)
            sys.exit(1)
        with open(sp, "r", encoding="utf-8") as f:
            sections_content.append(f.read().strip())
    
    # Delimit major sections with strict page-breaks
    assembled = "\n\n<div style=\"page-break-after: always;\"></div>\n\n".join(sections_content)
    with open(OUTPUT_MD, "w", encoding="utf-8") as out:
        out.write(assembled + "\n")
    print(f"--> Saved master Markdown: {OUTPUT_MD} ({len(assembled)} chars)")
    return assembled

def process_alerts(md_text):
    def alert_repl(match):
        alert_type = match.group(1).upper()
        body = match.group(2).strip()
        body_clean = re.sub(r'^\s*>\s?', '', body, flags=re.MULTILINE)
        color_map = {
            "NOTE": ("#04562e", "#f0fdf4", "#04562e"),
            "IMPORTANT": ("#fd720d", "#fffbeb", "#b45309"),
            "WARNING": ("#dc2626", "#fef2f2", "#991b1b"),
            "TIP": ("#16a34a", "#f0fdf4", "#166534"),
            "CAUTION": ("#b91c1c", "#fff1f2", "#881337"),
        }
        border, bg, text_col = color_map.get(alert_type, ("#64748b", "#f8fafc", "#334155"))
        return f'<div class="alert" style="border-left: 4px solid {border}; background-color: {bg}; padding: 10px 14px; margin: 12px 0; border-radius: 4px; page-break-inside: avoid;">\n<strong style="color: {text_col}; font-size: 8.5pt;">[{alert_type}]</strong><div style="font-size: 8.5pt; color: #1e293b; margin-top: 4px;">\n\n{body_clean}\n\n</div></div>'

    alert_pattern = re.compile(r'>\s*\[!(NOTE|IMPORTANT|WARNING|TIP|CAUTION)\]\s*\n((?:>.*\n?)+)', re.IGNORECASE)
    return alert_pattern.sub(alert_repl, md_text)

def protect_math(text):
    math_blocks = []
    def save_display(match):
        idx = len(math_blocks)
        math_blocks.append(match.group(0))
        return f"\n\n@@MATH_BLOCK_{idx}@@\n\n"

    def save_inline(match):
        idx = len(math_blocks)
        math_blocks.append(match.group(0))
        return f"@@MATH_INLINE_{idx}@@"

    text = re.sub(r'\$\$(.*?)\$\$', save_display, text, flags=re.DOTALL)
    text = re.sub(r'(?<!\$)\$(?!\$)(.*?)(?<!\$)\$(?!\$)', save_inline, text)
    return text, math_blocks

def restore_math(html, math_blocks):
    for idx, block in enumerate(math_blocks):
        html = html.replace(f"@@MATH_BLOCK_{idx}@@", block)
        html = html.replace(f"@@MATH_INLINE_{idx}@@", block)
    return html

def generate_html(md_text):
    print("--> Converting Markdown to publication-grade HTML...")
    processed_md = process_alerts(md_text)
    protected_md, math_blocks = protect_math(processed_md)
    
    html_body = markdown.markdown(
        protected_md,
        extensions=['tables', 'fenced_code', 'toc']
    )
    html_body = restore_math(html_body, math_blocks)

    css_styles = """
@page {
    size: A4 portrait;
    margin: 28mm 12mm 20mm 12mm;
}
@page landscape-section {
    size: A4 landscape;
    margin: 24mm 10mm 16mm 10mm;
}
.landscape-page {
    page: landscape-section;
    page-break-before: always;
    page-break-after: always;
    width: 100%;
}
.landscape-page .cad-figure {
    page-break-inside: avoid;
    break-inside: avoid;
    margin: 0 auto;
}
.landscape-page .cad-figure img {
    max-width: 100% !important;
    max-height: 114mm !important;
    width: auto !important;
    height: auto !important;
    object-fit: contain;
    margin: 0 auto;
    display: block;
}
.landscape-page .pre-guide {
    font-size: 7.2pt;
    line-height: 1.25;
    margin: 2px 0 4px 0;
    padding: 3px 6px;
}
.landscape-page .cad-caption {
    font-size: 7.8pt;
    margin: 3px 0;
}
.landscape-page .post-guide {
    font-size: 6.8pt;
    line-height: 1.2;
    margin: 3px 0 0 0;
    padding: 3px 6px;
}
body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    font-size: 8.5pt;
    line-height: 1.45;
    color: #1e293b;
    background: #ffffff;
    margin: 0;
    padding: 0;
}
h1 {
    font-size: 15pt;
    font-weight: 700;
    color: #04562e;
    border-bottom: 2.5px solid #fd720d;
    padding-bottom: 4px;
    margin-top: 22pt;
    margin-bottom: 8pt;
    page-break-before: always;
}
h1:first-of-type {
    page-break-before: avoid;
    margin-top: 0;
}
h2 {
    font-size: 11.5pt;
    font-weight: 600;
    color: #04562e;
    border-bottom: 1px solid #d1fae5;
    padding-bottom: 3px;
    margin-top: 13pt;
    margin-bottom: 5pt;
    page-break-after: avoid;
}
h3 {
    font-size: 9.5pt;
    font-weight: 600;
    color: #1e3a29;
    margin-top: 9pt;
    margin-bottom: 3pt;
    page-break-after: avoid;
}
h4 {
    font-size: 8.5pt;
    font-weight: 600;
    color: #475569;
    margin-top: 7pt;
    margin-bottom: 2pt;
    page-break-after: avoid;
}
p, li {
    text-align: justify;
    text-justify: inter-word;
    margin: 3.5pt 0;
}
ul, ol {
    margin: 3.5pt 0;
    padding-left: 18px;
}
table {
    width: 100%;
    border-collapse: collapse;
    margin: 7pt 0;
    font-size: 7.2pt;
    page-break-inside: avoid;
}
th, td {
    padding: 3.5pt 4.5pt;
    border: 1px solid #cbd5e1;
    text-align: left;
    vertical-align: top;
}
th {
    background-color: #04562e;
    color: #ffffff;
    font-weight: 600;
}
tr:nth-child(even) {
    background-color: #f8fafc;
}
pre {
    background-color: #f1f5f9;
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    padding: 5pt 7pt;
    font-family: "JetBrains Mono", "Fira Code", "Courier New", monospace;
    font-size: 7.2pt;
    line-height: 1.32;
    overflow-x: auto;
    page-break-inside: avoid;
    margin: 5pt 0;
}
code {
    font-family: "JetBrains Mono", "Fira Code", "Courier New", monospace;
    font-size: 7.2pt;
    background-color: #f1f5f9;
    padding: 1pt 3pt;
    border-radius: 3px;
    color: #04562e;
}
blockquote {
    border-left: 3.5px solid #fd720d;
    background: #fffcf8;
    margin: 6pt 0;
    padding: 5pt 9pt;
    font-size: 8pt;
    line-height: 1.4;
    color: #334155;
    border-radius: 0 4px 4px 0;
    page-break-inside: avoid;
}
blockquote p {
    margin: 2.5pt 0;
}
blockquote strong {
    color: #04562e;
}
.pre-guide, .post-guide {
    font-size: 7.6pt;
    line-height: 1.35;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    padding: 5pt 8pt;
    margin: 4pt 0;
    border-radius: 3px;
    text-align: left;
}
.pre-guide strong, .post-guide strong {
    color: #04562e;
}
.cad-figure {
    text-align: center;
    margin: 14pt auto;
    padding: 0;
    page-break-inside: avoid;
    background: #ffffff;
}
.cad-figure img {
    max-width: 100% !important;
    height: auto !important;
    display: block;
    margin: 0 auto;
    border: 1px solid #cbd5e1;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
    background: #ffffff;
}
.cad-caption {
    font-size: 7.5pt;
    font-weight: 500;
    color: #334155;
    margin-top: 5pt;
    margin-bottom: 3pt;
    text-align: center;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
}
.cad-caption strong {
    color: #04562e;
}
hr {
    border: 0;
    height: 1px;
    background: #cbd5e1;
    margin: 12pt 0;
}
a {
    color: #04562e;
    text-decoration: none;
}
"""

    full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>SMVDU TITAN-X SoC Technical Handbook</title>
<style>
{css_styles}
</style>
<script>
MathJax = {{
  tex: {{
    inlineMath: [['$', '$'], ['\\\\(', '\\\\)']],
    displayMath: [['$$', '$$'], ['\\\\[', '\\\\]']]
  }},
  svg: {{ fontCache: 'global' }}
}};
</script>
<script src="tex-svg.js"></script>
</head>
<body>
{html_body}
</body>
</html>
"""
    with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
        f.write(full_html)
    print(f"--> Saved compiled HTML: {OUTPUT_HTML} ({len(full_html)} bytes)")

def compile_pdf():
    print("--> Compiling PDF via Headless Google Chrome & Chrome DevTools Protocol (CDP)...")
    
    # Load emblem and badge assets
    assets_dir = os.path.join(SCRIPT_DIR, "assets")
    emblem_path = os.path.join(assets_dir, "smvdu_emblem.png")
    badge_path = os.path.join(assets_dir, "titan_x_ic_badge.png")
    
    with open(emblem_path, "rb") as ef:
        emblem_b64 = base64.b64encode(ef.read()).decode()
    with open(badge_path, "rb") as bf:
        badge_b64 = base64.b64encode(bf.read()).decode()
        
    header_html = f'''
<div style="width: 100%; box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; -webkit-print-color-adjust: exact; margin: 0; padding: 0;">
  <div style="display: flex; align-items: center; justify-content: space-between; height: 56px; padding: 0 12mm;">
    <!-- Left: Emblem & Titles -->
    <div style="display: flex; align-items: center;">
      <img src="data:image/png;base64,{emblem_b64}" style="height: 44px; width: auto; object-fit: contain; margin-right: 10px;" />
      <div style="width: 2px; height: 40px; background-color: #fd720d; margin-right: 10px;"></div>
      <div>
        <div style="font-size: 12.5pt; font-weight: 800; color: #04562e; letter-spacing: 0.2px; line-height: 1.1;">SMVDU TITAN X</div>
        <div style="font-size: 8pt; font-weight: 600; color: #04562e; line-height: 1.2;">5-Core &bull; 64-bit Microprocessor</div>
        <div style="font-size: 8pt; font-weight: 500; color: #04562e; line-height: 1.2;">Technical Handbook</div>
      </div>
    </div>

    <!-- Center/Right: Vertical bar, Institution & Team -->
    <div style="display: flex; align-items: center; margin-left: auto; margin-right: 14px;">
      <div style="width: 2px; height: 40px; background-color: #fd720d; margin-right: 10px;"></div>
      <div style="display: flex; flex-direction: column; justify-content: center;">
        <div style="font-size: 7.2pt; font-weight: 600; color: #04562e; line-height: 1.2;">School of Electronics & Communication</div>
        <div style="font-size: 6.8pt; font-weight: 500; color: #04562e; line-height: 1.2;">Shri Mata Vaishno Devi University, Katra</div>
        <div style="height: 1.5px; background-color: #fd720d; margin: 2px 0 2px 0; width: 100%;"></div>
        <div style="font-size: 6.5pt; color: #04562e; line-height: 1.2;">
          <strong style="color: #04562e;">Team:</strong> Anupam Sarashwat (23BEC014) |
        </div>
        <div style="font-size: 6.5pt; color: #04562e; line-height: 1.2;">
          Harsh Mishra (23BEC027) | Om Kumar (23BEC038)
        </div>
      </div>
    </div>

    <!-- Far Right: IC Badge -->
    <div style="display: flex; align-items: center;">
      <img src="data:image/png;base64,{badge_b64}" style="height: 46px; width: auto; object-fit: contain;" />
    </div>
  </div>

  <!-- Bottom Accent Divider Bar (Edge-to-Edge) -->
  <div style="display: flex; height: 3.5px; width: 100%; margin-top: 4px;">
    <div style="width: 14%; background-color: #fd720d;"></div>
    <div style="width: 7px; background: linear-gradient(135deg, #fd720d 50%, #04562e 50%);"></div>
    <div style="flex: 1; background-color: #04562e;"></div>
  </div>
</div>
'''

    footer_html = '''
<div style="width: 100%; box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; -webkit-print-color-adjust: exact; margin: 0; padding: 0;">
  <!-- Top Accent Divider Bar (Edge-to-Edge) -->
  <div style="display: flex; height: 3.5px; width: 100%; margin-bottom: 6px;">
    <div style="width: 14%; background-color: #fd720d;"></div>
    <div style="width: 7px; background: linear-gradient(135deg, #fd720d 50%, #04562e 50%);"></div>
    <div style="flex: 1; background-color: #04562e;"></div>
    <div style="width: 7px; background: linear-gradient(135deg, #04562e 50%, #fd720d 50%);"></div>
    <div style="width: 14%; background-color: #fd720d;"></div>
  </div>

  <div style="display: flex; justify-content: space-between; align-items: center; font-size: 7.8pt; padding: 0 12mm;">
    <div style="display: flex; align-items: center;">
      <span style="font-weight: 600; color: #04562e; letter-spacing: 0.2px;">SMVDU TITAN X</span>
      <span style="margin: 0 5px; color: #64748b;">|</span>
      <span style="font-weight: 500; color: #04562e;">Technical Handbook</span>
      <span style="margin: 0 8px; font-weight: 800; color: #fd720d;">|</span>
    </div>

    <div style="display: flex; align-items: center;">
      <span style="font-weight: 800; font-size: 10pt; color: #fd720d; margin-right: 4px; line-height: 1;">/</span>
      <span style="font-weight: 600; color: #04562e;">Page <span class="pageNumber"></span></span>
    </div>
  </div>
</div>
'''
    abs_html_uri = f"file://{os.path.abspath(OUTPUT_HTML)}"
    proc = subprocess.Popen([
        "/usr/bin/google-chrome",
        "--headless=new",
        "--remote-debugging-port=9222",
        "--remote-allow-origins=*",
        "--no-sandbox",
        "--disable-gpu",
        "--allow-file-access-from-files",
        "about:blank"
    ])
    pdf_data = None
    targets = None
    for _ in range(20):
        time.sleep(0.5)
        try:
            targets = json.loads(urllib.request.urlopen("http://127.0.0.1:9222/json").read().decode())
            if targets:
                break
        except Exception:
            pass

    if not targets:
        proc.terminate()
        raise RuntimeError("Failed to connect to Chrome CDP JSON endpoint!")

    try:
        page_targets = [t for t in targets if t.get("type") == "page"]
        if not page_targets:
            raise RuntimeError("No Chrome page target found!")
        ws_url = page_targets[0]["webSocketDebuggerUrl"]
        ws = websocket.create_connection(ws_url, timeout=120)
        
        ws.send(json.dumps({"id": 1, "method": "Page.enable"}))
        ws.send(json.dumps({"id": 2, "method": "Page.navigate", "params": {"url": abs_html_uri}}))
        
        # Wait for Page.loadEventFired to ensure full document and all SVGs are loaded
        t_nav_start = time.time()
        while time.time() - t_nav_start < 60:
            raw_msg = ws.recv()
            msg = json.loads(raw_msg)
            if msg.get("method") == "Page.loadEventFired":
                break
        
        # Settle MathJax and SVG layout
        time.sleep(4.0)
        
        ws.send(json.dumps({
            "id": 3,
            "method": "Page.printToPDF",
            "params": {
                "displayHeaderFooter": True,
                "headerTemplate": header_html,
                "footerTemplate": footer_html,
                "printBackground": True,
                "marginTop": 1.1,
                "marginBottom": 0.8,
                "marginLeft": 0.45,
                "marginRight": 0.45,
                "paperWidth": 8.27,
                "paperHeight": 11.69
            }
        }))
        
        while True:
            raw_msg = ws.recv()
            msg = json.loads(raw_msg)
            if msg.get("id") == 3:
                if "error" in msg:
                    raise RuntimeError(f"CDP printToPDF failed: {msg['error']}")
                pdf_data = base64.b64decode(msg["result"]["data"])
                break
                
        ws.close()
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
            
    if not pdf_data:
        raise RuntimeError("Failed to capture PDF output from Chrome CDP!")
        
    with open(OUTPUT_PDF, "wb") as f:
        f.write(pdf_data)

    pdf_size = os.path.getsize(OUTPUT_PDF)
    with open(OUTPUT_PDF, "rb") as f:
        pdf_sha = hashlib.sha256(f.read()).hexdigest()
    print(f"--> Successfully generated PDF: {OUTPUT_PDF}")
    print(f"    Size: {pdf_size:,} bytes")
    print(f"    SHA256: {pdf_sha}")

    shutil.copy2(OUTPUT_PDF, DOWNLOADS_PDF)
    print(f"--> Delivered PDF to Downloads: {DOWNLOADS_PDF}")

if __name__ == "__main__":
    build_cad_figures()
    assembled_md = assemble_markdown()
    generate_html(assembled_md)
    compile_pdf()
    print("--> Rebuild & Compilation Complete!")
