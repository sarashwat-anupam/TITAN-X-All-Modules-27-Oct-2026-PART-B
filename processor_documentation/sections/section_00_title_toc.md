# SMVDU TITAN-X SoC Technical Handbook
## Architectural Specification, RTL Implementation, Verification Evidence & Integration Manual

---

**Document ID:** SMVDU-TITAN-X-DS-2026-REV3  
**Classification:** Technical Reference Manual / Open-Silicon Publication  
**Author:** Shri Mata Vaishno Devi University (SMVDU) SoC Design & Verification Engineering Team  
**Target RTL Baseline:** `TITAN-X-All-Modules-27-Oct-2026-PART-B` (Branch `main`, Commit Clean)  
**Publication Date:** October 28, 2026  
**License:** CERN-OHL-W / Apache 2.0 Open Hardware  

---

### Executive Summary

The **SMVDU TITAN-X SoC** is a 64-bit multi-core heterogeneous system-on-chip architected for high-performance edge computing, secure industrial automation, and vision intelligence. Fabricated on an open-source standard cell target (SkyWater 130nm / TSMC 180nm macros), TITAN-X integrates four 64-bit RISC-V application cores (`RV64GC`) with an independent security monitor core (`RV64IMAC`), coupled through a non-blocking 15-Master x 9-Slave AXI4 crossbar switch matrix.

The architecture features a multi-tiered coherent memory hierarchy comprising 32KB L1 instruction and data caches per core, a unified 2MB 4-way set-associative L2 cache with directory-based snoop filtering, and a high-throughput DDR4-2400 memory controller with bank-conflict-aware scheduling. Peripherals encompass dual Gigabit Ethernet, PCI Express Gen2 x1, USB 2.0 On-The-Go, MIPI CSI-2 4-lane camera receiver, real-time image signal processor (ISP), and 1080p60 HDMI 1.4 TMDS transmitter. Hardware root-of-trust security is established through an autonomous cryptographic enclave executing hardware AES-256, SHA-256, ECDSA P-256 signature verification, and NIST SP 800-90A random bit generation.

This Technical Handbook serves as the authoritative, definitive reference for the microprocessor. Every architectural parameter, timing diagram, register map, finite-state machine, and datapath equation presented herein is extracted directly from the 71 verified synthesizable RTL modules and backed by 110 self-checking testbenches, formal Z3 proofs, and UVM constrained-random suites.

---

### Table of Contents

- **Part I: Processor Specification Sheet**
  - 1.1 Microarchitectural Overview & Silicon Target
  - 1.2 Absolute Maximum Ratings & Operating Envelopes
  - 1.3 Target Clock Frequencies & Multi-Domain Clock Trees
  - 1.4 Power-Domain Architecture & Clock Gating Efficiency
  - 1.5 Microarchitecture Status & Verification Closure Matrix
- **Part II: Chip Architecture**
  - 2.1 Top-Level SoC Block Diagram & Hierarchy
  - 2.2 Heterogeneous Multi-Core Cluster (4x RV64GC + 1x RV64IMAC)
  - 2.3 Non-Blocking 15x9 AXI4 Interconnect Switch Fabric
  - 2.4 Complete System Memory Aperture & Peripheral Address Map
  - 2.5 Clock, Reset & Power Management Infrastructure
- **Part III: RTL Design and Major Module Explanations**
  - 3.1 Standardized 9-Part Documentation Architecture
  - 3.2 CPU Frontend Subsystem (`rv_fetch`, `rv_decode`, `rv_icache`, `rv_bpu`)
  - 3.3 CPU Backend Execution & Memory Subsystem (`rv_execute`, `rv_mem`, `rv_writeback`, `rv_regfile`, `rv_csr`, `rv_dcache`, `rv_fpu`)
  - 3.4 Virtual Memory & Security Management (`rv_mmu`, `rv_tlb`, `rv_ptw`, `rv_pmp`)
  - 3.5 Interrupt Architecture & Telemetry (`clint`, `plic`, `rv_debug`, `rv_monitor_core`)
  - 3.6 Memory & DDR4 Subsystem (`l2_cache_top`, `l2_cache_ctrl`, `l2_tag_array`, `l2_data_array`, `l2_snoop_filter`, `ddr_ctrl_top`, `ddr_scheduler`, `ddr_phy_if`)
  - 3.7 Interconnect & Bridge Fabric (`axi4_crossbar`, `apb_bridge`, `axi4_to_ahb`, `ahb_to_apb`, `qos_controller`, `mpu`, `mmu_arbiter`, `axi4_burst_to_lite`)
  - 3.8 Industrial Peripherals, Video & Cryptographic Enclave
