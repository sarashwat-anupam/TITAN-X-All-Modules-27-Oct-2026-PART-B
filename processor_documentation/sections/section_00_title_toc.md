# SMVDU TITAN-X SoC Technical Handbook
## Verified Architecture, RTL Implementation, Verification Evidence & Subsystem Integration Manual

---

**Document ID:** SMVDU-TITAN-X-TRM-2026-REV4  
**Classification:** Engineering Technical Reference Manual  
**Author:** Shri Mata Vaishno Devi University (SMVDU) SoC Design & Verification Engineering Team  
**RTL Baseline:** `TITAN-X-All-Modules-27-Oct-2026-PART-B` (Branch `main`, Commit `08c2613`)  
**Publication Date:** October 28, 2026  
**Document Status:** Rebuilt from Ground-Truth RTL Evidence  

---

### Reference-Driven Documentation Methodology

To achieve commercial-grade rigor and visual clarity, this Technical Reference Manual is architected using best-in-class documentation patterns synthesized from four authoritative semiconductor and verification reference standards:
1. **Texas Instruments TMS320C6454 DSP Datasheet (SPRS311I)**: Inspires high-density 2-column feature overviews, exhaustive terminal functions tables (Name, No, Type, Pull, Description), memory map aperture tables, and bitfield register mapping conventions.
2. **Wolfspeed CAB450M12XM3 SiC Module Datasheet (Rev 2)**: Inspires parameter qualification matrices with explicit test conditions, consistent 2-column chart grids, and transparent timing definitions.
3. **NEORV32 RISC-V Processor Datasheet**: Inspires the standardized 8-part module header format, instruction cycle timing tables, CSR catalog structure, and standalone IP integration disclosures.
4. **Full DV Engineer Workflow Methodology**: Inspires the end-to-end 8-stage verification tracking flow linking specification analysis directly to SVA assertions, UVM scoreboards, code coverage closure, and silicon sign-off.

```
+-------------------------------------------------------------------------------------------------------+
|                                  SEMICONDUCTOR COLOR SEMANTICS LEGEND                                 |
+------------------------+-------------+----------------------------------------------------------------+
| Functional Domain      | Hex Color   | Meaning / Wire Usage                                           |
+------------------------+-------------+----------------------------------------------------------------+
| Primary Core Datapath  | #1d4ed8     | Main instruction and data computation lines (64-bit buses)    |
| Control & Handshake    | #334155     | Pipeline valid/ready strobes, enable flags, and control words  |
| System Clocks          | #be123c     | Clock domain distribution (clk, ddr_ck, eth_tx_clk)           |
| Resets & Flushes       | #d97706     | Active-low reset trees (rst_n, core_rst_n) and flushes        |
| Interrupts & Traps     | #7c3aed     | PLIC interrupt requests, timer IRQs, and trap vectors          |
| Verified / Active Path | #16a34a     | Confirmed active hardware, passing tests, valid data beats     |
| Unconnected / DECERR   | #dc2626     | Unmapped address ranges, bus error responders, tied-off ports  |
| Standalone IP Library  | #64748b     | Verified standalone IP modules not wired into top baseline     |
+------------------------+-------------+----------------------------------------------------------------+
```

---

### Six-Level Engineering Verification Taxonomy

Every specification, frequency, register, and bus port in this manual is classified according to the following authoritative taxonomy:
- **[RTL-confirmed]**: Directly verified against synthesizable Verilog source code in the repository.
- **[Verification-confirmed]**: Directly proven through simulation waveforms, regression logs, formal proofs, or UVM scoreboards.
- **[Tool-reported]**: Derived from EDA tool execution (e.g., Yosys synthesis logs, Verilator coverage reports).
- **[Target or assumption]**: Architectural goal, target clock envelope, or simulation testbench model parameter.
- **[Unverified]**: Implemented in RTL but lacking complete verification coverage closure or formal proofs.
- **[Not implemented]**: Standalone IP or architectural feature not integrated into the top-level SoC baseline.

