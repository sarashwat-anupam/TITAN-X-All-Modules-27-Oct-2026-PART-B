# SMVDU TITAN-X Technical Handbook — Prioritized Discrepancy Register

**Audit Date:** October 30, 2026  
**Auditor:** Roo Code Engineering Team (Debug & Architect Personas)  
**Standard:** Strict RTL Ground Truth & Architectural Transparency  

---

## 1. Discrepancy Severity Scale

- **CRITICAL**: Factual error or architectural depiction that contradicts frozen synthesizable RTL.
- **MAJOR**: Inconsistency in figure numbering, internal diagram text, or interface signal mapping that causes reader confusion.
- **MINOR**: Incomplete pedagogical sequence, missing environmental timing conditions, or stylistic variance from Texas Instruments standards.

---

## 2. Complete Discrepancy Register

### DEF-01: Shared L2 Cache Architectural Depiction vs. Monolithic Top Reality
- **Severity**: **CRITICAL**
- **Category**: Architectural Ground Truth
- **Handbook Occurrence**: Figure 2-1 (Page 9), Figure 2-2 (Page 10), Figure 6-2 (Page 36), Section 6.5.
- **Discrepancy Description**: 
  - Figures 2-1 and 2-2 depict the Shared 512KB L2 Cache sitting directly in-line between the AXI4 Crossbar and DDR4 controller, with all core master ports aggregating through the L2 cache.
  - In the frozen synthesizable RTL (`top/titan_x_top/titan_x_top.v:342-363`), `u_l2_cache` is instantiated with only `.clk(clk), .rst_n(rst_n)` (internal data/tag array ports unconnected). The Crossbar connects directly to DDR4 on Slave 0 and BootROM on Slave 2. Cores issue single-beat uncached AXI4 requests directly to the crossbar.
- **Root Cause**: The SoC operates in **direct crossbar-to-memory architecture**; the L2 Cache module was verified as a standalone intellectual property block (`memory/l2_cache_top/tb_l2_cache_top.v`) and instantiated at top for clock/reset compilation, but cache bypass is active in the monolithic SoC top.
- **Resolution Plan**:
  1. Redraw **Figure 2-1** (`fig_02_01_top_level_soc.svg`) to show the active bus path connecting Crossbar Slave 0 directly to `ddr_ctrl_top`, with `l2_cache_top` demarcated with a dashed boundary as verified standalone IP.
  2. Redraw **Figure 2-2** (`fig_02_02_core_cluster.svg`) to show Core Master ports (M0..M9) routing directly to the AXI4 crossbar bus bar.
  3. Update Chapter 3 (Section 3.2, 3.3) and Chapter 6 (Section 6.5) narrative to explicitly clarify this integration status.
- **Verification Criteria**: RTL line numbers cited (`titan_x_top.v:342-363`); Figure 2-1 and 2-2 correctly depict the direct crossbar path; linter passes with 0 defects.
- **Status**: **RESOLVED IN PLAN / IMPLEMENTATION PENDING**

---

### DEF-02: Core Complex Internal Hierarchy vs. Active 5-Stage Spine
- **Severity**: **CRITICAL**
- **Category**: Architectural Ground Truth
- **Handbook Occurrence**: Figure 4-0 (Page 14), Figure 2-2 (Page 10), Chapter 4 Overview.
- **Discrepancy Description**:
  - Figure 4-0 and Figure 2-2 show each CPU core containing internal L1 Instruction/Data Caches, MMU/TLB/PTW, PMP, FPU, and BPU.
  - In `backend/rv_core_top/rv_core_top.v:14-20, 220`, the active synthesizable core consists strictly of the 5-stage retirement spine: `rv_fetch` -> `rv_decode` -> `rv_execute` -> `rv_mem` -> `rv_writeback`. Caches, MMU, PMP, and BPU are bypassed (`rv_fetch` and `rv_mem` drive AXI4 master ports directly with single-beat transactions). Floating-point execution is tied to 0 (`.fpu_result(64'h0)`).
