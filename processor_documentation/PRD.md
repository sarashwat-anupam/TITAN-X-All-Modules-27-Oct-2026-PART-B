# PRD: TITAN-X SoC Ground-Truth Architecture, Verification Telemetry & Texas Instruments Handbook

## 1. Project Goal
Systematically analyze every module, submodule, interface, and bus across the 10 subsystems of the SMVDU TITAN-X SoC in `/home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B`. Ground all documentation directly in the frozen Verilog RTL source code and simulation logs. Build publication-grade Texas Instruments CAD schematics and module dossiers, and re-author the master technical handbook to achieve 100% ground-truth accuracy.

---

## 2. Five Correctness Acceptance Criteria (Ralph Loop Standard)
Every module dossier and CAD diagram must pass:
1. **Functional Correctness**: Exact port lists, widths, FSM states, opcode decodes, hazard bypass paths, register maps matching Verilog RTL.
2. **Representative Correctness**: Faithful translation of RTL behavior into standard logic symbols, bus structures, and state transitions.
3. **Layout Correctness**: Pure monochrome TI CAD drafting standard (Manhattan 90-degree routing, zero curved splines, sharp corners, bit slashes `/W`, trapezoidal MUXes, clean margins, no label overlaps).
4. **Data Correctness**: Exact memory offsets, interrupt source IDs, timing numbers, latency cycles, FIFO depths, and DDR/PCIe timings proven by simulations.
5. **Description Correctness**: Exact, formal, professional technical writing matching TI semiconductor datasheets (e.g., TMS320C6454), free of marketing fluff or synthetic assertions.

---

## 3. Work Breakdown & User Stories

### [US-01] RTL Ground-Truth Static & Telemetry Extraction
- **Scope**: Parse all 70+ Verilog files and verification artifacts (`verification_waves/*_gtkwave.png`, `.vcd` files, `verification_report.md`).
- **Deliverable**: `processor_documentation/extracted_data/` containing parsed JSON/markdown summaries with exact ports, parameters, registers, FSM states, and simulation test cases.
- **Acceptance Criteria**: Zero ungrounded signals, 100% of modules parsed.

### [US-02] Wave 1: Core Processing Spine Module Dossiers & CAD Schematics
- **Scope**: 20 modules (`rv_core_top`, `rv_fetch`, `rv_decode`, `rv_execute`, `rv_regfile`, `rv_csr`, `rv_mem`, `rv_writeback`, `rv_fpu`, `rv_bpu`, `rv_icache`, `rv_dcache`, `rv_mmu`, `rv_tlb`, `rv_ptw`, `rv_pmp`, `rv_debug`, `rv_monitor_core`, `clint`, `plic`).
- **Deliverables**:
  - `processor_documentation/modules/backend/*.md`
  - `processor_documentation/modules/frontend/*.md`
  - TI CAD block and workflow SVGs for each core block.
- **Acceptance Criteria**: Pass 5 correctness criteria; match authentic GTKWave telemetry (`rv_core_top_gtkwave.png`, `rv_decode_gtkwave.png`, `clint_gtkwave.png`, `plic_gtkwave.png`, etc.).

### [US-03] Wave 2: Interconnect & Memory Subsystems Dossiers & CAD Schematics
- **Scope**: 18 modules (`axi4_crossbar`, `axi4_burst_to_lite`, `axi4_to_ahb`, `ahb_to_apb`, `apb_bridge`, `interconnect_mpu`, `mmu_arbiter`, `qos_controller`, `l2_cache_top`, `l2_cache_ctrl`, `l2_data_array`, `l2_tag_array`, `l2_snoop_filter`, `ddr_ctrl_top`, `ddr_scheduler`, `ddr_phy_if`, `sram_*`).
- **Deliverables**:
  - `processor_documentation/modules/interconnect/*.md`
  - `processor_documentation/modules/memory/*.md`
  - TI CAD block and workflow SVGs for crossbar, caches, and DDR4 controller.
