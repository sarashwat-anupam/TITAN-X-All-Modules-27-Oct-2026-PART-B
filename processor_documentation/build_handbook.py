#!/usr/bin/env python3
"""
SMVDU TITAN-X Technical Reference Manual Rebuild & Compilation Script
Synthesizes Reference Patterns from TI TMS320C6454, Wolfspeed XM3, NEORV32, and DV Workflow.
"""

import os
import re
import sys
import shutil
import hashlib
import subprocess
import markdown

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SECTION_DIR = os.path.join(SCRIPT_DIR, "sections")
OUTPUT_MD = os.path.join(SCRIPT_DIR, "TITAN_X_Technical_Handbook.md")
OUTPUT_HTML = os.path.join(SCRIPT_DIR, "TITAN_X_Technical_Handbook.html")
OUTPUT_PDF = os.path.join(SCRIPT_DIR, "TITAN_X_Technical_Handbook.pdf")
DOWNLOADS_PDF = "/home/anupam-sarashwat/Downloads/TITAN_X_Technical_Handbook.pdf"

SECTION_FILES = [
    "section_00_title_toc.md",
    "section_01_spec_sheet.md",
    "section_02_chip_architecture.md",
    "section_03_core_pipeline.md",
    "section_04_interrupts_boot.md",
    "section_05_memory_interconnect.md",
    "section_06_integrated_peripherals.md",
    "section_07_standalone_ip.md",
    "section_08_verification_evidence.md",
    "section_09_appendices.md",
]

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
            "NOTE": ("#0284c7", "#f0f9ff", "#0369a1"),
            "IMPORTANT": ("#d97706", "#fffbeb", "#92400e"),
            "WARNING": ("#dc2626", "#fef2f2", "#991b1b"),
            "TIP": ("#16a34a", "#f0fdf4", "#166534"),
            "CAUTION": ("#b91c1c", "#fff1f2", "#881337"),
        }
        border, bg, text_col = color_map.get(alert_type, ("#64748b", "#f8fafc", "#334155"))
        return f'<div class="alert" style="border-left: 4px solid {border}; background-color: {bg}; padding: 10px 14px; margin: 12px 0; border-radius: 4px; page-break-inside: avoid;">\n<strong style="color: {text_col}; font-size: 8.5pt;">[{alert_type}]</strong><div style="font-size: 8.5pt; color: #1e293b; margin-top: 4px;">\n\n{body_clean}\n\n</div></div>'

    alert_pattern = re.compile(r'>\s*\[!(NOTE|IMPORTANT|WARNING|TIP|CAUTION)\]\s*\n((?:>.*\n?)+)', re.IGNORECASE)
    return alert_pattern.sub(alert_repl, md_text)

def generate_html(md_text):
    print("--> Converting Markdown to publication-grade HTML...")
    processed_md = process_alerts(md_text)
    
    # Process mermaid blocks to prevent markdown parser from destroying them
    mermaid_blocks = []
    def save_mermaid(match):
        idx = len(mermaid_blocks)
        mermaid_blocks.append(match.group(1))
        return f"<!--MERMAID_BLOCK_{idx}-->"
    
    md_no_mermaid = re.sub(r'```mermaid\n(.*?)```', save_mermaid, processed_md, flags=re.DOTALL)
    
    html_body = markdown.markdown(
        md_no_mermaid,
        extensions=['tables', 'fenced_code', 'toc']
    )
    
    # Restore mermaid blocks as <pre class="mermaid">
    for idx, code in enumerate(mermaid_blocks):
        clean_code = code.strip()
        html_body = html_body.replace(f"<!--MERMAID_BLOCK_{idx}-->", f'<pre class="mermaid">\n{clean_code}\n</pre>')

    css_styles = """
@page {
    size: A4 portrait;
    margin: 18mm 14mm 18mm 14mm;
    @bottom-center {
        content: "Page " counter(page);
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        font-size: 8pt;
        color: #64748b;
    }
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
    color: #0f172a;
    border-bottom: 2px solid #0284c7;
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
    color: #0369a1;
    border-bottom: 1px solid #e2e8f0;
    padding-bottom: 3px;
    margin-top: 13pt;
    margin-bottom: 5pt;
    page-break-after: avoid;
}
h3 {
    font-size: 9.5pt;
    font-weight: 600;
    color: #334155;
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
    background-color: #0f172a;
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
    color: #0369a1;
}
.mermaid {
    text-align: center;
    margin: 10pt 0;
    page-break-inside: avoid;
    background: #ffffff;
}
.mermaid svg {
    max-width: 95% !important;
    height: auto !important;
}
hr {
    border: 0;
    height: 1px;
    background: #cbd5e1;
    margin: 12pt 0;
}
a {
    color: #0284c7;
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
<script src="mermaid.min.js"></script>
<script>
    document.addEventListener("DOMContentLoaded", function() {{
        mermaid.initialize({{
            startOnLoad: true,
            theme: "default",
            flowchart: {{ useMaxWidth: true, htmlLabels: true }},
            sequence: {{ useMaxWidth: true }}
        }});
    }});
</script>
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
    print("--> Compiling PDF via Headless Google Chrome...")
    abs_html_uri = f"file://{os.path.abspath(OUTPUT_HTML)}"
    chrome_cmd = [
        "/usr/bin/google-chrome",
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--allow-file-access-from-files",
        "--run-all-compositor-stages-before-draw",
        "--no-pdf-header-footer",
        "--virtual-time-budget=10000",
        f"--print-to-pdf={os.path.abspath(OUTPUT_PDF)}",
        abs_html_uri
    ]
    res = subprocess.run(chrome_cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"Error compiling PDF: {res.stderr}", file=sys.stderr)
        sys.exit(res.returncode)

    if not os.path.exists(OUTPUT_PDF):
        print("Error: Output PDF was not generated!", file=sys.stderr)
        sys.exit(1)

    pdf_size = os.path.getsize(OUTPUT_PDF)
    with open(OUTPUT_PDF, "rb") as f:
        pdf_sha = hashlib.sha256(f.read()).hexdigest()
    print(f"--> Successfully generated PDF: {OUTPUT_PDF}")
    print(f"    Size: {pdf_size:,} bytes")
    print(f"    SHA256: {pdf_sha}")

    shutil.copy2(OUTPUT_PDF, DOWNLOADS_PDF)
    print(f"--> Delivered PDF to Downloads: {DOWNLOADS_PDF}")

if __name__ == "__main__":
    assembled_md = assemble_markdown()
    generate_html(assembled_md)
    compile_pdf()
    print("--> Rebuild & Compilation Complete!")