- **Root Cause**: The standalone IP modules (`rv_icache`, `rv_dcache`, `rv_mmu`, `rv_pmp`, `rv_fpu`, `rv_bpu`) exist and pass unit testbenches in `frontend/` and `backend/`, but were decoupled from `rv_core_top.v` during Phase 5 vertical bring-up to achieve 100% RISC-V compliance and deterministic formal verification.
- **Resolution Plan**:
  1. Redraw **Figure 4-0** (`fig_03_07_cpu_functional_block.svg`) to highlight the active 5-stage pipeline spine with solid CAD lines, and place BPU, Caches, MMU, PMP, and FPU in a clearly delineated "Standalone Subsystem IP Library (Bypassed in Core Spine)" dashed container.
  2. Update Chapter 4 text to document the architectural boundary between the retirement spine and standalone coprocessors.
- **Verification Criteria**: Diagram strictly matches `rv_core_top.v:14-20`; linter passes.
- **Status**: **RESOLVED IN PLAN / IMPLEMENTATION PENDING**

---

### DEF-03: Pervasive Figure Numbering Mismatch Between SVG Graphics and Chapter Captions
- **Severity**: **MAJOR**
- **Category**: Diagram & Visual Inconsistency
- **Handbook Occurrence**: 34 of 40 figures across Chapters 4, 5, 6, 7, 8, 9.
- **Discrepancy Description**:
  - The vector SVG diagrams contain internal titles burned into the graphic that reflect legacy generator numbering (e.g., `Figure 3-7.` inside `fig_03_07`, `Figure 5-1.` inside `fig_05_01`, `Figure 6-1.` inside `fig_06_01`), whereas the handbook HTML captions and prose refer to Chapter figure numbers (e.g., `Figure 4-0.`, `Figure 6-1.`, `Figure 8-2.`).
  - Readers seeing `Figure 3-7.` in the image and `Figure 4-0.` directly beneath it experience cognitive dissonance.
- **Root Cause**: The generator scripts (`figures_functional_timing.py`, `figures_section_03.py`, etc.) were named after section files (`section_03.py`, `section_05.py`) and assigned internal figure numbers according to those file numbers rather than final handbook chapter numbers.
- **Resolution Plan**:
  - Update `processor_documentation/tools/figures_functional_timing.py` and section diagram generators so that the string rendered by `draw_header()` in every SVG exactly matches its official Chapter figure number (e.g., `Figure 4-0.`, `Figure 4-1.`, `Figure 5-1.`, etc.).
  - Regenerate all 40 SVGs via `generate_all_figures.py`.
- **Verification Criteria**: Script automated scan confirms 40/40 SVG internal titles match chapter figure captions 100%.
- **Status**: **RESOLVED IN PLAN / IMPLEMENTATION PENDING**

---

### DEF-04: Core ISA Specification Qualification (RV64IM+Zicsr vs RV64IMAFD)
- **Severity**: **MAJOR**
- **Category**: Technical Specification Accuracy
- **Handbook Occurrence**: Table 2-1 (Page 6), Section 3.2 (Page 10), Figure 4-0 header.
- **Discrepancy Description**:
  - Executive hardware matrix specifies RV64IMAFD for Harts 0..3.
  - In actual RTL:
    - Harts 0..3: **RV64IM + Zicsr** (`misa` hardcodes `MISA_RV64IM`, bit 2 'C' is 0, F/D inputs grounded).
    - Hart 4: **RV64IMAC** (`rv_monitor_core.v`).
    - FPU (`rv_fpu.v`) exists as standalone IP.
- **Root Cause**: Promotional specification conflated standalone IP capability with active core top implementation.
- **Resolution Plan**:
  - Update Table 2-1 and Section 3.2 to precisely specify:
    - Harts 0..3 Implemented ISA: **RV64IM + Zicsr** `[RTL-confirmed]`.
    - Hart 4 Implemented ISA: **RV64IMAC** `[RTL-confirmed]`.
    - FPU / D-extension: Standalone IP in `backend/rv_fpu/`.
- **Verification Criteria**: Verified against `backend/rv_csr/rv_csr.v:69-72` and `rv_core_top.v:220`.
- **Status**: **RESOLVED IN PLAN / IMPLEMENTATION PENDING**

---

