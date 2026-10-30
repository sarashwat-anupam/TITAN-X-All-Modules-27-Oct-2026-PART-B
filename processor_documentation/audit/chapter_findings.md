# SMVDU TITAN-X Technical Handbook — Chapter-by-Chapter Engineering Findings Report

**Audit Date:** October 30, 2026  
**Auditor:** Roo Code Engineering Team (Architect & Ask Personas)  
**Scope:** Complete review of all 10 chapters, Front Matter, Appendices, and Master Indexes  

---

## 1. Chapter-by-Chapter Audit Findings

### Front Matter & Table of Contents (Pages 1–3)
- **Status:** **PASS WITH ADVISORIES**
- **Strengths:** 
  - Comprehensive document metadata (`SMVDU-TITAN-X-TRM-2026-REV5`), clear ownership, formal semiconductor styling.
  - Fully mapped Table of Contents covering all 10 chapters and appendices.
- **Defects & Necessary Corrections:**
  1. *Figure Caption Alignment*: Several TOC figure listings still show legacy section numbering (e.g. `[FIG 8-1b]` instead of `[FIG 8-1b]` vs `[FIG 8-1]`). All figure labels in the TOC must be verified against the finalized chapter captions.
  2. *Revision Stamp*: Advance revision tag to `REV6 (Audited & Implementation-Grounded Technical Reference)`.

---

### Chapter 1: Understanding TITAN-X (Pages 4–5)
- **Status:** **PASS WITH ENHANCEMENTS**
- **Strengths:**
  - Clear beginner-to-expert introduction explaining heterogeneous compute, design boundaries, and architecture navigation.
  - 19-term formal engineering glossary covering key hardware concepts.
- **Defects & Necessary Corrections:**
  1. *Pedagogical Structure*: Add explicit 9-part pedagogical framing (Purpose, Position, I/O, Structure, Operation, Control, Timing, Example, Evidence) to introduce the SoC before plunging into specs.
  2. *Design Status Transparency*: Emphasize upfront that the processor is currently verified at synthesizable RTL and standard-cell gate level (180nm SCL standard cells), distinguishing it clearly from tape-out or post-silicon physical silicon measurements.

---

### Chapter 2: Hardware Specification Sheet (Pages 6–8)
- **Status:** **PASS WITH TECHNICAL CORRECTIONS**
- **Strengths:**
  - Executive hardware matrix defines clock frequencies, power rails, bus widths, and DECERR trap handling.
  - Figure 1-1 (`fig_01_01_address_map.svg`) cleanly depicts physical memory apertures.
- **Defects & Necessary Corrections:**
  1. *ISA Support Qualification*: Table 2-1 currently states RV64IMAFD for the core complex. **Correction**: Specify that Harts 0..3 implement **RV64IM + Zicsr**, Hart 4 implements **RV64IMAC**, while FPU (`rv_fpu.v`), MMU/TLB (`rv_mmu.v`), and PMP (`rv_pmp.v`) exist as verified standalone IP in the repository that are bypassed in the monolithic core top.
  2. *Electrical Limits Qualification*: Explicitly state that Table 2-2 operating conditions are derived from the SCL 180nm digital standard-cell library datasheet (`tsl180fs120_slow.lib`), representing pre-silicon synthesis targets.

---

### Chapter 3: System Architecture & Subsystem Topology (Pages 9–13)
- **Status:** **REQUIRES ARCHITECTURAL CORRECTIONS**
- **Strengths:**
  - High-quality diagrams: Figure 2-1 (SoC Top), Figure 2-2 (Core Cluster), Figure 2-3 (RTL Hierarchy), Figure 2-4 (Reset Domains).
  - Excellent active vs standalone matrix in Section 3.3.
- **Defects & Necessary Corrections:**
  1. *Figure 2-1 (SoC Top Block Diagram)*: Currently depicts the L2 Cache sitting in-line between the AXI4 Crossbar and the DDR4 Controller. In `top/titan_x_top/titan_x_top.v:342-363`, the crossbar Slave 0 connects directly to `ddr_ctrl_top`, and `l2_cache_top` is instantiated with ports unconnected. **Correction**: Redraw Figure 2-1 to show the direct Crossbar-to-DDR4 active bus path, with L2 cache demarcated as standalone IP.
  2. *Figure 2-2 (Core Cluster Interconnect)*: Depicts Harts 0..4 containing internal L1 caches and MMU routing into the shared L2 cache. In `rv_core_top.v` and `titan_x_top.v`, cores are directly coupled to the crossbar without caches. **Correction**: Adjust Figure 2-2 to show direct crossbar master connections, qualifying L1/L2 caches as modular standalone IP.
  3. *Internal Figure Title Consistency*: Figures 2-1 to 2-4 match their chapter captions.

