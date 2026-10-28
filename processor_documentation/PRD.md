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
