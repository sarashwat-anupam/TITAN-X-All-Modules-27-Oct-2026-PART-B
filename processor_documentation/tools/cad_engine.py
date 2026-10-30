#!/usr/bin/env python3
"""
CAD Vector Engine Core Primitives for Texas Instruments TMS320C6454-style
Schematic and Microarchitectural Drafting.
"""

import os

class CadCanvas:
    def __init__(self, width, height, title=""):
        self.width = width
        self.height = height
        self.title = title
        self.elements = []
        self.defs = []
        self._init_defs()

    def _init_defs(self):
        self.defs.append("""
    <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#000000" />
    </marker>
    <marker id="arrow-rev" viewBox="0 0 10 10" refX="2" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 8 1.5 L 0 5 L 8 8.5 z" fill="#000000" />
    </marker>
    <marker id="dot" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="4" markerHeight="4">
      <circle cx="5" cy="5" r="4" fill="#000000" />
    </marker>
""")

    def rect(self, x, y, w, h, fill="#ffffff", stroke="#000000", stroke_width=1.2, stroke_dash=None, rx=0, ry=0):
        dash_attr = f' stroke-dasharray="{stroke_dash}"' if stroke_dash else ""
        rx_attr = f' rx="{rx}" ry="{ry}"' if rx > 0 else ""
        self.elements.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"{dash_attr}{rx_attr} />'
        )

    def text(self, x, y, text_str, font_size=8.5, font_weight="normal", font_family="Arial, Helvetica, sans-serif",
             text_anchor="middle", dominant_baseline="middle", fill="#000000", font_style="normal"):
        escaped = (str(text_str).replace("&", "&amp;")
                                .replace("<", "&lt;")
                                .replace(">", "&gt;")
                                .replace('"', "&quot;"))
        self.elements.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="{font_family}" font-size="{font_size}pt" font-weight="{font_weight}" '
            f'font-style="{font_style}" text-anchor="{text_anchor}" dominant-baseline="{dominant_baseline}" fill="{fill}">{escaped}</text>'
        )

    def line(self, x1, y1, x2, y2, stroke="#000000", stroke_width=1.2, stroke_dash=None, marker_end=None, marker_start=None):
        dash_attr = f' stroke-dasharray="{stroke_dash}"' if stroke_dash else ""
        me_attr = f' marker-end="url(#{marker_end})"' if marker_end else ""
        ms_attr = f' marker-start="url(#{marker_start})"' if marker_start else ""
        self.elements.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{stroke_width}"{dash_attr}{me_attr}{ms_attr} />'
        )

    def polyline(self, points, stroke="#000000", stroke_width=1.2, fill="none", stroke_dash=None, marker_end=None, marker_start=None):
        pts_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
        dash_attr = f' stroke-dasharray="{stroke_dash}"' if stroke_dash else ""
        me_attr = f' marker-end="url(#{marker_end})"' if marker_end else ""
        ms_attr = f' marker-start="url(#{marker_start})"' if marker_start else ""
        self.elements.append(
            f'<polyline points="{pts_str}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"{dash_attr}{me_attr}{ms_attr} />'
        )

    def polygon(self, points, fill="#ffffff", stroke="#000000", stroke_width=1.2):
        pts_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
        self.elements.append(
            f'<polygon points="{pts_str}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}" />'
        )

    def image(self, x, y, w, h, href):
        self.elements.append(
            f'<image x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" href="{href}" />'
        )

    def raw_svg(self, svg_str):
        self.elements.append(svg_str)

    # ---------------- Higher-Level CAD Components ----------------

    def draw_chip_frame(self, x, y, w, h, chip_label="TITAN-X SoC", sublabel="64-Bit RISC-V Multi-Core Processor"):
        self.rect(x, y, w, h, fill="#ffffff", stroke="#000000", stroke_width=2.0)
        self.text(x + w - 14, y + 15, chip_label, font_size=10.0, font_weight="bold", text_anchor="end")
        if sublabel:
            self.text(x + w - 14, y + 27, sublabel, font_size=6.8, font_weight="normal", text_anchor="end", fill="#334155")

    def draw_subsystem_boundary(self, x, y, w, h, label="", note_ref=""):
        self.rect(x, y, w, h, fill="#fcfcfc", stroke="#000000", stroke_width=1.2, stroke_dash="6,4")
        if label:
            title_text = f"{label} [{note_ref}]" if note_ref else label
            self.text(x + 10, y + 14, title_text, font_size=8.0, font_weight="bold", text_anchor="start")

    def draw_block(self, x, y, w, h, title, subtitle="", note_ref="", fill="#ffffff", stroke_width=1.2, font_size=8.0):
        self.rect(x, y, w, h, fill=fill, stroke="#000000", stroke_width=stroke_width)
        lines = [line.strip() for line in title.split("\n") if line.strip()]
        if subtitle:
            lines.extend([line.strip() for line in subtitle.split("\n") if line.strip()])
        
        total_lines = len(lines)
        line_spacing = 10.5 if total_lines >= 4 else 12.0
        start_y = y + (h - (total_lines - 1) * line_spacing) / 2
        for i, line_str in enumerate(lines):
            weight = "bold" if i == 0 else "normal"
            fsize = font_size if i == 0 else (font_size - 1.2)
            color = "#000000" if i == 0 else "#334155"
            self.text(x + w/2, start_y + i * line_spacing, line_str, font_size=fsize, font_weight=weight, fill=color)

        if note_ref:
            self.text(x + w - 6, y + 10, f"({note_ref})", font_size=6.5, font_weight="bold", text_anchor="end")

    def draw_container_box(self, x, y, w, h, title, subtitle="", header_h=58, fill="#ffffff", font_size=7.5):
        """
        Container block that places title and subtitle at the top header area
        leaving the remaining space open for child sub-blocks.
        """
        self.rect(x, y, w, h, fill=fill, stroke="#000000", stroke_width=1.2)
        # Header banner divider
        self.line(x, y + header_h, x + w, y + header_h, stroke="#000000", stroke_width=1.0)
        
        # Title
        self.text(x + w/2, y + 12, title, font_size=font_size, font_weight="bold")
        
        # Subtitle lines
        if subtitle:
            sub_lines = [l.strip() for l in subtitle.split("\n") if l.strip()]
            line_spacing = 8.5 if len(sub_lines) >= 4 else 9.5
            start_sy = y + 22
            for idx, s_line in enumerate(sub_lines):
                self.text(x + w/2, start_sy + idx * line_spacing, s_line, font_size=6.2, fill="#334155")

    def draw_trapezoid_mux(self, x, y, w, h, orientation="horizontal", label="MUX", font_size=7.5):
        if orientation == "horizontal":
            pts = [(x, y), (x + w, y + h * 0.22), (x + w, y + h * 0.78), (x, y + h)]
        elif orientation == "vertical":
            pts = [(x, y), (x + w, y), (x + w * 0.78, y + h), (x + w * 0.22, y + h)]
        elif orientation == "horizontal_rev":
            pts = [(x, y + h * 0.22), (x + w, y), (x + w, y + h), (x, y + h * 0.78)]
        else: # vertical_rev
            pts = [(x + w * 0.22, y), (x + w * 0.78, y), (x + w, y + h), (x, y + h)]
            
        self.polygon(pts, fill="#ffffff", stroke="#000000", stroke_width=1.2)
        self.text(x + w/2, y + h/2, label, font_size=font_size, font_weight="bold")

    def draw_bus_backbone(self, x, y, w, h, title="", orientation="vertical"):
        self.rect(x, y, w, h, fill="#f8fafc", stroke="#000000", stroke_width=1.6)
        self.rect(x + 2, y + 2, w - 4, h - 4, fill="none", stroke="#000000", stroke_width=0.8)
        
        if title:
            if orientation == "vertical":
                words = [w.strip() for w in title.split("\n") if w.strip()]
                spacing = 13.0
                sy = y + (h - (len(words) - 1) * spacing) / 2
                for i, w_str in enumerate(words):
                    self.text(x + w/2, sy + i * spacing, w_str, font_size=7.2, font_weight="bold", text_anchor="middle")
            else:
                self.text(x + w/2, y + h/2, title, font_size=8.0, font_weight="bold")

    def draw_terminal_block(self, x, y, w, h, title, subtitle="", direction="in", font_size=6.8):
        """
        Terminal station block for external or cross-subsystem input/output signals.
        Renders a standardized CAD terminal station ensuring signals never start or
        terminate in empty space.
        """
        fill = "#f8fafc"
        self.rect(x, y, w, h, fill=fill, stroke="#000000", stroke_width=1.2)
        if direction == "in":
            # Chevron notch pointing right on right edge
            self.polyline([(x + w, y + h*0.25), (x + w - 4, y + h*0.5), (x + w, y + h*0.75)], stroke="#000000", stroke_width=1.0)
        elif direction == "out":
            # Chevron notch pointing right on left edge
            self.polyline([(x, y + h*0.25), (x + 4, y + h*0.5), (x, y + h*0.75)], stroke="#000000", stroke_width=1.0)
            
        lines = [l.strip() for l in title.split("\n") if l.strip()]
        if subtitle:
            lines.extend([l.strip() for l in subtitle.split("\n") if l.strip()])
        total = len(lines)
        spacing = 9.2 if total >= 3 else 11.0
        start_y = y + (h - (total - 1) * spacing) / 2
        for idx, l_str in enumerate(lines):
            weight = "bold" if idx == 0 else "normal"
            fsize = font_size if idx == 0 else max(6.0, font_size - 0.8)
            col = "#000000" if idx == 0 else "#334155"
            self.text(x + w/2, start_y + idx * spacing, l_str, font_size=fsize, font_weight=weight, fill=col)

    def draw_manhattan_bus(self, points, stroke_width=1.2, arrow="end", label="", bus_width="", 
                           slash=False, slash_idx=0, slash_offset=None, label_offset=None,
                           custom_slash_pos=None, custom_label_pos=None):
        m_start = "arrow-rev" if arrow in ("start", "both") else None
        m_end = "arrow" if arrow in ("end", "both") else None
        self.polyline(points, stroke="#000000", stroke_width=stroke_width, fill="none",
                      marker_start=m_start, marker_end=m_end)

        # Disjoint offsets when both slash and label exist
        if slash_offset is None:
            slash_offset = 0.35 if (slash and label) else 0.5
        if label_offset is None:
            label_offset = 0.65 if (slash and label) else 0.5

        if slash and (custom_slash_pos or (len(points) >= 2 and slash_idx < len(points) - 1)):
            if custom_slash_pos:
                mx, my = custom_slash_pos
                is_horiz = True
            else:
                p1 = points[slash_idx]
                p2 = points[slash_idx + 1]
                mx = p1[0] + (p2[0] - p1[0]) * slash_offset
                my = p1[1] + (p2[1] - p1[1]) * slash_offset
                is_horiz = abs(p1[1] - p2[1]) < 2
            
            # White halo behind slash line
            self.rect(mx - 4, my - 5, 8, 10, fill="#ffffff", stroke="none")
            self.line(mx - 3.5, my + 4.5, mx + 3.5, my - 4.5, stroke="#000000", stroke_width=1.2)
            lbl = f"/{bus_width}" if bus_width and not bus_width.startswith("/") else bus_width
            lbl_w = max(10, len(lbl) * 5.5 + 4)
            if is_horiz:
                self.rect(mx - lbl_w/2, my - 13, lbl_w, 9, fill="#ffffff", stroke="none")
                self.text(mx, my - 8, lbl, font_size=6.8, font_weight="bold")
            else:
                self.rect(mx + 6, my - 5, lbl_w, 10, fill="#ffffff", stroke="none")
                self.text(mx + 8, my, lbl, font_size=6.8, font_weight="bold", text_anchor="start")

        if label and (custom_label_pos or (len(points) >= 2 and slash_idx < len(points) - 1)):
            if custom_label_pos:
                lx, ly = custom_label_pos
                is_horiz = True
            else:
                p1 = points[slash_idx]
                p2 = points[slash_idx + 1]
                lx = p1[0] + (p2[0] - p1[0]) * label_offset
                ly = p1[1] + (p2[1] - p1[1]) * label_offset
                is_horiz = abs(p1[1] - p2[1]) < 2
            lbl_w = max(12, len(label) * 5.2 + 6)
            if is_horiz:
                # If both slash and label exist on horizontal line, put label BELOW the line to guarantee zero collision!
                if slash:
                    self.rect(lx - lbl_w/2, ly + 2, lbl_w, 10, fill="#ffffff", stroke="none")
                    self.text(lx, ly + 9, label, font_size=6.8, font_weight="normal")
                else:
                    self.rect(lx - lbl_w/2, ly - 11, lbl_w, 9, fill="#ffffff", stroke="none")
                    self.text(lx, ly - 6, label, font_size=6.8, font_weight="normal")
            else:
                self.rect(lx + 4, ly - 5, lbl_w, 10, fill="#ffffff", stroke="none")
                self.text(lx + 6, ly, label, font_size=6.8, font_weight="normal", text_anchor="start")

    def draw_subdivided_regfile(self, x, y, w, h, bank_a_name, bank_b_name, regs_a, regs_b):
        self.rect(x, y, w, h, fill="#ffffff", stroke="#000000", stroke_width=1.5)
        mid_y = y + h / 2
        self.line(x, mid_y, x + w, mid_y, stroke="#000000", stroke_width=1.2)
        
        # Bank A
        lines_a = [l.strip() for l in regs_a.split("\n") if l.strip()]
        total_a = 1 + len(lines_a)
        spacing_a = 9.5 if total_a > 2 else 11.0
        start_a = y + (h/2 - (total_a - 1) * spacing_a) / 2
        self.text(x + w/2, start_a, bank_a_name, font_size=7.2, font_weight="bold")
        for idx, line in enumerate(lines_a):
            self.text(x + w/2, start_a + (idx + 1) * spacing_a, line, font_size=6.5, fill="#334155")
        
        # Bank B
        lines_b = [l.strip() for l in regs_b.split("\n") if l.strip()]
        total_b = 1 + len(lines_b)
        spacing_b = 9.5 if total_b > 2 else 11.0
        start_b = mid_y + (h/2 - (total_b - 1) * spacing_b) / 2
        self.text(x + w/2, start_b, bank_b_name, font_size=7.2, font_weight="bold")
        for idx, line in enumerate(lines_b):
            self.text(x + w/2, start_b + (idx + 1) * spacing_b, line, font_size=6.5, fill="#334155")

    def draw_pin_stub(self, x, y, length=20, direction="left", label="", bus_width=""):
        if direction == "left":
            self.line(x, y, x - length, y, stroke="#000000", stroke_width=1.2, marker_start="arrow-rev")
            if label:
                self.text(x - length - 4, y, label, font_size=7.2, text_anchor="end")
            if bus_width:
                self.line(x - length/2 - 3, y + 4, x - length/2 + 3, y - 4, stroke="#000000", stroke_width=1.0)
                self.text(x - length/2, y - 6, f"/{bus_width}", font_size=6.5)
        elif direction == "right":
            self.line(x, y, x + length, y, stroke="#000000", stroke_width=1.2, marker_end="arrow")
            if label:
                self.text(x + length + 4, y, label, font_size=7.2, text_anchor="start")
            if bus_width:
                self.line(x + length/2 - 3, y + 4, x + length/2 + 3, y - 4, stroke="#000000", stroke_width=1.0)
                self.text(x + length/2, y - 6, f"/{bus_width}", font_size=6.5)

    def draw_footnotes(self, x, y, notes):
        curr_y = y
        for letter, note in notes:
            note_str = f"{letter}. {note}"
            self.text(x, curr_y, note_str, font_size=7.0, font_weight="normal", text_anchor="start", fill="#1e293b")
            curr_y += 12.5

    def to_svg(self):
        defs_str = "\n".join(self.defs)
        elements_str = "\n  ".join(self.elements)
        return f"""<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" width="{self.width}" height="{self.height}">
  <defs>
{defs_str}
  </defs>
  <!-- Background -->
  <rect x="0" y="0" width="{self.width}" height="{self.height}" fill="#ffffff" />
  
  <!-- CAD Diagram Content -->
  {elements_str}
</svg>
"""

    def save(self, filepath):
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(self.to_svg())
        print(f"  [CAD-SVG] Generated {os.path.basename(filepath)} ({self.width}x{self.height} px)")
        return filepath