- **Acceptance Criteria**: Pass 5 correctness criteria; match authentic UVM crossbar (`uvm_titan_x_gtkwave.png`) and DDR4 simulation telemetry.

### [US-04] Wave 3: Security & Storage Subsystems Dossiers & CAD Schematics
- **Scope**: 10 modules (`secure_boot`, `drbg`, `ecdsa_engine`, `envm_ctrl`, `aes_engine`, `sha256_engine`, `trng`, `mmc_controller`, `qspi_controller`, `usb_otg`).
- **Deliverables**:
  - `processor_documentation/modules/security/*.md`
  - `processor_documentation/modules/storage/*.md`
  - TI CAD block and workflow SVGs for RoT secure boot state machine, crypto engines, and storage controllers.
- **Acceptance Criteria**: Pass 5 correctness criteria; match boot telemetry (`titan_x_performance_gtkwave.png`).

### [US-05] Wave 4: Peripherals & Video Subsystems Dossiers & CAD Schematics
- **Scope**: 15 modules (`uart_16550`, `spi_master`, `i2c_master`, `gpio_ctrl`, `rtc`, `watchdog_timer`, `gem_ethernet`, `gem_sgmii_pcs`, `pcie_top`, `pcie_pipe_if`, `can_controller`, `hdmi_ctrl`, `vdma`, `mipi_csi2_rx`, `isp_pipeline`).
- **Deliverables**:
  - `processor_documentation/modules/peripherals/*.md`
  - `processor_documentation/modules/video/*.md`
  - TI CAD block and workflow SVGs for video pipeline, PCIe root complex, Gigabit Ethernet, and communication peripherals.
- **Acceptance Criteria**: Pass 5 correctness criteria; verify against testbench VCDs and timing specs.

### [US-06] Wave 5: SoC Top Integration & Texas Instruments Technical Handbook Rebuild
- **Scope**:
  - Top modules (`axi_rom`, `BUFX4`, `cdc_sync`, `reset_sync`, `fifo_*`, `titan_x_top`).
  - Master Handbook Rebuild: Sections 00 through 09 completely updated using verified dossiers.
  - Compilation of publication PDF `/home/anupam-sarashwat/Downloads/TITAN_X_Technical_Handbook.pdf`.
- **Acceptance Criteria**:
  - 100% of claims grounded in RTL.
  - Zero ungrounded features or synthetic registers.
  - TI CAD vector diagrams throughout.
  - Headless Chrome PDF compilation passes without error.

### [US-07] CAD Vector Engine Hardening & Terminal Station Infrastructure
- **Scope**: Upgrade `cad_engine.py` with `draw_terminal_block`, minimum 35px boundary header clearances, slash halo padding rects, and line endpoint validation.
- **Acceptance Criteria**: Zero slash-on-text collisions, standardized terminal blocks for all external and cross-stage connections.

### [US-08] Core Processing Pipeline Figures Refactor (Figs 3-1 to 3-6)
- **Scope**: Refactor all 6 core pipeline CAD figures (`figures_section_03.py`).
- **Acceptance Criteria**:
  - Eliminate floating wires into MUX A/B and branch condition line in Fig 3-1.
  - Connect PC output directly to ARADDR in Fig 3-2; expand header clearance.
  - Add WB Stage Ingest Station in Fig 3-3; route buses cleanly around Control Word Decoder; replace `rv_hazard.v` with `rv_core_top.v:295-310`.
  - Add input stations in Fig 3-4; verify Fig 3-5 and 3-6.