---

### Executive Summary

The **SMVDU TITAN-X SoC** is a 64-bit multi-core heterogeneous RISC-V system-on-chip architected for embedded industrial control, edge communications, and vision processing. This Technical Reference Manual documents the actual implemented synthesizable RTL baseline across 71 Verilog modules, distinguishing between modules integrated into the monolithic SoC top-level (`titan_x_top.v`) and standalone leaf IP modules verified in isolation.

The monolithic SoC baseline integrates:
- **Heterogeneous Compute Cluster**: 4x 64-bit RISC-V application cores (`rv_core_top`) executing the **RV64IM + Zicsr** instruction set, alongside 1x dedicated security and power monitor core (`rv_monitor_core`) executing **RV64IMAC**. Cores interface to the system interconnect as direct, uncached AXI4 masters.
- **System Interconnect**: A non-blocking 15-Master x 9-Slave AXI4 crossbar switch matrix (`axi4_crossbar`), with active address routing to DDR4 SDRAM (`0x8000_0000`), APB Peripherals (`0x4000_0000`), and on-chip BootROM (`0x1000_0000`). Unmapped slave slots (Slaves 3–8) are secured by internal hardware DECERR responders returning `2'b11` and `0xDEAD_DEAD_DEAD_DEAD`.
- **DDR4 Memory Controller**: High-throughput memory controller (`ddr_ctrl_top`) with bank-conflict-aware command scheduling (`ddr_scheduler`) and physical interface (`ddr_phy_if`).
- **Interrupt Infrastructure**: Platform-Level Interrupt Controller (`plic`) arbitrating 186 external interrupt lines across 10 target contexts (5 harts x Machine & Supervisor modes), with core timer interrupts driven by the Real-Time Clock (`rtc`).
- **Integrated Peripherals & Accelerators**: 5x 16550 UARTs, 2x Bosch CAN 2.0B controllers, Gigabit Ethernet MAC (`gem_ethernet`), PCI Express Gen2 x1 endpoint (`pcie_top`), USB 2.0 OTG (`usb_otg`), hardware AES cipher engine, DRBG random bit generator, Secure Boot authenticator (`secure_boot`), MIPI CSI-2 RX, ISP pipeline, and HDMI 1.4 TMDS transmitter.
- **Standalone Subsystem IP Library**: The repository further contains 25 standalone, unit-verified IP modules—including 32KB L1 instruction and data caches, Sv39 virtual memory MMU/TLB/PTW, 16-region PMP, IEEE 754 double-precision FPU, Gshare branch predictor, Core-Local Interruptor (CLINT), Video DMA (VDMA), and storage controllers (QSPI, eMMC)—which are fully verified via self-checking testbenches and documented herein for system integration.

---

### Table of Contents

- **Part I: Processor Specification Sheet**
  - 1.1 Microarchitectural Overview & Implementation Baseline
  - 1.2 Evidence Classification & Specification Matrix (Confirmed vs. Targets)
  - 1.3 Target Operating Conditions & Electrical Assumptions
  - 1.4 System Clocking & Multi-Domain Clock Infrastructure
  - 1.5 Power-Aware Architecture & Clock Gating Cell (ICGX4) Analysis
- **Part II: Chip Architecture & Interconnect Topology**
  - 2.1 Monolithic SoC Top-Level Hierarchy (`titan_x_top`) [FIG-01]
  - 2.2 Heterogeneous Multi-Core Processing Cluster (Harts 0..4) [FIG-02]
  - 2.3 Non-Blocking 15x9 AXI4 Interconnect Switch Matrix
  - 2.4 Authoritative System Memory Aperture & 17-Peripheral APB Map
  - 2.5 Reset Distribution Tree & Boot Sequencing