---

### Chapter 4: RTL Design & Submodule Breakdown (Pages 14–22)
- **Status:** **REQUIRES FIGURE NUMBERING SYNCHRONIZATION & BOUNDARY CORRECTIONS**
- **Strengths:**
  - Thorough submodule breakdown: `rv_fetch`, `rv_decode`, `rv_execute`, `rv_mem`, `rv_writeback`.
  - Complete signal directories with widths, directions, domains, and verification tags.
  - Complete Load/Store Unit FSM state transition table in Section 4.5.3.
- **Defects & Necessary Corrections:**
  1. *Dual Figure Numbering Mismatch*:
     - Figure 4-0 SVG says `Figure 3-7.` inside the graphic.
     - Figure 4-1 SVG says `Figure 3-2.` inside the graphic.
     - Figure 4-2 SVG says `Figure 3-3.` inside the graphic.
     - Figure 4-2b SVG says `Figure 3-8.` inside the graphic.
     - Figure 4-3 SVG says `Figure 3-4.` inside the graphic.
     - Figure 4-4 SVG says `Figure 3-9.` inside the graphic.
     - **Action**: Synchronize all internal SVG titles to match Chapter 4 figure numbers.
  2. *Figure 4-0 Architectural Boundary*: Diagram depicts BPU, Caches, MMU, PMP, and FPU as active sub-blocks inside `rv_core_top.v`. **Correction**: Redraw Figure 4-0 to clearly show the 5-stage retirement spine (`rv_fetch` -> `rv_decode` -> `rv_execute` -> `rv_mem` -> `rv_writeback`) as the active core, with standalone blocks enclosed in dashed containers labeled "Standalone Subsystem IP (Bypassed in Core Spine)".

---

### Chapter 5: Datapath and Instruction Execution (Pages 23–30)
- **Status:** **REQUIRES FIGURE NUMBERING SYNCHRONIZATION**
- **Strengths:**
  - Highly detailed cycle-by-cycle datapath analysis, Radix-4 multiplier, and 64-cycle restoring divider FSM.
  - Verified 3-level operand forwarding network and hazard stall logic.
  - Cycle-accurate multi-hart timeline and benchmark metrics table.
- **Defects & Necessary Corrections:**
  1. *Dual Figure Numbering Mismatch*:
     - Figure 5-1 SVG says `Figure 3-1.`.
     - Figure 5-1b SVG says `Figure 3-10.`.
     - Figure 5-2 SVG says `Figure 3-5.`.
     - Figure 5-2b SVG says `Figure 3-11.`.
     - Figure 5-3 SVG says `Figure 3-6.`.
     - Figure 5-5 SVG says `Figure 3-12.`.
     - **Action**: Synchronize all internal SVG titles to match Chapter 5 figure numbers (`Figure 5-1`, `Figure 5-1b`, `Figure 5-2`, `Figure 5-2b`, `Figure 5-3`, `Figure 5-5`).
  2. *Timing Provenance*: Explicitly document in Section 5.1.2 that Figure 5-1b is `[RTL-derived]` with zero-wait-state memory assumptions, and Figure 5-5 is `[Simulation-derived]` from `tb_titan_x_performance.v`.

---

### Chapter 6: Memory and Interconnect Subsystems (Pages 31–41)
- **Status:** **REQUIRES FIGURE NUMBERING SYNCHRONIZATION & L2 CACHE QUALIFICATION**
- **Strengths:**
  - 15M x 9S non-blocking AXI4 crossbar specification matches `titan_x_top.v` exactly.
  - AXI4 5-channel handshake timing diagram and invariant matrix.
  - Bipartite dependency graph and formal deadlock-freedom proof.
  - Complete MESI cache coherence state transition table (16 transitions).
  - DDR4 initialization sequence and mode register programming.
- **Defects & Necessary Corrections:**
  1. *Dual Figure Numbering Mismatch*:
     - Figure 6-1 SVG says `Figure 5-1.`.
     - Figure 6-1b SVG says `Figure 5-4.`.
     - Figure 6-1c SVG says `Figure 5-6.`.
     - Figure 6-2 SVG says `Figure 5-3.`.
     - Figure 6-2b SVG says `Figure 5-7.`.
     - Figure 6-3 SVG says `Figure 5-2.`.
     - Figure 6-3b SVG says `Figure 5-5.`.
     - Figure 6-4 SVG says `Figure 7-1.`.
     - **Action**: Synchronize all internal SVG titles to match Chapter 6 figure numbers.
  2. *L2 Cache & MMU Integration Reality*: Explicitly qualify in Section 6.5 and Section 6.7 that while `l2_cache_top.v` and `rv_mmu.v` are verified standalone IP modules with complete MESI and Sv39 logic, the monolithic `titan_x_top.v` datapath bypasses L2 and MMU, routing cores directly to DDR4 and BootROM via the crossbar.

