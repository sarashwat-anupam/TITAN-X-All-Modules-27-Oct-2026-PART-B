# SMVDU TITAN-X SoC Technical Handbook
## Evidence-Based Architecture Reconstruction, RTL Implementation, Verification Evidence & Subsystem Integration Manual

---

**Document ID:** SMVDU-TITAN-X-TRM-2026-REV5  
**Institution:** School of Electronics & Communication, Shri Mata Vaishno Devi University, Katra  
**Microprocessor:** SMVDU TITAN X / 5-Core • 64-bit Microprocessor  
**Document Title:** Technical Handbook — Evidence-Based Architecture Reconstruction, RTL Implementation, Verification Evidence & Subsystem Integration Manual  
**Student Engineering Team:**  
- Anupam Sarashwat (23BEC014)  
- Harsh Mishra (23BEC027)  
- Om Kumar (23BEC038)  
**RTL Baseline:** `TITAN-X-All-Modules-27-Oct-2026-PART-B` (Branch `main`, Commit `5cb7910`) & `SMVDU_TITAN_X_RTL_to_GDS`  
**Publication Date:** October 30, 2026  
**Document Status:** Rebuilt from Ground-Truth Synthesizable RTL & Verification Telemetry  

---

### Reference-Driven Documentation Methodology

To achieve commercial-grade rigor and visual clarity, this Technical Reference Manual is architected using best-in-class documentation patterns synthesized from four authoritative semiconductor and verification reference standards:
1. **Texas Instruments TMS320C6454 DSP Datasheet (SPRS311I)**: Inspires high-density feature overviews, exhaustive terminal functions tables (Name, No, Type, Pull, Description), memory map aperture tables, and bitfield register mapping conventions.
2. **The NEORV32 RISC-V Processor Datasheet (Dipl.-Ing. Stephan Nolting)**: Inspires the standardized 5-part beginner-to-expert heading format (Sentence, Problem, Operation, Hardware, Evidence), instruction cycle timing tables, register catalogs, and standalone IP integration disclosures.
3. **Chipyard RISC-V SoC Architecture & Framework Analysis**: Inspires the heterogeneous multi-core cluster topology, independent 5-channel AXI4 interconnect crossbar analysis, inclusive L2 cache MESI snooping, and DECERR error-containment architecture.
4. **Wolfspeed CAB450M12XM3 & TI AM26LS32AI Standards**: Inspire rigorous parameter qualification matrices, formal timing delay symbols ($t_{su}$, $t_h$, $t_{pd}$), and clean monochrome CAD vector schematics.

---

### Semiconductor Color Semantics Legend

<table>
    <thead>
        <tr>
            <th style="width: 25%;">Functional Domain</th>
            <th style="width: 15%;">Hex Color</th>
            <th style="width: 60%;">Wire Usage & Architectural Significance</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td><strong>Primary Core Datapath</strong></td>
            <td><code>#1d4ed8</code> (Blue)</td>
            <td>Main instruction and data computation lines (64-bit buses, ALU operands, register file read/write).</td>
        </tr>
        <tr>
            <td><strong>Control & Handshake</strong></td>
            <td><code>#334155</code> (Slate)</td>
            <td>Pipeline valid/ready strobes, enable flags, hazard interlock signals, and decoder control words.</td>
        </tr>
        <tr>
            <td><strong>System Clocks</strong></td>
            <td><code>#be123c</code> (Rose)</td>
            <td>Clock domain distribution (<code>clk</code> 100 MHz, <code>ddr_ck_p/n</code> differential clock, pixel clock).</td>
        </tr>
        <tr>
            <td><strong>Resets & Flushes</strong></td>
            <td><code>#d97706</code> (Amber)</td>
            <td>Active-low asynchronous assertion / synchronous release reset trees (<code>rst_n</code>, <code>core_rst_n</code>).</td>
        </tr>
        <tr>
            <td><strong>Interrupts & Traps</strong></td>
            <td><code>#7c3aed</code> (Violet)</td>
            <td>PLIC external interrupt lines (186 sources), RTC core timer IRQs, and trap vector vectors.</td>
        </tr>
        <tr>
            <td><strong>Verified / Active Path</strong></td>
            <td><code>#16a34a</code> (Green)</td>
            <td>Active hardware paths in top datapath, passing testbenches, and valid data transfers.</td>
        </tr>
        <tr>
            <td><strong>DECERR / Tie-Off</strong></td>
            <td><code>#dc2626</code> (Red)</td>
            <td>Unmapped address apertures routing to DECERR error generators and quiet idle tie-offs.</td>
        </tr>
        <tr>
            <td><strong>Standalone IP Library</strong></td>
            <td><code>#64748b</code> (Gray)</td>
            <td>Verified standalone IP modules in repository not connected to default monolithic top datapath.</td>
        </tr>
    </tbody>