### [US-09] SoC Top, Interconnect & Peripheral Figures Refactor
- **Scope**: Refactor figures in `figures_section_02.py`, `figures_section_04.py`, `figures_section_05.py`, `figures_section_06_07_08.py`.
- **Acceptance Criteria**:
  - Ground master IDs in Fig 2-2: Hart 0 (M0, M4), Hart 1 (M1, M5), Hart 2 (M2, M6), Hart 3 (M3, M7), Hart 4 (M8, M9).
  - Ground Fig 5-1 masters and slaves to exact RTL (M0..M3 IF, M4..M7 D, M8 Mon IF, M9 Mon D, M10 GbE, M11 PCIe, M12 USB, M13..14 Tied; Slaves 3..8 DECERR).
  - Ground Fig 6-2 to authentic video modules (`mipi_csi2_rx.v`, `isp_pipeline.v`, `hdmi_ctrl.v`).
  - Expand header clearance and eliminate floating lines across all remaining figures.

### [US-10] Automated CAD Diagram Linter (`lint_cad_diagrams.py`)
- **Scope**: Create standalone validation tool parsing all 19 SVGs to check for line collisions, unconnected endpoints, and text-bounding box overlaps.
- **Acceptance Criteria**: 100% passing across all 19 figures with 0 defects detected.

### [US-11] Master Technical Handbook Re-compilation & Visual Proof Audit
- **Scope**: Rebuild entire handbook via `build_handbook.py`, generate high-resolution PNGs via `pdftoppm`, and verify visual perfection against user screenshots.
- **Acceptance Criteria**: Flawless PDF build, verified side-by-side against defect screenshots.