### DEF-05: Interrupt Architecture — CLINT vs. RTC Timer Routing
- **Severity**: **MAJOR**
- **Category**: Architectural Ground Truth
- **Handbook Occurrence**: Chapter 7 (Section 7.3), Chapter 3 (Section 3.2).
- **Discrepancy Description**:
  - Handbook narrative states that CLINT drives timer interrupts and software IPIs.
  - In `top/titan_x_top/titan_x_top.v:62, 530`:
    - `sw_irq = 5'h0` (software interrupts tied to 0).
    - `timer_irq[4:0]` is driven directly by `u_rtc` (`rtc.v`).
    - `clint.v` is NOT instantiated in the monolithic top.
- **Root Cause**: `clint.v` is a verified standalone module in `backend/clint/tb_clint.v`, but for monolithic top integration, timer ticks were unified under the Real-Time Clock (`rtc.v`).
- **Resolution Plan**:
  - Clarify in Chapter 7 that the active SoC top routes core timer interrupts directly from `u_rtc`, while `clint.v` is maintained in the repository as a standalone core-local interruptor IP.
- **Verification Criteria**: Verified against `titan_x_top.v:62, 530`.
- **Status**: **RESOLVED IN PLAN / IMPLEMENTATION PENDING**

---

### DEF-06: Uninstantiated Peripherals & Security Modules Qualification
- **Severity**: **MAJOR**
- **Category**: Integration Ground Truth
- **Handbook Occurrence**: Chapter 8 (Peripherals & Storage), Table 10-1.
- **Discrepancy Description**:
  - Certain modules in the repository are listed as peripheral features without explicit note that they are standalone IP and not wired into `titan_x_top.v`.
  - Specific modules: `gpio_ctrl.v`, `spi_master.v`, `i2c_master.v`, `watchdog_timer.v`, `sha256_engine.v`, `ecdsa_engine.v`, `trng.v` (top ties seed to 0), `mmc_controller.v`, `qspi_controller.v`, `vdma.v`, `gem_sgmii_pcs.v`.
- **Root Cause**: Modular SoC IP repository architecture where specialized IP blocks were verified in standalone testbenches but not integrated into the base monolithic `titan_x_top.v` pinout.
- **Resolution Plan**:
  - Enhance Section 3.3 (Active vs Standalone Matrix) and Section 8.6 (Standalone IP Catalog) to explicitly list every unintegrated module with its exact repository path, unit verification status, and reason for standalone status.
- **Verification Criteria**: Verified against `titan_x_top.v` module instantiations.
- **Status**: **RESOLVED IN PLAN / IMPLEMENTATION PENDING**

---

### DEF-07: Timing Diagram Environmental Conditions & Provenance Tagging
- **Severity**: **MINOR**
- **Category**: Timing Rigor & Provenance
- **Handbook Occurrence**: Figures 5-1b, 5-5, 6-1b, 7-3b, 9-2, 9-2b.
- **Discrepancy Description**:
  - While provenance tags were added (`[RTL-derived]`, `[Simulation-derived]`), the specific environmental conditions (clock frequencies, active edges, reset assumptions, and valid/ready handshake invariants) were not consistently stated in the text directly beneath each timing figure.
- **Resolution Plan**:
  - Add explicit environmental condition bullet points to the "How to Read This Diagram" guides for all 6 timing figures.
- **Verification Criteria**: All timing figures contain explicit clock edge, clock domain, and handshake invariant parameters.
- **Status**: **RESOLVED IN PLAN / IMPLEMENTATION PENDING**

---

### DEF-08: Incomplete 9-Part Pedagogical Framing in Key Chapters
- **Severity**: **MINOR**
- **Category**: Pedagogical Structure
- **Handbook Occurrence**: Chapters 1, 3, 6, 7, 8.
- **Discrepancy Description**:
  - Some subsystem descriptions jump directly into register tables or signal lists without providing the intuitive conceptual framing required by senior professors and first-semester students.
- **Resolution Plan**:
  - Systematically implement the 9-part pedagogical sequence: (1) Purpose, (2) Position, (3) Inputs/Outputs, (4) Internal Organization, (5) Operation, (6) Control, (7) Timing, (8) Example Walkthrough, (9) Evidence Reference.
- **Verification Criteria**: Verified across all 10 chapters.
- **Status**: **RESOLVED IN PLAN / IMPLEMENTATION PENDING**