</table>

---

### Eight-Level Engineering Verification Taxonomy

Every specification, frequency, register, bus port, and architectural block in this manual is audited and categorized according to the following 8 explicit evidence classifications:
- **`[RTL-confirmed]`**: Directly verified against synthesizable Verilog source code in the repository (`titan_x_top.v`, `rv_core_top.v`, `axi4_crossbar.v`, `ddr_ctrl_top.v`).
- **`[Elaboration-confirmed]`**: Port mapping, parameter resolution, and hierarchy connectivity verified in top-level netlist instantiation.
- **`[Verif-confirmed]`**: Formally verified or simulated with passing testbench regression logs, VCD telemetry waveforms, or GTKWave captures.
- **`[Tool-reported]`**: Derived from automated EDA tool analysis (Yosys synthesis area reports, Verilator lint checks, STA reports).
- **`[Externally documented]`**: Sourced from documented industry datasheets, standard cell specifications, or protocol manuals.
- **`[Target / Assump.]`**: Architectural target parameter, design assumption, or testbench simulation model parameter.
- **`[Unverified]`**: Synthesizable RTL exists in the repository, but lacks regression testbench coverage or is unintegrated into top-level datapath.
- **`[Contradicted]`**: Architectural claim contradicted or superseded by the frozen synthesizable RTL baseline.

---

### Executive Summary

The **SMVDU TITAN-X SoC** is a 64-bit multi-core heterogeneous RISC-V system-on-chip architected for embedded industrial control, edge communications, and vision processing. Designed at Shri Mata Vaishno Devi University (SMVDU), the processor combines general-purpose application cores with dedicated cryptographic security hardware, an in-tree DDR4 SDRAM memory controller, and comprehensive on-chip peripheral connectivity.

This Technical Reference Manual documents the actual implemented synthesizable RTL baseline across 72 Verilog modules, distinguishing between modules integrated into the monolithic SoC top-level (`titan_x_top.v`) and standalone leaf IP modules verified in isolation.

The monolithic SoC baseline integrates:
- **Heterogeneous Compute Cluster**: 4x 64-bit RISC-V application cores (`rv_core_top`) executing the **RV64IM + Zicsr** instruction set, alongside 1x dedicated security and power monitor core (`rv_monitor_core`) executing **RV64IMAC**. Cores interface to the system interconnect as direct, uncached AXI4 masters.
- **System Interconnect**: A non-blocking 15-Master x 9-Slave AXI4 crossbar switch matrix (`axi4_crossbar`), with active address routing to DDR4 SDRAM (2GB, `0x8000_0000`–`0xFFFF_FFFF`), APB Peripherals (`0x4000_0000`–`0x4FFF_FFFF`), and on-chip BootROM (`0x1000_0000`–`0x1FFF_FFFF`). Unused slave slots (Slave 3 L2 aperture and Slaves 4–8) are secured by internal hardware DECERR responders returning `2b11` and `64hDEAD_DEAD_DEAD_DEAD`.
- **DDR4 Memory Controller**: High-throughput memory controller (`ddr_ctrl_top`) with bank-conflict-aware command scheduling (`ddr_scheduler`) and physical interface (`ddr_phy_if`).
- **Interrupt Infrastructure**: Platform-Level Interrupt Controller (`plic`) arbitrating 186 external interrupt lines across 10 target contexts (5 harts x Machine & Supervisor modes), with core timer interrupts driven by the Real-Time Clock (`rtc`).
- **Integrated Peripherals & Accelerators**: 5x 16550 UARTs, 2x Bosch CAN 2.0B controllers, Gigabit Ethernet MAC (`gem_ethernet`), PCI Express Gen2 x1 endpoint (`pcie_top`), USB 2.0 OTG (`usb_otg`), hardware AES cipher engine, DRBG random bit generator, Secure Boot authenticator (`secure_boot`), MIPI CSI-2 RX, ISP pipeline, and HDMI 1.4 TMDS transmitter.
- **Standalone Subsystem IP Library**: The repository further contains 25 standalone, unit-verified IP modules—including 2MB 16-way shared L2 cache ($4 \times 512$ KB banks), 32KB L1 instruction and data caches, Sv39 virtual memory MMU/TLB/PTW, 16-region PMP, IEEE 754 double-precision FPU, Gshare branch predictor, Core-Local Interruptor (CLINT), Video DMA (VDMA), and storage controllers (QSPI, eMMC)—which are fully verified via self-checking testbenches and documented herein for system integration.

