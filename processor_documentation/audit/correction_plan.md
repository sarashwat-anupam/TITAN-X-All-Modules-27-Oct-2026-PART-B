# SMVDU TITAN-X Technical Handbook — Prioritized Engineering Correction Plan

**Audit Date:** October 30, 2026  
**Auditor:** Roo Code Engineering Team (Architect & Code Personas)  
**Execution Methodology:** Ralph Loop Persistent Tracking & GSD Wave-Based Execution  

---

## 1. Prioritized Work Breakdown Structure (WBS)

The engineering audit has established the exact set of technical, visual, and architectural corrections required to achieve publication-grade status. The work is organized into five prioritized waves:

```
[Wave 1: Ground Truth & Discrepancies] --> [Wave 2: CAD Diagram Reconstruction] --> [Wave 3: Timing Rigor & Provenance]
                                                                                            |
[Wave 5: Final PDF Compilation & Visual QA] <-- [Wave 4: Markdown Narrative & 9-Part Framing] <--+
```

---

## 2. Detailed Wave Execution Tasks

### Wave 1: Repository-Grounded Truth & Discrepancy Register (Phase 2)
- **Goal:** Author the definitive Claim-to-Evidence Matrix and Prioritized Discrepancy Register.
- **Tasks:**
  - [x] Trace monolithic top `titan_x_top.v` ports, master/slave crossbar assignments, and peripheral decoders.
  - [x] Trace monolithic core top `rv_core_top.v` pipeline stages, forwarding paths, and hazard stall rules.
  - [x] Create `processor_documentation/audit/claim_to_evidence_matrix.md` with exact RTL line ranges.
  - [x] Create `processor_documentation/audit/discrepancy_register.md` cataloging discrepancies DEF-01 to DEF-08.
- **Acceptance Criteria:** 100% of claims verified against synthesizable Verilog; zero ungrounded assertions.

---

### Wave 2: CAD Diagram Reconstruction & Title Synchronization (Phase 3)
- **Goal:** Eliminate all internal SVG title mismatches and correct architectural block boundaries.
- **Tasks:**
  - **Task 2.1**: Update `processor_documentation/tools/figures_functional_timing.py` and section diagram generators:
    - Synchronize all 34 mismatched SVG internal titles to match their Chapter captions (e.g., `Figure 4-0`, `Figure 4-1`, `Figure 5-1`, `Figure 6-1`, etc.).
  - **Task 2.2**: Reconstruct **Figure 2-1** (`fig_02_01_top_level_soc.svg`):
    - Depict active direct bus connection between Crossbar Slave 0 and `ddr_ctrl_top`.
    - Demarcate `l2_cache_top` with a dashed line as verified standalone IP bypassed in monolithic top.
  - **Task 2.3**: Reconstruct **Figure 2-2** (`fig_02_02_core_cluster.svg`):
    - Connect Core Master ports (M0..M9) directly into the AXI4 Crossbar bus bar.
    - Demarcate L1 caches and L2 cache as modular standalone IP.
  - **Task 2.4**: Reconstruct **Figure 4-0** (`fig_03_07_cpu_functional_block.svg`):
    - Highlight the active 5-stage pipeline spine (`rv_fetch`, `rv_decode`, `rv_execute`, `rv_mem`, `rv_writeback`).
    - Place BPU, Caches, MMU, PMP, and FPU in a clearly delineated "Standalone Subsystem IP Library (Bypassed in Monolithic Core Top)" container.
  - **Task 2.5**: Regenerate all 40 figures using `python3 processor_documentation/tools/generate_all_figures.py`.
  - **Task 2.6**: Run `lint_cad_diagrams.py` to confirm 40/40 figures pass with 0 errors and 0 warnings.
- **Acceptance Criteria:** Zero figure number mismatches between SVG and caption; 100% architectural fidelity with RTL.

---

### Wave 3: Timing Diagram Rigor & Provenance Classification (Phase 4)
- **Goal:** Enforce strict timing standards across all waveform diagrams.
- **Tasks:**
  - **Task 3.1**: Explicitly classify and tag all timing figures in prose and SVG subtitles:
    - `[Simulation-derived]`: Figure 5-5 (Multi-Hart timeline), Figure 7-3b (RTC CDC waveform), Figure 9-2 (Boot benchmark), Figure 9-2b (Boot waveform).
    - `[RTL-derived]`: Figure 5-1b (Pipeline timing), Figure 6-1b (AXI4 handshake timing).
  - **Task 3.2**: Document environmental conditions:
    - Specify active clock edge (posedge), clock domains (`sys_clk_100m`, `rtc_clk_32k`), reset assumptions, and valid/ready handshake rules.
  - **Task 3.3**: Ensure signal names strictly match Verilog netlists (`imem_arvalid`, `imem_arready`, `dmem_awvalid`, `mem_stall`, etc.).
- **Acceptance Criteria:** Every timing diagram has documented testbench provenance or verified RTL derivation parameters.

---

### Wave 4: Markdown Narrative Re-authoring & 9-Part Pedagogical Framing (Phase 5 & 6)
- **Goal:** Update chapter text to provide dual-level clarity (senior professor rigor + student intuition).
- **Tasks:**
  - **Task 4.1**: Enhance Chapters 1, 2, 3, 4, 6, 7, 8 with the 9-part pedagogical sequence:
    1. *Purpose* — What problem does the block solve?
    2. *Position* — Where does it sit in the architecture?
    3. *Inputs and Outputs* — What signals enter and leave?
    4. *Internal Organization* — Which real components perform the work?
    5. *Operation* — What happens step-by-step?
    6. *Control* — Which states, conditions, or signals govern behavior?
    7. *Timing* — When do events occur and how long do they take?
    8. *Example* — Walk through a real, supported operation.
    9. *Evidence* — Where can the reader inspect RTL or simulation logs?
  - **Task 4.2**: Incorporate active vs standalone IP clarifications throughout Chapters 2, 3, 4, 6, and 8:
    - Clarify Core ISA: RV64IM+Zicsr on Harts 0..3, RV64IMAC on Hart 4.
    - Clarify L2 Cache and MMU bypass in monolithic top.
    - Clarify CLINT vs RTC timer interrupt routing.
  - **Task 4.3**: Update Table of Contents (`section_00_title_toc.md`) and Master Architectural Index (`section_09_appendices.md`).
- **Acceptance Criteria:** Seamless narrative flow, dual-audience accessibility, zero unsupported claims.

---

### Wave 5: Master Technical Handbook Compilation & Full-Page Visual QA (Phase 7)
- **Goal:** Compile publication PDF and verify every page visually.
- **Tasks:**
  - **Task 5.1**: Run `build_handbook.py` to assemble Markdown, generate HTML with MathJax, and invoke Headless Chrome.
  - **Task 5.2**: Render all 72+ pages to 150 DPI PNGs in `/tmp/audit_renders/`.
  - **Task 5.3**: Perform 100% visual QA inspection across every page to verify:
    - Clean typography, zero clipped text, zero broken tables.
    - Crisp monochrome CAD rendering with sharp 90° Manhattan lines.
    - Correct MathJax equation formatting.
  - **Task 5.4**: Deliver final publication PDF to `/home/anupam-sarashwat/Downloads/TITAN_X_Technical_Handbook.pdf`.
  - **Task 5.5**: Git commit all audited sources, diagrams, and documentation.
- **Acceptance Criteria:** 72+ page publication PDF, SHA256 recorded, zero visual defects.
