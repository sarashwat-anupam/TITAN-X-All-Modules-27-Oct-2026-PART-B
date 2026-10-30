# SMVDU TITAN-X Technical Handbook — Documentation Style Guide & Design System

> **Classification**: Formal Engineering Design System & Authoring Manual
> **Target Media**: Publication-Grade PDF (via Headless Chrome), HTML5, and GFM Markdown

---

## 1. Page Geometry & Layout Grid

- **Page Size**: International Standard A4 Portrait ($210\text{ mm} \times 297\text{ mm}$).
- **Page Margins**:
  - Top Margin: $18\text{ mm}$
  - Bottom Margin: $18\text{ mm}$
  - Left Margin: $14\text{ mm}$
  - Right Margin: $14\text{ mm}$
- **Running Headers & Footers**:
  - Running Header: Top-aligned, subtle hairline rule (`#e2e8f0`), title left-aligned, chapter right-aligned ($7.5\text{pt}$).
  - Running Footer: Center-aligned, format `"Page " counter(page)`, font-family sans-serif, color `#64748b` ($8\text{pt}$).

---

## 2. Typography Hierarchy

| Level | Tag | Font Size | Weight | Line Height | Color | Spacing Before / After | Page Break Rule |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Document Title** | Title | $22\text{pt}$ | 800 | 1.20 | `#0f172a` | $0\text{pt} / 12\text{pt}$ | First page only |
| **Chapter Heading** | `<h1>` | $15\text{pt}$ | 700 | 1.25 | `#0f172a` | $22\text{pt} / 8\text{pt}$ | `page-break-before: always;` (border-bottom: 2px solid `#0284c7`) |
| **Section Heading** | `<h2>` | $11.5\text{pt}$ | 600 | 1.30 | `#0369a1` | $13\text{pt} / 5\text{pt}$ | `page-break-after: avoid;` (border-bottom: 1px solid `#e2e8f0`) |
| **Subsection Heading**| `<h3>` | $9.5\text{pt}$ | 600 | 1.35 | `#334155` | $9\text{pt} / 3\text{pt}$ | `page-break-after: avoid;` |
| **Sub-sub Heading** | `<h4>` | $8.5\text{pt}$ | 600 | 1.35 | `#475569` | $7\text{pt} / 2\text{pt}$ | `page-break-after: avoid;` |
| **Body Paragraph** | `<p>` | $8.5\text{pt}$ | 400 | 1.45 | `#1e293b` | $3.5\text{pt} / 3.5\text{pt}$ | Justified text (`text-justify: inter-word`) |
| **Code / Verilog** | `<code>` | $7.2\text{pt}$ | 500 | 1.32 | `#0369a1` | Inline padding $1\text{pt} \times 3\text{pt}$ | Background `#f1f5f9`, JetBrains Mono |
| **Code Block** | `<pre>` | $7.2\text{pt}$ | 400 | 1.32 | `#0f172a` | $5\text{pt} / 5\text{pt}$ | `page-break-inside: avoid;`, border `#cbd5e1` |

---

## 3. Table Formatting Standards

- **Width**: 100% full-width across column span.
- **Border Collapse**: `collapse`, border 1px solid `#cbd5e1`.
- **Header (`<th>`)**:
  - Background Color: `#0f172a` (Deep Slate Navy).
  - Text Color: `#ffffff` (Pure White).
  - Font Size: $7.2\text{pt}$, Weight: 600.
  - Padding: $3.5\text{pt}$ vertical, $4.5\text{pt}$ horizontal.
- **Rows (`<td>`)**:
  - Text Color: `#1e293b`.
  - Font Size: $7.2\text{pt}$, Weight: 400.
  - Padding: $3.5\text{pt}$ vertical, $4.5\text{pt}$ horizontal.
  - Alternating Shading: Even rows `#f8fafc`, odd rows `#ffffff`.
- **Page Break Rule**: `page-break-inside: avoid;`.

---

## 4. Figure & Schematic Presentation Standards