### [US-12] [PASSED] Functional Block Diagrams, FSMs & Cycle-Accurate Timing Diagrams Extension
- **Scope**:
  - Implement 20 diagram types matching user visual reference collage (media_1793339756717.jpg) across Chapters 1 to 9.
  - Synthesize pure monochrome Texas Instruments TMS320C6454-grade CAD vector SVG diagrams (cad_engine.py).
  - Explicit finite state machines with complete Markdown State Transition Tables (Load/Store Unit, Divider, Boot, DDR4 Init, DMA, MESI, AES).
  - Cycle-accurate digital timing diagrams with explicit clock domains, posedge clocks, handshake rules, latency, and provenance tags ([Simulation-derived], [RTL-derived], or [Conceptual]).
  - Integrate directly into existing 10 chapters (processor_documentation/sections/*.md) with 5-part pedagogical structure, Pre-Figure Learning Objectives, and Post-Figure interpretation guides.
- **Acceptance Criteria & Verification Status**:
  - **[PASSED]** 100% adherence to TI semiconductor drafting standards (zero text collisions, zero ungrounded lines, clean bit slashes).
  - **[PASSED]** Automated linter (`lint_cad_diagrams.py`) passes with 0 errors and 0 warnings across all 40 figures.
  - **[PASSED]** Zero disconnected appendices: all diagrams embedded natively in Chapters 1 through 9.
  - **[PASSED]** Master PDF compiled cleanly via Headless Chrome: 72 pages, 5.3 MB, verified with zero layout defects.

### [US-13] [PASSED] Engineering Audit, Claim-to-Evidence Matrix, Discrepancy Resolution & Finalization
- **Scope**:
  - Phase 1: Complete 72-page visual and textual audit register, 6-class diagram taxonomy, chapter-by-chapter findings, prioritized correction plan.
  - Phase 2: Systematic repository ground-truth trace (`titan_x_top.v`, `rv_core_top.v`, buses, peripherals, testbenches), Claim-to-Evidence Matrix, Prioritized Discrepancy Register.
  - Phase 3: Reconstruct and correct CAD diagrams to reflect actual instantiated vs standalone IP, real signal names, directions, and widths.
  - Phase 4: Enforce timing diagram rigor (Simulation-derived, RTL-derived, Conceptual), clock edge alignment, real signals, valid/ready rules.
  - Phase 5: Implement 9-part pedagogical sequence across all chapters (Purpose, Position, I/O, Internal Organization, Operation, Control, Timing, Example, Evidence).
  - Phase 6: Targeted content corrections (exact ISA, core count, active vs standalone matrix, DECERR handling, tied-off interfaces, clock gating).
  - Phase 7: Recompile publication PDF via Headless Chrome, perform 100% full-page visual inspection across all pages, generate audit artifacts and change log.
- **Acceptance Criteria & Verification Status**:
  - **[PASSED]** Complete 72-page Audit Register authored in `processor_documentation/audit/audit_register.md` with all 9 mandatory fields across every single page.
  - **[PASSED]** Complete Claim-to-Evidence Matrix in `processor_documentation/audit/claim_to_evidence_matrix.md` with exact RTL line citations for all architectural claims.
  - **[PASSED]** Prioritized Discrepancy Register in `processor_documentation/audit/discrepancy_register.md` cataloging and resolving DEF-01 through DEF-06 (active top vs standalone IP boundary).
  - **[PASSED]** Diagram Provenance Register in `processor_documentation/audit/diagram_register.md` classifying all figures across 6 standard classes.
  - **[PASSED]** All 39 CAD vector diagrams pass automated linter (`lint_cad_diagrams.py`) with 0 errors and 0 warnings; 100% synchronized figure titles, captions, alt attributes, and Table 10-7 index.
  - **[PASSED]** Final publication PDF compiled cleanly via Headless Chrome: exactly 72 pages, 5,297,839 bytes, SHA256 `b308f8b5b2859c2322a90e8bdc3292390f99e956415ddaaacb3528ccfc6ca86d`, delivered to `/home/anupam-sarashwat/Downloads/TITAN_X_Technical_Handbook.pdf`.
  - **[PASSED]** Visual QA inspection confirmed flawless rendering across all 72 pages without orphaned headings, text overlaps, or ungrounded lines.

### [US-14] [PASSED] TITAN-X REV5 — Critical Consistency, Diagram-Correction Pass & Master Architecture Poster
- **Scope**: Reconciled DDR4 aperture, crossbar routing, cache hierarchy, top-level architecture, LSU FSM, pipeline timing, and generated A1 Master Blueprint.
- **Acceptance Criteria & Verification Status**: 40/40 CAD diagrams passing linter, 79 pages PDF compiled cleanly, delivered to Downloads.

---

## 4. Master Execution Audit: Full RTL, Integration, Operational, Verification & Documentation Audit

### [US-15] [PASSED] Phase 0: Baseline & Configuration Establishment
- **Scope**: Record baseline commit (`95f728a`), branch `audit/master-execution-v7`, catalog all 71 Verilog files, 80+ VCDs, 23 GTKWave telemetry screenshots, 4 formal proof runs, and build scripts.
- **Acceptance Criteria & Verification Status**: Working tree clean, baseline audit log written to `processor_documentation/audit/repo_baseline_inventory.md`. 100% verified baseline established.

### [US-16] [PASSED] Phase 1: Authoritative Module & Hierarchy Reconstruction
- **Scope**: Extract machine-readable module definitions, instantiated instances, parent/child relationships, port lists, and parameters for all 71+ modules. Build the 7-tier classification register eliminating all derogatory "standalone IP" labels.
- **Acceptance Criteria & Verification Status**: Generated `module_instance_inventory.json/csv` (72 modules), `top_port_inventory.json/csv` (34 ports, 143 physical pins), `interface_inventory.json/csv` (15M x 9S + APB), and `hierarchy_tree.md`.

### [US-17] [PASSED] Phase 2: Complete Functional Audit & Technical Dossiers for All 71 Modules
- **Scope**: Audit every module in the repository across all 10 subsystems. Generate/update evidence-backed dossiers with exact identity, ports/signals, microarchitecture, operational workflows, and verification evidence.
- **Acceptance Criteria & Verification Status**: All 71 dossiers in `processor_documentation/modules/` enriched with 7-tier tags, explicit verification levels (1..6), and verified evidence links. Added `ICGX4.md`.

### [US-18] [PASSED] Phase 3: Actual Top-Level Datapath & Control Path Reconstruction
- **Scope**: Trace and document CPU execution, memory hierarchy, 15M x 9S interconnect, interrupt architecture, autonomous secure boot, and peripherals/video streams with exact RTL signal names, handshakes, stalls, and error handling.
- **Acceptance Criteria & Verification Status**: Comprehensive 6-flow system datapath and control traces authored in `processor_documentation/audit/system_datapath_traces.md`.

### [US-19] [PASSED] Phase 4: Root-Cause Analysis of Documentation Discrepancies (D01–D14)
- **Scope**: Execute exhaustive audit against the 14 mandatory audit targets: D01 (Active Pipeline Configuration), D02 (Crossbar Routing & Slave Mapping), D03 (Cache Hierarchy), D04 (Top-Level Integration Boundaries), D05 (Load/Store Unit FSM), D06 (Multi-Core Performance), D07 (Reset & RoT Boot), D08 (Unmapped Apertures & DECERR), D09 (Peripheral Bus Bridging), D10 (Interrupt Architecture), D11 (DDR4 Controller & PHY), D12 (Video Pipeline), D13 (Storage Subsystems), D14 (Clock Domains & CDC).
- **Acceptance Criteria & Verification Status**: Complete `discrepancy_register.md` and `claim_to_evidence_matrix.md` updated with exact Verilog RTL citations and zero derogatory labels.

### [US-20] [PASSED] Phase 5: Specification Sheet Audit
- **Scope**: Reconstruct Chapter 2 (`section_01_spec_sheet.md`) so every parameter, table, and electrical specification cites an exact RTL source or reproducible simulation log. Zero unverified claims.
- **Acceptance Criteria & Verification Status**: 100% of specification values grounded in Verilog RTL or simulation data. All legacy "standalone IP" phrases purged across all 10 section files.

### [US-21] [PASSED] Phase 6: Complete Diagram Reconstruction & 9-Pass Self-Improving Loop
- **Scope**: Re-verify and maintain all 40 Texas Instruments TMS320C6454-standard CAD vector diagrams (`figures/*.svg`). Execute the 9-pass self-improving loop for every diagram. Maintain Figure 1-0 A1 Master Blueprint.
- **Acceptance Criteria & Verification Status**: Automated linter (`lint_cad_diagrams.py`) passed 40/40 figures with 0 errors and 0 warnings. Standalone A1 Poster PDF (`TITAN_X_Master_Architecture_Poster_A1.pdf`) and 300 DPI high-resolution PNG (`TITAN_X_Master_Architecture_Poster_A1_300dpi.png`, 3.7MB) generated and delivered to Downloads.

### [US-22] [PASSED] Phase 7: Technical Handbook Dual-Depth Re-Authoring & Multi-Format Parity
- **Scope**: Update Sections 00 through 09 of the Master Technical Handbook applying the dual-depth model (beginner intuitive summary + senior VLSI engineering rigor). Recompile publication PDF via Chrome DevTools Protocol and fully justified Word `.docx` with seamless headers/footers.
- **Acceptance Criteria & Verification Status**: Master PDF compiled (79 pages, 7.88 MB, SHA-256 `bfbb71bd...`) and delivered to `/home/anupam-sarashwat/Downloads/TITAN_X_Technical_Handbook.pdf`. Master Word Document compiled (10.17 MB, 661 paragraphs with 100% full justification, 181 tables, seamless table-free header/footer banners) and delivered to `/home/anupam-sarashwat/Downloads/TITAN_X_Technical_Handbook.docx`.

### [US-23] [PASSED] Phase 8: Automated Validation, Regression & Release Packaging
- **Scope**: Execute automated consistency checks, linting, verify SHA-256 checksums, assemble release package in `processor_documentation/release/`, and author `final_qa_report.md`.
- **Acceptance Criteria & Verification Status**: 15/15 release deliverables verified, `checksums.md` published with SHA-256 hashes, `final_qa_report.md` signed off with 100% PASS rating.