- **Part III: CPU Core Architecture & Pipeline Execution**
  - 3.1 5-Stage In-Order Pipeline Organization (`rv_core_top`) [FIG-03]
  - 3.2 Instruction Fetch Unit (`rv_fetch`) & AXI4-Lite Handshake [FIG-04]
  - 3.3 Instruction Decode Unit (`rv_decode`) & Register File (`rv_regfile`) [FIG-05]
  - 3.4 Execution Unit (`rv_execute`), ALU & Arithmetic Datapath [FIG-06]
  - 3.5 Radix-4 Multiplier & 64-Cycle Restoring Divider [FIG-08]
  - 3.6 Memory Stage (`rv_mem`) & Architectural Writeback (`rv_writeback`)
  - 3.7 Data Forwarding Networks & Hazard Interlock Resolution [FIG-07]
  - 3.8 Privileged Control & Status Register Unit (`rv_csr`)
- **Part IV: Interrupt Architecture & Exception Handling**
  - 4.1 Platform-Level Interrupt Controller (`plic`) Multi-Core Routing [FIG-09]
  - 4.2 Real-Time Clock (`rtc`) & Timer Interrupt Delivery [FIG-10]
  - 4.3 Trap Entry Flow, Vectoring (`mtvec`), and Return (`mret`) [FIG-11]
- **Part V: Memory Hierarchy & Interconnect Subsystems**
  - 5.1 AXI4 Crossbar Architecture, Arbitration & DECERR Handling
  - 5.2 AXI-to-AHB & APB Peripheral Bridge Subsystem
  - 5.3 DDR4 Memory Controller (`ddr_ctrl_top`) & Bank Scheduler [FIG-12]
  - 5.4 Standalone Cache Architecture Disclosure (`rv_icache`, `rv_dcache`, `l2_cache_top`) [FIG-13]
- **Part VI: Integrated Communications, Video & Security Peripherals**
  - 6.1 Industrial Serial Peripherals (UART 0..4, CAN 0..1)
  - 6.2 High-Speed Networking & Expansion (GbE MAC, PCIe Gen2, USB 2.0)
  - 6.3 Hardware Root-of-Trust & Cryptographic Enclave [FIG-14]
  - 6.4 Real-Time Vision & Display Pipeline (MIPI CSI-2, ISP, HDMI) [FIG-15]
- **Part VII: Standalone Subsystem IP Catalog**
  - 7.1 Virtual Memory Subsystem (Sv39 MMU, 64-Entry TLB, 3-Level PTW) [FIG-16]
  - 7.2 Physical Memory Protection (`rv_pmp`)
  - 7.3 Double-Precision Floating-Point Unit (`rv_fpu`)
  - 7.4 Branch Prediction Unit (`rv_bpu`)
  - 7.5 Core-Local Interruptor (`clint`)
  - 7.6 Video Direct Memory Access (`vdma`) & Storage Controllers (`mmc`, `qspi`)
  - 7.7 Repository Integration Roadmap for Future SoC Revisions
- **Part VIII: Verification Evidence & Test Traceability**
  - 8.1 Multi-Tier Verification Methodology (End-to-End 8-Phase Flow) [FIG-17]
  - 8.2 Directed Simulation Suite (109 Unit TBs & 29/29 SoC Integration Tests)
  - 8.3 Formal Property Verification (SymbiYosys / Z3 SMT-BMC Proofs)
  - 8.4 UVM Constrained-Random Interconnect Environment
  - 8.5 Verilator Code Coverage Closure Analysis (>77.4% Line Coverage)
  - 8.6 Authentic Multi-Core Firmware Boot Benchmark & Contention Analysis [FIG-18]
- **Part IX: Appendices & Engineering Reference**
  - 9.1 Complete 71-Module RTL Directory & Source Glossary
  - 9.2 Authoritative Top-Level Pinout Reference (34 Pins)
  - 9.3 Quality Assurance & Verification Traceability Matrix