Every architectural figure must be embedded within a structured container:
```html
<div class="cad-figure">
  <p class="pre-figure-objective"><strong>Figure Learning Objective:</strong> [State what the reader should learn from this schematic].</p>
  <img src="figures/fig_XX_YY.svg" alt="[Descriptive Figure Alt Text]">
  <div class="cad-caption"><strong>Figure X-Y.</strong> [Formal Figure Caption Title]</div>
  <p class="post-figure-guide"><strong>How to Read This Diagram:</strong> [Explain blocks, inputs on left, outputs on right, bus widths, and control lines].</p>
</div>
```

### CAD Vector Engine Rules (`cad_engine.py`)
1. **Monochrome Drafting**: Pure `#000000` strokes for functional elements, `#666666` for secondary labels, `#ffffff` fill.
2. **Manhattan Routing**: Strictly 90° orthogonal wire routes. No diagonal or curved splines.
3. **Decoupled Bit Slashes**: `/W` bit slashes rendered **ABOVE** horizontal wires with white halo padding; signal labels rendered **BELOW** wires.
4. **Header Clearance**: Minimum 35px safety margin between container/subsystem boundary headers and internal blocks.
5. **Terminal Stations**: External and inter-subsystem lines must terminate at explicit `draw_terminal_block` stations.

---

## 5. GitHub-Style Alert Semantics

Use standardized alert callout blocks to highlight critical microarchitectural invariants:

| Alert Type | Border Color | Background Color | Header Color | Semantic Purpose |
| :--- | :--- | :--- | :--- | :--- |
| **`[!NOTE]`** | `#0284c7` (Sky Blue) | `#f0f9ff` | `#0369a1` | Implementation detail, background context, or architectural note |
| **`[!IMPORTANT]`** | `#d97706` (Amber) | `#fffbeb` | `#92400e` | Critical hardware requirement, handshake rule, or timing constraint |
| **`[!WARNING]`** | `#dc2626` (Red) | `#fef2f2` | `#991b1b` | Architectural trap, pipeline stall penalty, or CDC hazard condition |
| **`[!TIP]`** | `#16a34a` (Green) | `#f0fdf4` | `#166534` | Verification technique, performance optimization, or synthesis guideline |
| **`[!CAUTION]`** | `#b91c1c` (Crimson) | `#fff1f2` | `#881337` | High-risk design action, hardware damage risk, or memory corruption hazard |

---

## 6. Mandatory 5-Part Beginner-to-Expert Authoring Template

Every major heading, subsystem, datapath, and FSM section must adhere to this five-step structure:

```markdown
### X.Y [Subsystem / Concept Name]

> **In one sentence:** [A plain-language summary of what the hardware block is.]
> **Why it matters:** [The technical problem it solves and what would fail without it.]
> **How it works:** [A step-by-step sequential breakdown of operations, handshakes, and data movement.]
> **Inside the hardware:** [The exact RTL modules, registers, signals, widths, state machines, and mathematical equations.]
> **Evidence:** [The specific RTL source file, line numbers, testbench, VCD waveform, and pass/fail metric.]
```

---

## 7. The 8 Strict Evidence Classification Tags

Every technical specification, timing latency, frequency, or hardware claim must be explicitly tagged:

- `[RTL-confirmed]` — Directly verified in synthesizable Verilog source code.
- `[Verification-confirmed]` — Proven by simulation log, VCD trace, or formal proof.
- `[Tool-reported]` — Extracted from synthesis (`yosys_synth.tcl`), lint (`verilator_lint_run2.log`), or timing reports.
- `[Documented external IP]` — Sourced from vendor IP datasheet (e.g., standard cells).
- `[Target or assumption]` — Stated design objective not yet proven in hardware.
- `[Unverified]` — Feature present in RTL but lacking complete verification testbench.
- `[Not implemented]` — Feature absent from RTL (e.g., floating-point enabled datapath).
- `[Unavailable for inspection]` — Files or reports missing from the working directory.