- **Part IV: Datapath and Control-Path Architecture**
  - 4.1 64-bit Integer ALU & Arithmetic Datapath
  - 4.2 Barrel Shifter & Multi-Cycle Multiply/Divide Logic
  - 4.3 Double-Precision IEEE 754 Floating-Point Datapath
  - 4.4 Instruction Decode Multiplexer Select Truth Tables
- **Part V: Instruction Set and Execution**
  - 5.1 RV64GC Base and Extension Instruction Coverage
  - 5.2 Cycle-Accurate Instruction Latency & Throughput Table
  - 5.3 Privileged Machine & Supervisor CSR Register Files
- **Part VI: Finite-State Machines and Control Sequencing**
  - 6.1 Comprehensive FSM Inventory & State Encodings
  - 6.2 Instruction Fetch & Cache Refill State Sequences
  - 6.3 L2 Coherency & Snooping FSMs
  - 6.4 DDR4 SDRAM Command Scheduler 8-Bank State Engines
  - 6.5 Peripheral & Bridge FSM State Transitions
- **Part VII: Pipelining and Hazard Management**
  - 7.1 Classical 5-Stage In-Order Pipeline Organization
  - 7.2 Data Hazard Detection & Triple-Bypass Forwarding Network
  - 7.3 Load-Use Interlocks & Structural Multiplier Stalls
  - 7.4 Branch Prediction Mispredict Penalty & Pipeline Flush Sequencing
- **Part VIII: Reset, Boot, Interrupts, and Exceptions**
  - 8.1 Power-On Reset Deassertion Sequencing & Clock Domain Handshake
  - 8.2 Hardware Root-of-Trust Secure Boot & BootROM Zero-Stage Loader
  - 8.3 Core-Local Interruptor (CLINT) Real-Time Timer & IPI
  - 8.4 Platform-Level Interrupt Controller (PLIC) Multi-Core Arbitration
  - 8.5 Trap Entry, Exception Vectoring & MRET State Restoration
- **Part IX: Memory, Interconnect, Cache, and Coherency**
  - 9.1 L1 Harvard Cache Subsystem (32KB I-Cache / 32KB D-Cache)
  - 9.2 Shared Unified 2MB L2 Cache Architecture
  - 9.3 Directory-Based Hardware Snoop Filter & MESI Protocol
  - 9.4 High-Speed Multi-Bank DDR4 Controller & DFI 4.0 Interface
  - 9.5 APB4 Peripheral Subsystem Decoding Matrix
- **Part X: Other Important Functional Units**
  - 10.1 Hardware Cryptographic Accelerators (AES-256, SHA-256, ECDSA, TRNG, DRBG)
  - 10.2 High-Definition Video Pipeline (MIPI CSI-2, ISP Engine, VDMA, HDMI TMDS)
  - 10.3 High-Speed Serial Interfaces (Gigabit Ethernet, PCIe Gen2, USB 2.0 OTG)
- **Part XI: Verification Architecture and Evidence**
  - 11.1 Multi-Tier Verification Methodology & 110 Testbench Suite
  - 11.2 Formal Property Verification (SymbiYosys / Z3 SMT2 Bounded Proofs)
  - 11.3 Universal Verification Methodology (UVM) Constrained-Random Environment
  - 11.4 Power-Aware & Code Coverage Closure Analysis (>77.4% Line Coverage)
  - 11.5 Architectural Code Review Audit (Defect Register & Tape-Out Mitigation)
- **Part XII: Cross-Referenced Operational Walkthroughs**
  - 12.1 Cold-Boot to DDR4 Kernel Handoff Execution Trace
  - 12.2 L1 Cache Miss, L2 Cache Hit & Line Refill Cycle Trace
  - 12.3 External Peripheral Interrupt Servicing, Claim & Completion Flow
  - 12.4 Continuous Video Streaming & Framebuffer DDR4 Swapping Trace
- **Part XIII: Appendices and Reference Material**
  - 13.1 Complete 71-Module RTL Directory & Source Glossary
  - 13.2 Full Top-Level Pinout & Electrical Signal Dictionary
  - 13.3 Peripheral Address Aperture & Register Address Dictionary
- **Part XIV: Diagram Engineering Requirements**
  - 14.1 Mermaid Architecture & Vector Graphic Palette Tokens
  - 14.2 Structural Legend & Bus Syntax Notation
- **Part XV: Document Quality, Format, and Deliverables**
  - 15.1 Commercial Datasheet Typography & Layout Standard
  - 15.2 Deliverables File Manifest
- **Part XVI: Quality Assurance and Completion Criteria**
  - 16.1 10-Point Technical Handbook Sign-off Checklist
