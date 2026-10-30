# SMVDU TITAN-X Microprocessor Technical Handbook & Deliverables Package

## Institutional Metadata
- **Institution**: School of Electronics & Communication, Shri Mata Vaishno Devi University, Katra
- **Project**: SMVDU TITAN X / 5-Core • 64-bit Microprocessor
- **Team**:
  - Anupam Sarashwat (23BEC014)
  - Harsh Mishra (23BEC027)
  - Om Kumar (23BEC038)
- **Document Revision**: Rev 6.0 (Verified Release)

---

## Deliverables Directory Structure

- `TITAN_X_Technical_Handbook.pdf`: Master 85-page technical handbook with running institutional headers, footers, and page numbers.
- `TITAN_X_Technical_Handbook.docx`: Fully justified, editable Microsoft Word edition matching the PDF layout with 3 sections (portrait + dedicated landscape for Fig 1-0).
- `TITAN_X_Master_Architecture_Poster_A1.pdf`: Standalone A1 landscape (841 x 594 mm) vector master architecture blueprint.
- `TITAN_X_Master_Architecture_Poster_A1.png`: Standalone 300 DPI high-resolution master poster image (9933 x 7017 pixels, ~70 MP).
- `figures_svg/`: 40 publication-grade semiconductor CAD figures conforming to Texas Instruments TMS320C6454 standards.
- `inventories/`:
  - `module_instance_inventory.json` / `.csv`: Complete machine-readable inventory of all 72 synthesizable modules.
  - `top_port_inventory.json` / `.csv`: Exhaustive top-level RTL port inventory of `titan_x_top.v`.
  - `interface_inventory.json` / `.csv`: Complete interconnect mapping across 15 AXI4 masters, 9 slaves, APB bridge, and memory channels.
- `audit/`:
  - `claim_to_evidence_matrix.md`: 20 audited technical claims standardized across the 8-tier verification classification.
  - `discrepancy_register.md`: Detailed resolution history of discrepancies DEF-01 through DEF-08.
  - `final_qa_report.md`: Complete QA sign-off and verification report.
- `checksums.md`: Cryptographic SHA-256 verification hashes for all deliverables.

---

## Build & Reproduction Instructions

From `processor_documentation/`:

```bash
# 1. Regenerate all 40 CAD vector figures & execute linter
python3 tools/generate_all_figures.py
python3 tools/lint_cad_diagrams.py

# 2. Compile standalone A1 Master Poster PDF & 300 DPI PNG
python3 tools/generate_gods_eye_poster.py
pdftoppm -png -r 300 /home/anupam-sarashwat/Downloads/TITAN_X_Master_Architecture_Poster_A1.pdf /home/anupam-sarashwat/Downloads/TITAN_X_Master_Architecture_Poster_A1_tmp
mv /home/anupam-sarashwat/Downloads/TITAN_X_Master_Architecture_Poster_A1_tmp-1.png /home/anupam-sarashwat/Downloads/TITAN_X_Master_Architecture_Poster_A1.png

# 3. Compile Master Technical Handbook PDF via Chrome DevTools Protocol
python3 build_handbook.py

# 4. Compile fully justified Microsoft Word (.docx) Handbook
python3 build_word_handbook.py
```
