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

### Executive Summary

The **SMVDU TITAN-X SoC** is a 64-bit multi-core heterogeneous RISC-V system-on-chip architected for embedded industrial control, edge communications, and vision processing. This Technical Reference Manual documents the actual implemented synthesizable RTL baseline across 71 Verilog modules, distinguishing between modules integrated into the monolithic SoC top-level (`titan_x_top.v`) and standalone leaf IP modules verified in isolation.

The monolithic SoC baseline integrates:
- **Heterogeneous Compute Cluster**: 4x 64-bit RISC-V application cores (`rv_core_top`) executing the **RV64IM + Zicsr** instruction set, alongside 1x dedicated security and power monitor core (`rv_monitor_core`) executing **RV64IMAC**. Cores interface to the system interconnect as direct, uncached AXI4 masters.
- **System Interconnect**: A non-blocking 15-Master x 9-Slave AXI4 crossbar switch matrix (`axi4_crossbar`), with active address routing to DDR4 SDRAM (`0x8000_0000`), APB Peripherals (`0x4000_0000`), and on-chip BootROM (`0x1000_0000`). Unmapped slave slots (Slaves 3–8) are secured by internal hardware DECERR responders.
- **DDR4 Memory Controller**: High-throughput memory controller (`ddr_ctrl_top`) with bank-conflict-aware command scheduling (`ddr_scheduler`) and physical interface (`ddr_phy_if`).
- **Interrupt Infrastructure**: Platform-Level Interrupt Controller (`plic`) arbitrating 186 external interrupt lines across 10 target contexts (5 harts x Machine & Supervisor modes), with core timer interrupts driven by the Real-Time Clock (`rtc`).
- **Integrated Peripherals & Accelerators**: 5x 16550 UARTs, 2x Bosch CAN 2.0B controllers, Gigabit Ethernet MAC (`gem_ethernet`), PCI Express Gen2 x1 endpoint (`pcie_top`), USB 2.0 OTG (`usb_otg`), hardware AES cipher engine, DRBG random bit generator, Secure Boot authenticator (`secure_boot`), MIPI CSI-2 RX, ISP pipeline, and HDMI 1.4 TMDS transmitter.
- **Standalone Subsystem IP Library**: The repository further contains 25 standalone, unit-verified IP modules—including 32KB L1 instruction and data caches, Sv39 virtual memory MMU/TLB/PTW, 16-region PMP, IEEE 754 double-precision FPU, Gshare branch predictor, Core-Local Interruptor (CLINT), Video DMA (VDMA), and storage controllers (QSPI, eMMC)—which are fully verified via self-checking testbenches and documented herein for system integration.

---

### Table of Contents

- **Part I: Processor Specification Sheet**
  - 1.1 Microarchitectural Overview & Implementation Baseline
  - 1.2 Evidence Classification & Specification Matrix (Confirmed vs. Targets)
  - 1.3 System Clocking & Multi-Domain Clock Infrastructure
  - 1.4 Power-Aware Architecture & Clock Gating Cell Analysis
- **Part II: Chip Architecture & Interconnect Topology**
  - 2.1 Monolithic SoC Top-Level Hierarchy (`titan_x_top`)
  - 2.2 Heterogeneous Multi-Core Processing Cluster (Harts 0..4)
  - 2.3 Non-Blocking 15x9 AXI4 Interconnect Switch Matrix
  - 2.4 Authoritative System Memory Aperture & Peripheral Address Map
  - 2.5 Reset Distribution Tree & Boot Sequencing
- **Part III: CPU Core Architecture & Pipeline Execution**
  - 3.1 5-Stage In-Order Pipeline Organization (`rv_core_top`)
  - 3.2 Instruction Fetch Unit (`rv_fetch`) & AXI4-Lite Handshake
  - 3.3 Instruction Decode Unit (`rv_decode`) & Register File (`rv_regfile`)
  - 3.4 Execution Unit (`rv_execute`), ALU & Arithmetic Datapath
  - 3.5 Radix-4 Multiplier & 64-Cycle Restoring Divider
  - 3.6 Memory Stage (`rv_mem`) & Architectural Writeback (`rv_writeback`)
  - 3.7 Data Forwarding Networks & Hazard Interlock Resolution
  - 3.8 Privileged Control & Status Register Unit (`rv_csr`)
- **Part IV: Interrupt Architecture & Exception Handling**
  - 4.1 Platform-Level Interrupt Controller (`plic`) Multi-Core Routing
  - 4.2 Real-Time Clock (`rtc`) & Timer Interrupt Delivery
  - 4.3 Trap Entry, Vectoring (`mtvec`), and Return (`mret`) Flow
- **Part V: Memory Hierarchy & Interconnect Subsystems**
  - 5.1 AXI4 Crossbar Architecture, Arbitration & DECERR Handling
  - 5.2 AXI-to-AHB & APB Peripheral Bridge Subsystem
  - 5.3 DDR4 Memory Controller (`ddr_ctrl_top`) & Bank Scheduler
  - 5.4 Standalone Cache Architecture (`rv_icache`, `rv_dcache`, `l2_cache_top`)
- **Part VI: Integrated Communications, Video & Security Peripherals**
  - 6.1 Industrial Serial Peripherals (UART 0..4, CAN 0..1)
  - 6.2 High-Speed Networking & Expansion (GbE MAC, PCIe Gen2, USB 2.0)
  - 6.3 Hardware Root-of-Trust & Cryptographic Enclave (Secure Boot, AES, DRBG)
  - 6.4 Real-Time Vision & Display Pipeline (MIPI CSI-2, ISP, HDMI)
- **Part VII: Standalone Subsystem IP Catalog**
  - 7.1 Virtual Memory Subsystem (Sv39 MMU, 64-Entry TLB, 3-Level PTW)
  - 7.2 Physical Memory Protection (`rv_pmp`)
  - 7.3 Double-Precision Floating-Point Unit (`rv_fpu`)
  - 7.4 Branch Prediction Unit (`rv_bpu`)
  - 7.5 Core-Local Interruptor (`clint`)
  - 7.6 Video Direct Memory Access (`vdma`) & Storage Controllers (`mmc`, `qspi`)
- **Part VIII: Verification Evidence & Test Traceability**
  - 8.1 Multi-Tier Verification Methodology
  - 8.2 Directed Simulation Suite (109 Unit TBs & SoC Integration)
  - 8.3 Formal Property Verification (SymbiYosys / Z3 SMT-BMC Proofs)
  - 8.4 UVM Constrained-Random Interconnect Environment
  - 8.5 Verilator Code Coverage Closure Analysis (>77.4% Line Coverage)
  - 8.6 Authentic Multi-Core Firmware Boot Benchmark & Contention Analysis
- **Part IX: Appendices & Engineering Reference**
  - 9.1 Complete 71-Module RTL Directory & Source Glossary
  - 9.2 Full Top-Level Pinout & Electrical Signal Reference (34 Pins)
  - 9.3 Quality Assurance & Verification Traceability Matrix