---

### Chapter 7: Boot, Reset, and Power Management (Pages 42–48)
- **Status:** **REQUIRES FIGURE NUMBERING SYNCHRONIZATION**
- **Strengths:**
  - Power-on reset synchronization with 2-FF deassertion filter.
  - Autonomous hardware boot controller FSM with 8-state transition table.
  - PLIC 186-source interrupt gateway architecture.
  - RTC 1-bit toggle CDC synchronizer with 2-FF metastability MTBF calculation ($> 10^{14}$ hours).
- **Defects & Necessary Corrections:**
  1. *Dual Figure Numbering Mismatch*:
     - Figure 7-1 SVG says `Figure 4-3.`.
     - Figure 7-1b SVG says `Figure 4-4.`.
     - Figure 7-2 SVG says `Figure 4-1.`.
     - Figure 7-3 SVG says `Figure 4-2.`.
     - Figure 7-3b SVG says `Figure 4-5.`.
     - **Action**: Synchronize all internal SVG titles to match Chapter 7 figure numbers.
  2. *CLINT Integration Note*: Clarify in Section 7.3 that while `clint.v` exists as standalone IP in the repository, monolithic top `titan_x_top.v` ties `sw_irq=0` and routes timer interrupts directly from `u_rtc`.

---

### Chapter 8: Peripherals and Additional Subsystems (Pages 49–57)
- **Status:** **REQUIRES FIGURE NUMBERING SYNCHRONIZATION & DMA QUALIFICATION**
- **Strengths:**
  - Industrial 16550 UART functional block diagram with FIFO and baud generator.
  - Scatter-gather DMA controller state machine and 7-state transition table.
  - Complete video pipeline (MIPI CSI-2 -> ISP -> HDMI TMDS).
  - Hardware cryptographic security enclave and AES-256 14-round state machine.
  - Complete standalone IP catalog in Section 8.6.
- **Defects & Necessary Corrections:**
  1. *Dual Figure Numbering Mismatch*:
     - Figure 8-1b SVG says `Figure 6-3.`.
     - Figure 8-1c SVG says `Figure 6-4.`.
     - Figure 8-1 SVG says `Figure 6-2.`.
     - Figure 8-2 SVG says `Figure 6-1.`.
     - Figure 8-2b SVG says `Figure 6-5.`.
     - **Action**: Synchronize all internal SVG titles to match Chapter 8 figure numbers.
  2. *Peripheral Integration Truth*: Clarify that `gem_ethernet`, `pcie_top`, and `usb_otg` have active DMA masters on the crossbar (M10, M11, M12), while general scatter-gather DMA is implemented inside `gem_ethernet` and standalone `vdma.v`.

---

### Chapter 9: Verification Methodology and Evidence (Pages 58–62)
- **Status:** **REQUIRES FIGURE NUMBERING SYNCHRONIZATION**
- **Strengths:**
  - 7-phase DV sign-off flow, 109 testbenches, and 80+ VCDs.
  - UVM layered testbench architecture diagram (`fig_08_03_uvm_arch.svg`).
  - Formal verification proofs via Z3 SMT-BMC.
  - Authentic GTKWave waveform telemetry captures.
- **Defects & Necessary Corrections:**
  1. *Dual Figure Numbering Mismatch*:
     - Figure 9-1 SVG says `Figure 8-1.`.
     - Figure 9-1b SVG says `Figure 8-3.`.
     - Figure 9-2 SVG says `Figure 8-2.`.
     - Figure 9-2b SVG says `Figure 8-4.`.
     - **Action**: Synchronize all internal SVG titles to match Chapter 9 figure numbers.

---

### Chapter 10: Traceability and Engineering Status (Pages 63–72)
- **Status:** **PASS WITH CATALOG SYNCHRONIZATION**
- **Strengths:**
  - Complete 71-module RTL directory with descriptions and source paths.
  - 34-pin top-level pinout reference matching `titan_x_top.v` ports.
  - Comprehensive quality assurance matrix and transparent disclosure of physical design gaps.
  - 70-module CAD schematic index and 40-figure master architectural index.
- **Defects & Necessary Corrections:**
  1. *Master Figure Index Synchronization*: Update Table 10-7 in `section_09_appendices.md` so that the primary chapter figure numbers match the synchronized SVG file titles.