---

### Table of Contents

- **Chapter 1: Understanding TITAN-X**
  - 1.0 God's-Eye Master Architectural Blueprint [FIG 1-0]
  - 1.1 What is the TITAN-X Processor?
  - 1.2 The Heterogeneous Compute Paradigm
  - 1.3 Scope, Design Status & Architectural Boundaries
  - 1.4 How to Navigate This Handbook
  - 1.5 Glossary of Essential Architecture Terms
- **Chapter 2: Hardware Specification Sheet**
  - 2.1 Executive Hardware Specification Matrix
  - 2.2 Memory Map Architecture & Address Decoding [FIG 1-1]
  - 2.3 Target Operating Conditions & Electrical Characteristics
  - 2.4 Clocking Architecture & Multi-Domain Infrastructure
  - 2.5 Low-Power Architecture & Clock Gating Cell (ICGX4)
- **Chapter 3: System Architecture & Subsystem Topology**
  - 3.1 Monolithic SoC Top-Level Hierarchy (`titan_x_top`) [FIG 2-1]
  - 3.2 Heterogeneous Multi-Core Processing Cluster (Harts 0..4) [FIG 2-2]
  - 3.3 Active vs. Standalone Subsystem Matrix & RTL Instantiation Tree [FIG 2-3]
  - 3.4 Clock Tree & Multi-Domain Clock Generation
  - 3.5 Reset Distribution Tree & Power-On Sequencing [FIG 2-4, FIG 7-1]
- **Chapter 4: RTL Design & Submodule Breakdown**
  - 4.0 CPU Core Functional Block Diagram [FIG 4-0]
  - 4.1 Instruction Fetch Unit (`rv_fetch`) & AXI4-AR Interface [FIG 4-1]
  - 4.2 Instruction Decode Unit (`rv_decode`), Immediate Extractor & Instruction Flow [FIG 4-2, FIG 4-2b]
  - 4.3 Integer Register File (`rv_regfile`) Dual-Bank Organization
  - 4.4 Execution Unit (`rv_execute`) & 64-bit ALU [FIG 4-3]
  - 4.5 Data Memory Unit (`rv_mem`) & Load/Store Execution FSM [FIG 4-4]
  - 4.6 Write-Back Stage (`rv_writeback`) & Retirement Commit
  - 4.7 Privileged CSR Control Unit (`rv_csr`)
- **Chapter 5: Datapath and Instruction Execution**
  - 5.1 5-Stage In-Order Core Pipeline Walkthrough & Cycle Timing [FIG 5-1, FIG 5-1b]
  - 5.2 Radix-4 Multiplier & 64-Cycle Restoring Divider FSM [FIG 5-2, FIG 5-2b]
  - 5.3 3-Level Operand Forwarding & Hazard Interlock Network [FIG 5-3]
  - 5.4 Control-Flow Hazards, Branch Evaluation & Pipeline Flushes
  - 5.5 Cycle-Accurate Multi-Hart Instruction Execution Profiles & Workload Timeline [FIG 5-5]
- **Chapter 6: Memory and Interconnect Subsystems**
  - 6.1 Non-Blocking 15-Master x 9-Slave AXI4 Crossbar Switch Matrix [FIG 6-1]
  - 6.2 Independent 5-Channel AXI4 Transaction Lifecycle & Interleaved Burst Timing [FIG 6-1b]
  - 6.3 Crossbar Arbitration, Master-Slave Dependency Graph & Deadlock Proof [FIG 6-1c]
  - 6.4 Synchronous APB Bridge & 17-Peripheral Address Aperture
  - 6.5 Coherent Shared L2 Cache Subsystem (2MB, 16-Way, MESI FSM) [FIG 6-2, FIG 6-2b]
  - 6.6 Synthesizable DDR4 SDRAM Controller, Bank Scheduler & Init Sequence [FIG 6-3, FIG 6-3b]
  - 6.7 Standalone Virtual Memory Translation (Sv39 MMU, TLB, PTW) [FIG 6-4]
- **Chapter 7: Boot, Reset, and Power Management**
  - 7.1 Cold Boot Hardware Reset Sequence & Reset Vector [FIG 7-1]
  - 7.2 BootROM Execution (`0x1000_0000`) & Autonomous Hardware Boot FSM [FIG 7-1b]
  - 7.3 Platform-Level Interrupt Controller (PLIC) Multi-Core Delivery [FIG 7-2]
  - 7.4 Real-Time Clock (`rtc`) 1-Bit Toggle CDC & Synchronizer Timing [FIG 7-3, FIG 7-3b]
  - 7.5 Reset Synchronization (2-FF Deassertion) & Domain Isolation
  - 7.6 Power-Aware Architecture & Dynamic Clock Suppression
- **Chapter 8: Peripherals and Additional Subsystems**
  - 8.1 Industrial Peripherals & UART 16550 Functional Architecture [FIG 8-1b]
  - 8.2 High-Speed Networking, PCIe Gen2 & Scatter-Gather DMA FSM [FIG 8-1c]
  - 8.3 High-Definition Video Pipeline (MIPI CSI-2, Bayer ISP, HDMI TMDS) [FIG 8-1]
  - 8.4 Cryptographic Security Enclave & AES-256 14-Round Encryption FSM [FIG 8-2, FIG 8-2b]
  - 8.5 Mass Storage Controllers (SD/eMMC, QSPI XIP Flash)
- **Chapter 9: Verification Methodology and Evidence**
  - 9.1 Verification Hierarchy & 7-Phase ASIC Sign-Off Pipeline [FIG 9-1]
  - 9.2 Functional & Dynamic Simulation & UVM Layered Architecture [FIG 9-1b]
  - 9.3 Formal Verification (Z3 SMT2 Proofs: Crossbar, Snoop, Fetch, RegFile)
  - 9.4 Differential Verification & RISC-V Compliance Suite
  - 9.5 SystemVerilog Assertions (SVA) & Protocol Monitors
  - 9.6 Code & Functional Coverage Analysis (>77.4% Core Coverage)
  - 9.7 Cycle-Accurate Multi-Core Performance Benchmarks & Boot Waveform Telemetry [FIG 9-2, FIG 9-2b]
  - 9.8 Power-Aware Simulation & Clock Gating Verification
- **Chapter 10: Traceability and Engineering Status**
  - 10.1 Requirements-to-Implementation Traceability Matrix
  - 10.2 Module-to-Verification Evidence Cross-Reference
  - 10.3 Known Architectural Limitations & Physical Gaps
  - 10.4 Reproduction Instructions & Simulation Execution Guide
  - 10.5 Verified Architectural Module Dossiers & CAD Schematics Index (70 Modules)
  - 10.6 Standalone Subsystem Dossiers
  - 10.7 Master Architectural & Verification Figure Index (40 Publication CAD Figures)
