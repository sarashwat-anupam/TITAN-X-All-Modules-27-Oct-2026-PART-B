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


<div style="page-break-after: always;"></div>

# Part I: Processor Specification Sheet

## 1.1 Microarchitectural Overview & Implementation Baseline

The **SMVDU TITAN-X SoC** is a 64-bit multi-core heterogeneous microprocessor system-on-chip architected for embedded industrial control, edge communications, and vision processing. Designed at Shri Mata Vaishno Devi University (SMVDU), the processor combines general-purpose application cores with dedicated cryptographic security hardware, an in-tree DDR4 SDRAM memory controller, and on-chip peripheral connectivity.

This specification sheet documents the actual synthesizable Register-Transfer Level (RTL) baseline as implemented in `/home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B` (branch `main`, commit `08c2613`). To ensure absolute engineering integrity, every parameter and feature in this document is explicitly classified according to the six-level verification taxonomy:
- **[RTL-confirmed]**: Directly verified against the synthesizable Verilog source code.
- **[Verification-confirmed]**: Directly confirmed by simulation logs, regression suites, formal proofs, or UVM testbenches.
- **[Tool-reported]**: Derived from EDA tool analysis (e.g., Yosys synthesis logs, Verilator coverage databases).
- **[Target or assumption]**: Architectural objective, electrical assumption, or testbench simulation model parameter not yet finalized in fabricated silicon.
- **[Unverified]**: Implemented in RTL but without full testbench coverage closure or formal proof.
- **[Not implemented]**: Conceptual feature or standalone IP not integrated into the top-level SoC baseline.

```
+-----------------------------------------------------------------------------------------------------------------------+
|                                           SMVDU TITAN-X HARDWARE SPECIFICATION                                        |
+------------------------------+----------------------------------------------------------------+-----------------------+
| Feature                      | Implementation Specification                                   | Verification Status   |
+------------------------------+----------------------------------------------------------------+-----------------------+
| Microprocessor ISA           | 4x Application Cores: RV64IM + Zicsr                          | [RTL-confirmed]       |
|                              | 1x Monitor Core: RV64IMAC                                      | [RTL-confirmed]       |
| Architecture Bit-Width       | 64-bit Architectural Registers, 64-bit Datapath, 64-bit AXI4   | [RTL-confirmed]       |
| Core Pipeline Depth          | 5-Stage In-Order: Fetch, Decode, Execute, Memory, Writeback    | [RTL-confirmed]       |
| Integer Register File        | 32 x 64-bit GPR (x0 hardwired to 0), 2 Read Ports, 1 Write Port| [RTL-confirmed]       |
| Arithmetic Units             | 64-bit ALU (1-cycle), Radix-4 Multiplier (3-cycle pipelined),  | [RTL-confirmed]       |
|                              | 64-cycle Bit-Serial Restoring Divider                          | [RTL-confirmed]       |
| Privilege Modes Supported    | Machine Mode (M-Mode) and Supervisor Mode (S-Mode)             | [RTL-confirmed]       |
| Core Memory Architecture     | Direct Uncached AXI4 Master Ports (Separate 64-bit I/D AXI)   | [RTL-confirmed]       |
| Standalone L1 Caches         | 32KB 4-Way I-Cache & 32KB 4-Way D-Cache (Standalone IP)        | [Not integrated]      |
| Standalone FPU               | IEEE 754-2008 Double/Single-Precision FPU (Standalone IP)      | [Not integrated]      |
| Standalone MMU/PMP           | Sv39 3-Level Page Table Walker, 64-Entry TLB, 16-Region PMP   | [Not integrated]      |
| Standalone Branch Predictor  | Gshare Predictor with Global History & Pattern History Table  | [Not integrated]      |
| System Interconnect Matrix   | 15-Master x 9-Slave AXI4 Non-Blocking Crossbar Matrix          | [RTL-confirmed]       |
| Interconnect Data/Addr Width | 64-bit Data Bus, 40-bit Address Bus, 4-bit ID Bus              | [RTL-confirmed]       |
| Main Memory Subsystem        | Synthesizable DDR4 SDRAM Controller with Bank-Aware Scheduler  | [RTL-confirmed]       |
| Active Peripheral Buses      | Synchronous APB Bridge connecting 12 on-chip peripheral blocks| [RTL-confirmed]       |
| Interrupt Controller         | Platform-Level Interrupt Controller (PLIC): 186 Sources, 10 Ctx| [RTL-confirmed]       |
| Core Timer Interrupts        | Real-Time Clock (RTC) driven timer interrupt lines             | [RTL-confirmed]       |
| Integrated High-Speed Comm   | Gigabit Ethernet MAC (10/100/1000), PCIe Gen2 x1, USB 2.0 OTG  | [RTL-confirmed]       |
| Cryptographic Enclave        | Hardware AES-256 Block Cipher, NIST SP 800-90A DRBG, Secure Boot| [RTL-confirmed]       |
| Video & Display Engines      | MIPI CSI-2 4-Lane RX, Color Processing ISP, HDMI 1.4 TMDS TX   | [RTL-confirmed]       |
| Primary Simulation Frequency | 100 MHz (10 ns clock period) across all unified domains        | [Verification-conf.]  |
| Target Clock Frequency Range | 200 MHz - 500 MHz (Dependent on ASIC standard-cell library)    | [Target/Assumption]   |
| Target Fabrication Process   | TSMC 180nm / SkyWater 130nm High-Density Standard Cells        | [Target/Assumption]   |
| Synthesizability Status      | Clean generic RTL synthesis verified via Yosys                | [Tool-reported]       |
| Physical Layout / Signoff    | Place-and-route, CTS, and signoff STA not performed            | [Not implemented]     |
+------------------------------+----------------------------------------------------------------+-----------------------+
```

---

## 1.2 Evidence Classification & Specification Matrix

To prevent misleading claims regarding physical implementation readiness, the following table details the authoritative status of each subsystem, contrasting the actual synthesized RTL baseline against target goals:

| Subsystem / Feature | Implemented Specification | Physical / Architectural Reality | Evidence Level | Verification Reference |
| :--- | :--- | :--- | :---: | :--- |
| **CPU Cluster Core ISA** | RV64IM + Zicsr (Harts 0..3)<br>RV64IMAC (Hart 4 Monitor) | `rv_decode.v` decodes only 32-bit instructions. Compressed instructions and F/D extensions are rejected by core decoder. `MISA` register in `rv_csr.v:69` hardcodes `64'h8000000000001100`. | **[RTL-confirmed]** | `backend/rv_csr/rv_csr.v:69`<br>`backend/rv_decode/rv_decode.v` |
| **Floating-Point Unit (FPU)**| Standalone IP (`rv_fpu.v`) | In `backend/rv_core_top/rv_core_top.v:220`, FPU inputs to `rv_execute` are statically grounded: `.fpu_result(64'h0)`, `.fpu_valid(1'b0)`, `.fpu_done(1'b0)`. FPU is fully verified in unit testbench but omitted from core pipeline. | **[RTL-confirmed]**<br>**[Standalone IP]** | `backend/rv_core_top/rv_core_top.v:220`<br>`backend/rv_fpu/tb_rv_fpu.v` |
| **Core Memory Architecture** | Direct AXI4 Single-Beat Master | Cores issue memory requests directly to AXI4 crossbar without L1 cache encapsulation. Load/store operations incur bus latency on every memory access. | **[RTL-confirmed]** | `backend/rv_core_top/rv_core_top.v:14-20`<br>`backend/rv_mem/rv_mem.v` |
| **L1 Instruction & Data Cache**| Standalone IP (`rv_icache.v`, `rv_dcache.v`) | 32KB 4-way set-associative caches exist as standalone leaf modules with passing unit testbenches (`tb_rv_icache.v`, `tb_rv_dcache.v`), but are not wired into `rv_core_top.v`. | **[Standalone IP]**<br>**[Verification-conf.]** | `backend/rv_icache/rv_icache.v`<br>`backend/rv_dcache/rv_dcache.v` |
| **L2 Shared Cache & Coherency**| Standalone IP (`l2_cache_top.v`, `l2_snoop_filter.v`) | Instantiated in `titan_x_top.v:342-344` with only `.clk` and `.rst_n` connected. AXI ports are unconnected. Crossbar Slave 3 is assigned to a DECERR responder. MESI snooping is inactive. | **[RTL-confirmed]**<br>**[Not integrated]** | `top/titan_x_top/titan_x_top.v:342-344`<br>`formal/l2_snoop_filter/l2_snoop_filter.sby` |
| **Virtual Memory & Protection**| Standalone IP (`rv_mmu.v`, `rv_pmp.v`, `rv_tlb.v`, `rv_ptw.v`) | Sv39 page table walker, 64-entry TLB, and 16-region PMP exist as verified standalone leaf modules. Address translation is currently bypassed in `rv_core_top.v`. | **[Standalone IP]**<br>**[Verification-conf.]** | `backend/rv_mmu/rv_mmu.v`<br>`backend/rv_pmp/rv_pmp.v` |
| **Branch Prediction Unit (BPU)**| Standalone IP (`rv_bpu.v`) | Standalone Gshare branch predictor with global branch history register exists with unit testbench. Core pipeline implements static branch prediction (PC + 4 / direct branch target). | **[Standalone IP]**<br>**[Verification-conf.]** | `backend/rv_bpu/rv_bpu.v`<br>`backend/rv_bpu/tb_rv_bpu.v` |
| **System Crossbar Matrix** | 15-Master x 9-Slave AXI4 Crossbar | Active Masters 0..12 fully connected. Masters 13 and 14 tied low (VDMA and Storage DMA unconnected). Active Slaves: DDR4 (S0), APB (S1), BootROM (S2). Slaves 3..8 route to DECERR responders. | **[RTL-confirmed]**<br>**[Verification-conf.]** | `top/titan_x_top/titan_x_top.v:188-340`<br>`common/axi4_crossbar/axi4_crossbar.v` |
| **DDR4 SDRAM Controller** | Synthesizable Controller (`ddr_ctrl_top.v`) | Bank-conflict-aware scheduler (`ddr_scheduler.v`) and physical interface (`ddr_phy_if.v`). Pin `ddr_act_n` is statically tied to `1'b1` in top. Validated against Micron-style DDR4 BFM. | **[RTL-confirmed]**<br>**[Verification-conf.]** | `top/titan_x_top/titan_x_top.v:452`<br>`frontend/ddr_ctrl/tb_ddr_ctrl_top.v` |
| **Platform Interrupt Controller**| PLIC (`plic.v`) | Arbitrates 186 external peripheral interrupts across 10 target contexts (5 harts x M-Mode and S-Mode). Priority thresholding and claim/complete registers verified. | **[RTL-confirmed]**<br>**[Verification-conf.]** | `frontend/plic/plic.v`<br>`top/titan_x_top/titan_x_top.v:404-415` |
| **Timer & Software Interrupts** | RTC (`rtc.v`) | `timer_irq` for all 5 cores is driven by RTC match comparators. `sw_irq` is tied low (`5'h0`) in `titan_x_top.v:158`. CLINT exists as standalone leaf IP. | **[RTL-confirmed]** | `top/titan_x_top/titan_x_top.v:157-158`<br>`frontend/rtc/rtc.v` |
| **Industrial Peripherals** | 5x UART, 2x CAN, RTC | Fully decoded and mapped into APB aperture `0x4000_0000` to `0x4004_0000`. Direct register read/write verified. | **[RTL-confirmed]**<br>**[Verification-conf.]** | `top/titan_x_top/titan_x_top.v:380-402` |
| **High-Speed Networking** | Gigabit Ethernet MAC (`gem_ethernet.v`) | Integrated into AXI crossbar (Master 10) and APB control interface. SGMII PCS exists as standalone IP. Validated via loopback simulation. | **[RTL-confirmed]**<br>**[Verification-conf.]** | `frontend/gem_ethernet/gem_ethernet.v` |
| **High-Speed Expansion** | PCIe Gen2 x1, USB 2.0 OTG | Integrated into AXI crossbar (Masters 11 and 12) and APB control fabric. Validated with protocol BFMs. | **[RTL-confirmed]**<br>**[Verification-conf.]** | `frontend/pcie/pcie_top.v`<br>`frontend/usb/usb_otg.v` |
| **Cryptographic Enclave** | AES-256, DRBG, Secure Boot | AES cipher engine, NIST SP 800-90A DRBG, and Secure Boot ROM/authenticator integrated in APB fabric. Standalone SHA-256 and ECDSA exist in repo. | **[RTL-confirmed]**<br>**[Verification-conf.]** | `frontend/crypto/aes_top.v`<br>`frontend/crypto/drbg.v` |
| **Vision & Video Pipeline** | MIPI CSI-2 RX, ISP, HDMI TMDS | MIPI RX, Bayer ISP, and HDMI TMDS TX instantiated in `titan_x_top.v`. ISP output is not wired to HDMI input; HDMI TMDS inputs are tied to `32'h0`. VDMA exists as standalone IP. | **[RTL-confirmed]** | `top/titan_x_top/titan_x_top.v:465-498` |
| **Operating Frequency** | 100 MHz Simulation Baseline | All 109 testbenches and the 29-test SoC regression suite run with a 10 ns clock period (`clk = 100 MHz`). Target frequencies of 200–500 MHz represent synthesis goals. | **[Verification-conf.]**<br>**[Target/Assumption]** | `top/titan_x_top/tb_titan_x_top.v:111`<br>`verification/performance/tb_titan_x_performance.v` |
| **Physical Signoff Readiness** | Not Performed | Generic Yosys synthesis script (`yosys_synth.tcl`) compiles RTL without errors. Physical floorplanning, clock tree synthesis (CTS), routing, DRC, LVS, and signoff STA are not completed. | **[Tool-reported]**<br>**[Not implemented]** | `scripts/yosys_synth.tcl` |

---

## 1.3 Target Operating Conditions & Electrical Assumptions

The operational ranges listed below are engineering targets for the targeted planar CMOS standard-cell nodes (TSMC 180nm or SkyWater 130nm). These values represent standard design assumptions for industrial ambient profiles:

```
+-----------------------------------------------------------------------------------------------------------------------+
|                                    TARGET OPERATIONAL ENVELOPES (DESIGN ASSUMPTIONS)                                  |
+------------------------------------+----------------+---------+---------+---------+-------+---------------------------+
| Parameter                          | Symbol         | Min     | Typical | Max     | Unit  | Status / Condition        |
+------------------------------------+----------------+---------+---------+---------+-------+---------------------------+
| Digital Core Logic Supply Voltage  | V_DD_CORE      | 1.08    | 1.20    | 1.32    | V     | [Target/Assumption]       |
| I/O Pad Ring Supply Voltage        | V_DD_IO        | 3.00    | 3.30    | 3.60    | V     | [Target/Assumption] 3.3V  |
| DDR4 Memory Interface Supply      | V_DDQ          | 1.14    | 1.20    | 1.26    | V     | [Target/Assumption] SSTL  |
| Embedded SRAM Array Supply         | V_DD_MEM       | 1.62    | 1.80    | 1.98    | V     | [Target/Assumption]       |
| Operating Junction Temperature     | T_J            | -40     | +25     | +105    | °C    | [Target/Assumption] Indus.|
| Storage Temperature Range          | T_STG          | -65     | —       | +150    | °C    | [Target/Assumption]       |
| Clock Cycle-to-Cycle Period Jitter | t_JIT(PER)     | —       | —       | 50      | ps    | [Target/Assumption]       |
| Target Clock Frequency (Synthesis) | f_CLK_CORE     | 100     | 250     | 500     | MHz   | [Target/Assumption]       |
| Simulation Clock Frequency         | f_CLK_SIM      | —       | 100     | —       | MHz   | [Verification-confirmed]  |
+------------------------------------+----------------+---------+---------+---------+-------+---------------------------+
```

---

## 1.4 Clock Architecture & Domain Structure

In the integrated SoC top-level RTL (`top/titan_x_top/titan_x_top.v`), the entire system is synchronously clocked from the primary clock port `clk` and active-low asynchronous reset port `rst_n`. The architecture defines dedicated clock interfaces for external physical-layer controllers:

| Clock Signal | Associated Subsystem | Simulation Frequency | Target Hardware Range | Domain Description & Handshake |
| :--- | :--- | :---: | :---: | :--- |
| `clk` | Core Cluster & AXI Interconnect | 100 MHz (10 ns) | 100 - 500 MHz | Primary system clock driving application cores 0..3, monitor core, AXI4 crossbar, and APB bridge. |
| `ddr_ck_p` / `ddr_ck_n` | DDR4 Memory Interface | 100 MHz (Differential) | 800 - 1600 MHz | Differential DDR4 clock generated by `ddr_phy_if.v`. Synchronous with main bus clock in simulation. |
| `eth_tx_clk` / `eth_rx_clk` | Gigabit Ethernet MAC | 125 MHz | 2.5 / 25 / 125 MHz | IEEE 802.3 GMII/MII transmit and receive clocks interfacing to external Ethernet PHY BFM. |
| `pipe_clk` | PCI Express Endpoint | 125 MHz | 125 / 250 MHz | Intel PIPE 2.0 interface clock for Gen1 (2.5 GT/s) and Gen2 (5.0 GT/s) signaling. |
| `ulpi_clk` | USB 2.0 OTG Controller | 60 MHz | 60 MHz Fixed | Standard UTMI+ Low-Pin Interface (ULPI) clock supplied by external transceiver. |
| `mipi_rxbyteclkhs` | MIPI CSI-2 Camera RX | 100 MHz | 50 - 150 MHz | High-speed byte clock generated by D-PHY receiver from deserialized camera bitstream. |
| `hdmi_clk_pixel` | HDMI TMDS Video Pipeline | 148.5 MHz | 25 - 148.5 MHz | Video pixel clock corresponding to standard CEA-861 video timings (1080p60 at 148.5 MHz). |
| `hdmi_clk_tmds` | HDMI Serializer | 742.5 MHz | 125 - 742.5 MHz | 5x/10x serial TMDS shift clock for high-speed differential bit serialization. |
| `rtc_clk` | Real-Time Clock Calendar | 32.768 kHz | 32.768 kHz Fixed | Low-frequency reference clock driving 1 Hz tick counters and timer interrupt comparators. |

---

## 1.5 Power-Aware Design & Clock Gating Cell Infrastructure

To manage dynamic power dissipation across idle execution stages and peripheral blocks, TITAN-X integrates power-aware clock gating cells based on the foundry standard cell stub [`ICGX4`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/includes/stdcell_stubs.v#L24-L35).

### Clock Gating Implementation

The integrated clock gating cell consists of a level-sensitive negative-latch followed by an AND gate, ensuring that the clock enable signal transitions only while the incoming clock is low:

```
        EN -----+
                |     +-------+
                |     | Latch |
                +---->| D   Q |--------+
                      |       |        |    +----+
        CLK ----+---->| G#    |        +--->|    |
                |     +-------+             | AND|-----> GCLK
                +-------------------------->|    |
                                            +----+
        TE -----+
                |
                +--------------------------> (Scan Bypass OR)
```

### Verified Power Control Characteristics

1. **Sequential Power Suppression [Verification-confirmed]**: Power-aware verification (`verification/coverage/tb_power_aware_clock_gate.v`) confirms that when clock gating enable is deasserted (`EN = 0`) and test bypass is disabled (`TE = 0`), the output clock `GCLK` remains quiescent at 0:
   $$P_{	ext{dynamic}} = lpha \cdot C_L \cdot V_{DD}^2 \cdot f_{	ext{clk}} = 0	ext{ W}$$
2. **Glitch Immunity [Verification-confirmed]**: Because the latch updates on the falling edge of `CLK`, asynchronous enable transitions during `CLK = 1` are filtered out, completely preventing runt or glitch clock pulses.
3. **DFT Scan Override [Verification-confirmed]**: Assertion of `TE = 1` forces clock propagation regardless of functional enable status, guaranteeing full scan observability during Automated Test Pattern Generation (ATPG).


<div style="page-break-after: always;"></div>

# Part II: Chip Architecture & Interconnect Topology

## 2.1 Monolithic SoC Top-Level Hierarchy (`titan_x_top`)

The **SMVDU TITAN-X SoC** integrates a 64-bit heterogeneous multi-core processor cluster, a high-throughput system crossbar, main memory and boot controllers, and an extensive suite of industrial communications, video, and cryptographic accelerators into a monolithic top-level module ([`top/titan_x_top/titan_x_top.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/top/titan_x_top/titan_x_top.v)).

The architecture partitions system responsibilities between the high-throughput application computing cluster, dedicated hardware protocol engines, and security coprocessors:

```mermaid
flowchart TB
    subgraph Masters["AXI4 Bus Masters (Initiators)"]
        direction TB
        subgraph Cores["Heterogeneous Compute Cluster (Harts 0..4)"]
            direction LR
            C0["Hart 0: RV64IM<br/>M0: Fetch | M4: Data"] --- C1["Hart 1: RV64IM<br/>M1: Fetch | M5: Data"] --- C2["Hart 2: RV64IM<br/>M2: Fetch | M6: Data"] --- C3["Hart 3: RV64IM<br/>M3: Fetch | M7: Data"] --- C4["Hart 4: RV64IMAC<br/>M8: Fetch | M9: Data"]
        end
        subgraph DMA["High-Speed DMA Initiators"]
            direction LR
            DM10["GbE MAC<br/>M10 (DMA)"] --- DM11["PCIe Gen2<br/>M11 (DMA)"] --- DM12["USB 2.0 OTG<br/>M12 (DMA)"] --- DM_UN["M13 & M14<br/>(Tied Low in RTL)"]
        end
    end

    subgraph Fabric["System Interconnect Matrix"]
        XBAR["15-Master x 9-Slave Non-Blocking AXI4 Crossbar (axi4_crossbar.v)<br/>64-bit Data Bus | 40-bit Physical Address | Queue-Based Tracking"]
    end

    subgraph Targets["AXI4 Bus Slaves (Targets)"]
        direction TB
        subgraph Memory["Main Memory & Boot Slaves"]
            direction LR
            S0["Slave 0: DDR4 SDRAM Controller<br/>0x8000_0000 - 0xFFFF_FFFF (2GB)"] --- S2["Slave 2: On-Chip BootROM<br/>0x1000_0000 - 0x1FFF_FFFF (256MB)"]
        end
        subgraph APB["Slave 1: Synchronous APB Peripheral Bridge (0x4000_0000)"]
            direction LR
            P_UART["5x 16550 UARTs<br/>(0x4000_0000..4000)"] --- P_CAN["2x CAN 2.0B<br/>(0x400B..400C)"] --- P_RTC["32.768 kHz RTC<br/>(Drives timer_irq)"] --- P_SEC["Crypto Enclave<br/>(AES, DRBG, Boot)"] --- P_VID["Video Control<br/>(MIPI, ISP, HDMI)"]
        end
        subgraph Unmapped["Slaves 3..8: Unmapped Space"]
            DEC["Hardware DECERR Responders<br/>(Slaves 3-8 return 2'b11 DECERR & 0xDEAD_DEAD_DEAD_DEAD)"]
        end
    end

    Cores ==>|M0..M9| XBAR
    DMA ==>|M10..M12| XBAR
    XBAR ==>|S0| S0
    XBAR ==>|S1| APB
    XBAR ==>|S2| S2
    XBAR ==>|S3..S8| DEC
```

---

## 2.2 Heterogeneous Multi-Core Processing Cluster (Harts 0..4)

The processor compute cluster consists of five 64-bit RISC-V cores instantiated in [`top/titan_x_top/titan_x_top.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/top/titan_x_top/titan_x_top.v#L241-L330):

### 1. Application Processing Cores (Harts 0..3)
- **RTL Module**: [`backend/rv_core_top/rv_core_top.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_core_top/rv_core_top.v)
- **Implemented ISA**: **RV64IM + Zicsr** [RTL-confirmed].
  - `I` Base: 64-bit integer instruction set with 32 general-purpose registers (x0 hardwired to 0).
  - `M` Extension: Hardware multiplication via Radix-4 Booth multiplier (3-cycle latency) and division via 64-cycle bit-serial restoring divider.
  - `Zicsr`: Full Machine and Supervisor privileged Control and Status Registers (`rv_csr.v`).
- **RTL Evidence on Excluded Extensions**:
  - `C` (Compressed Instructions): Not implemented in core decode. In `backend/rv_csr/rv_csr.v:69-72`, the `misa` register hardcodes `MISA_RV64IM = (2<<62) | (1<<12) | (1<<8)`. Bit 2 ('C') is explicitly 0. Instructions must be 32-bit aligned.
  - `F / D` (Single/Double Precision Floating-Point): In `backend/rv_core_top/rv_core_top.v:220`, the floating-point execution inputs to `rv_execute` are statically grounded:
    ```verilog
    .fpu_result(64'h0),
    .fpu_valid(1'b0),
    .fpu_done(1'b0),
    ```
    While `backend/rv_fpu/rv_fpu.v` exists as a verified standalone IP in the repository, it is not wired into the `rv_core_top` datapath.
  - Virtual Memory (`Sv39 MMU/TLB/PTW`) & `PMP`: Standalone IP modules exist in the repository but are bypassed in `rv_core_top.v`. Physical addresses generated by the core pass directly to the memory stage.
- **Pipeline Organization**: 5-stage classic in-order pipeline:
  1. Fetch (`rv_fetch.v`): Issues 64-bit aligned instruction fetch requests over AXI4.
  2. Decode (`rv_decode.v`): Generates ALU opcodes, register read addresses, immediate constants, and control flags.
  3. Execute (`rv_execute.v`): Integrates 64-bit ALU (`rv_alu.v`), Radix-4 multiplier (`rv_multiplier.v`), and divider (`rv_divider.v`).
  4. Memory (`rv_mem.v`): Manages load/store data alignment, sign extension, and AXI4 handshakes.
  5. Writeback (`rv_writeback.v`): Commits results to the 32x64-bit dual-read single-write register file (`rv_regfile.v`).
- **Core Memory Interfaces**: Directly coupled uncached AXI4 master interfaces. Each core exposes separate 64-bit read-only instruction fetch (`imem`) and 64-bit read/write data memory (`dmem`) AXI4 master channels.

### 2. Telemetry & Security Monitor Core (Hart 4)
- **RTL Module**: [`backend/rv_monitor_core/rv_monitor_core.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_monitor_core/rv_monitor_core.v)
- **Implemented ISA**: **RV64IMAC** [RTL-confirmed].
- **Microarchitectural Role**: Hart 4 executes in dedicated Machine mode to monitor core execution health, process security telemetry from the cryptographic enclave, manage key provisioning, and implement power/thermal monitoring algorithms without interfering with application OS scheduling.

---

## 2.3 Non-Blocking 15x9 AXI4 Interconnect Switch Matrix

The central system fabric is governed by [`common/axi4_crossbar/axi4_crossbar.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/common/axi4_crossbar/axi4_crossbar.v). The switch matrix supports non-blocking concurrent data transfers between independent master-slave pairs using separate read and write channels.

### Master Port Allocation (15 Masters)
| Port ID | Connected Master Entity | Access Type | Data Width | Address Width | Connection Status in Top-Level RTL |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **M0** | Core 0 Instruction Fetch (`imem`) | Read-Only | 64-bit | 40-bit | Integrated (`u_core[0]`) [RTL-confirmed] |
| **M1** | Core 1 Instruction Fetch (`imem`) | Read-Only | 64-bit | 40-bit | Integrated (`u_core[1]`) [RTL-confirmed] |
| **M2** | Core 2 Instruction Fetch (`imem`) | Read-Only | 64-bit | 40-bit | Integrated (`u_core[2]`) [RTL-confirmed] |
| **M3** | Core 3 Instruction Fetch (`imem`) | Read-Only | 64-bit | 40-bit | Integrated (`u_core[3]`) [RTL-confirmed] |
| **M4** | Core 0 Data Memory (`dmem`) | Read/Write | 64-bit | 40-bit | Integrated (`u_core[0]`) [RTL-confirmed] |
| **M5** | Core 1 Data Memory (`dmem`) | Read/Write | 64-bit | 40-bit | Integrated (`u_core[1]`) [RTL-confirmed] |
| **M6** | Core 2 Data Memory (`dmem`) | Read/Write | 64-bit | 40-bit | Integrated (`u_core[2]`) [RTL-confirmed] |
| **M7** | Core 3 Data Memory (`dmem`) | Read/Write | 64-bit | 40-bit | Integrated (`u_core[3]`) [RTL-confirmed] |
| **M8** | Monitor Core Fetch (`imem`) | Read-Only | 64-bit | 40-bit | Integrated (`u_mon_core`) [RTL-confirmed] |
| **M9** | Monitor Core Data (`dmem`) | Read/Write | 64-bit | 40-bit | Integrated (`u_mon_core`) [RTL-confirmed] |
| **M10**| Gigabit Ethernet MAC DMA | Read/Write | 64-bit | 40-bit | Integrated (`u_gem`) [RTL-confirmed] |
| **M11**| PCI Express Gen2 DMA | Read/Write | 64-bit | 40-bit | Integrated (`u_pcie`) [RTL-confirmed] |
| **M12**| USB 2.0 OTG DMA | Read/Write | 64-bit | 40-bit | Integrated (`u_usb`) [RTL-confirmed] |
| **M13**| Unused Master 13 (Reserved for VDMA) | Read/Write | 64-bit | 40-bit | **Tied Low in RTL** (`axm_awvalid=0, axm_arvalid=0`) [RTL-confirmed] |
| **M14**| Unused Master 14 (Reserved for Storage) | Read/Write | 64-bit | 40-bit | **Tied Low in RTL** (`axm_awvalid=0, axm_arvalid=0`) [RTL-confirmed] |

### Slave Port Allocation (9 Slaves)
| Port ID | Slave Target Module | Base Address | Limit Address | Window Size | Decoding & Status in Top-Level RTL |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **S0** | DDR4 SDRAM Controller (`u_ddr_ctrl`)| `0x8000_0000` | `0xFFFF_FFFF` | 2,048 MB | Active: Primary external system memory [RTL-confirmed] |
| **S1** | APB Bridge Subsystem (`u_axi2ahb`)| `0x4000_0000` | `0x7FFF_FFFF` | 1,024 MB | Active: Decodes to 17 on-chip APB peripherals [RTL-confirmed] |
| **S2** | AXI On-Chip BootROM (`u_boot_rom`) | `0x1000_0000` | `0x1FFF_FFFF` | 256 MB | Active: Zero-stage boot memory initialized via hex file [RTL-confirmed] |
| **S3** | Unmapped / DECERR Responder | `0x0000_0000` | `0x0FFF_FFFF` | 256 MB | **DECERR Responder**: Returns `2'b11` and `0xDEAD...` [RTL-confirmed] |
| **S4** | Unmapped / DECERR Responder | `0x2000_0000` | `0x2FFF_FFFF` | 256 MB | **DECERR Responder**: Returns `2'b11` and `0xDEAD...` [RTL-confirmed] |
| **S5** | Unmapped / DECERR Responder | `0x3000_0000` | `0x3FFF_FFFF` | 256 MB | **DECERR Responder**: Returns `2'b11` and `0xDEAD...` [RTL-confirmed] |
| **S6** | Unmapped / DECERR Responder | Unmapped | Unmapped | — | **DECERR Responder**: Returns `2'b11` and `0xDEAD...` [RTL-confirmed] |
| **S7** | Unmapped / DECERR Responder | Unmapped | Unmapped | — | **DECERR Responder**: Returns `2'b11` and `0xDEAD...` [RTL-confirmed] |
| **S8** | Unmapped / DECERR Responder | Unmapped | Unmapped | — | **DECERR Responder**: Returns `2'b11` and `0xDEAD...` [RTL-confirmed] |

> [!IMPORTANT]
> **Engineering Transparency on L2 Cache & Slave 3**:
> In `top/titan_x_top/titan_x_top.v:342-344`, `l2_cache_top u_l2_cache (.clk(clk), .rst_n(rst_n));` is instantiated with its AXI and data ports left floating. Furthermore, `titan_x_top.v:177-216` explicitly attaches crossbar Slaves 3 through 8 to hardware DECERR responders. Consequently, accesses to address range `0x0000_0000` do not reach L2 SRAM cache, but immediately return AXI decode error (`DECERR = 2'b11`) with poison data `64'hDEAD_DEAD_DEAD_DEAD`. L2 cache exists as a verified standalone IP in `common/l2_cache/` and is documented in Part VII.

---

## 2.4 Authoritative System Memory Aperture & Peripheral Address Map

System decoding partitions the 40-bit physical address space into distinct memory regions. Peripheral registers are mapped under the Slave 1 APB Bridge aperture (`0x4000_0000`), sub-decoded by the address multiplexer in [`top/titan_x_top/titan_x_top.v:399-439`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/top/titan_x_top/titan_x_top.v#L399-L439):

| Base Address | Limit Address | Span | Target Peripheral Module | Instance Name | Selection Logic (`psel_*`) | PLIC Vector |
| :---: | :---: | :---: | :--- | :--- | :--- | :---: |
| `0x4000_0000` | `0x4000_0FFF` | 4 KB | UART 0 (Primary System Console) | `u_uart0` | `paddr[31:12] == 20'h40000` | IRQ 20 |
| `0x4000_1000` | `0x4000_1FFF` | 4 KB | UART 1 (Serial Channel 1) | `u_uart1` | `paddr[31:12] == 20'h40001` | IRQ 21 |
| `0x4000_2000` | `0x4000_2FFF` | 4 KB | UART 2 (Serial Channel 2) | `u_uart2` | `paddr[31:12] == 20'h40002` | IRQ 22 |
| `0x4000_3000` | `0x4000_3FFF` | 4 KB | UART 3 (Serial Channel 3) | `u_uart3` | `paddr[31:12] == 20'h40003` | IRQ 23 |
| `0x4000_4000` | `0x4000_4FFF` | 4 KB | UART 4 (Serial Channel 4) | `u_uart4` | `paddr[31:12] == 20'h40004` | IRQ 24 |
| `0x4001_0000` | `0x4001_0FFF` | 4 KB | Real-Time Clock & Timer | `u_rtc` | `paddr[31:12] == 20'h40010` | Core Timer IRQ |
| `0x4002_0000` | `0x4002_0FFF` | 4 KB | Gigabit Ethernet MAC Registers | `u_gem` | `paddr[31:12] == 20'h40020` | IRQ 27 |
| `0x4003_0000` | `0x4003_0FFF` | 4 KB | USB 2.0 OTG Controller | `u_usb` | `paddr[31:12] == 20'h40030` | IRQ 28 |
| `0x4004_0000` | `0x4004_0FFF` | 4 KB | MIPI CSI-2 RX Camera Registers | `u_mipi` | `paddr[31:12] == 20'h40040` | IRQ 29 |
| `0x4005_0000` | `0x4005_0FFF` | 4 KB | Image Signal Processor (ISP) | `u_isp` | `paddr[31:12] == 20'h40050` | IRQ 30 |
| `0x4006_0000` | `0x4006_0FFF` | 4 KB | HDMI 1.4 Display Controller | `u_hdmi` | `paddr[31:12] == 20'h40060` | IRQ 31 |
| `0x4007_0000` | `0x4007_0FFF` | 4 KB | NIST SP 800-90A DRBG | `u_drbg` | `paddr[31:12] == 20'h40070` | IRQ 10 |
| `0x4008_0000` | `0x4008_0FFF` | 4 KB | AES-256 Hardware Cipher Engine | `u_aes` | `paddr[31:12] == 20'h40080` | IRQ 11 |
| `0x4009_0000` | `0x4009_0FFF` | 4 KB | Embedded Non-Volatile Memory | `u_envm` | `paddr[31:12] == 20'h40090` | IRQ 12 |
| `0x400A_0000` | `0x400A_0FFF` | 4 KB | Secure Boot Authenticator | `u_secure_boot`| `paddr[31:12] == 20'h400A0` | IRQ 13 |
| `0x400B_0000` | `0x400B_0FFF` | 4 KB | CAN 0 Controller | `u_can0` | `paddr[31:12] == 20'h400B0` | IRQ 25 |
| `0x400C_0000` | `0x400C_0FFF` | 4 KB | CAN 1 Controller | `u_can1` | `paddr[31:12] == 20'h400C0` | IRQ 26 |

> [!NOTE]
> **Peripheral Subsystem Boundary**:
> Note that `watchdog_timer.v`, `gpio_ctrl.v`, `i2c_master.v`, `spi_master.v`, `qspi_controller.v`, and `mmc_controller.v` exist in the repository as synthesizable IP blocks with unit testbenches, but are not instantiated in the top-level APB decoder of `titan_x_top.v`. They are documented in Part VII as standalone IP catalog modules.

---

## 2.5 Reset Distribution Tree & Boot Sequencing

The reset and initialization sequence is coordinated through hardware reset synchronizers and cryptographic gating:

```
  rst_n (External Asynchronous Reset)
       |
       v
  +------------------+
  |  reset_sync.v    | (Double-flop synchronizer: assert async, deassert sync)
  +------------------+
       |
       +--------------------------------------------+
       |                                            |
       v                                            v
  System Fabric & Peripherals Reset          secure_boot.v
                                                    |
                                             boot_pass / bypass
                                                    |
                                                    v
                                         +---------------------+
                                         | core_rst_n Gating   |
                                         +---------------------+
                                                    |
                                                    v
                                         Application Cores 0..4
```

### 1. Reset Synchronization (`reset_sync.v`)
To eliminate metastable states when releasing the system from reset, [`common/reset_sync/reset_sync.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/common/reset_sync/reset_sync.v) implements a two-stage flip-flop synchronizer. Reset assertion propagates asynchronously in 0 cycles, while reset deassertion is synchronized to the positive clock edge of `clk`.

### 2. Secure Boot Reset Gating
In [`top/titan_x_top/titan_x_top.v:76`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/top/titan_x_top/titan_x_top.v#L76), application core cluster reset is held asserted until the secure boot verifier completes authentication:
```verilog
assign core_rst_n = rst_n && (boot_pass || bypass_secure_boot);
```
When `bypass_secure_boot` is asserted (default in simulation testbenches), the cores release immediately from reset. In secure production mode, `boot_pass` is driven high by `secure_boot.v` only after cryptographic signature verification succeeds.

### 3. Boot Vector & Execution Entry
At the rising clock edge of reset deassertion:
- Harts 0..3 have their program counter initialized to `64'h0000_0000_1000_0000` via parameter `RESET_PC` in `titan_x_top.v:263`.
- Hart 4 (Monitor Core) has its program counter initialized to `64'h0000_0000_1000_0000` in `titan_x_top.v:301`.
- All five cores initiate instruction fetches over AXI4 Master ports M0, M1, M2, M3, and M8 directed to Slave 2 (AXI BootROM), starting the boot sequence concurrently.


<div style="page-break-after: always;"></div>

# Part III: CPU Core Architecture & Pipeline Execution

## 3.1 5-Stage In-Order Pipeline Organization (`rv_core_top`)

The primary computational engine of the SMVDU TITAN-X SoC is the 64-bit application core implemented in [`backend/rv_core_top/rv_core_top.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_core_top/rv_core_top.v). The core implements an in-order, single-issue, five-stage classic RISC pipeline:

```mermaid
flowchart LR
    subgraph Stage1["1. Fetch (IF)"]
        Fetch["rv_fetch<br/>PC Generation<br/>AXI4-Lite Master"]
    end
    subgraph Stage2["2. Decode (ID)"]
        Decode["rv_decode<br/>Instruction Parse<br/>rv_regfile (32x64)"]
    end
    subgraph Stage3["3. Execute (EX)"]
        Execute["rv_execute<br/>64-bit ALU<br/>Radix-4 Multiplier<br/>64-cycle Divider"]
    end
    subgraph Stage4["4. Memory (MEM)"]
        Memory["rv_mem<br/>Load/Store Align<br/>AXI4-Lite Master"]
    end
    subgraph Stage5["5. Writeback (WB)"]
        Writeback["rv_writeback<br/>GPR Commit<br/>Forwarding Gen"]
    end

    Fetch -->|fe_pc, fe_instr| Decode
    Decode -->|de_rs1, de_rs2, imm| Execute
    Execute -->|ex_alures, ex_rs2| Memory
    Memory -->|mem_result, mem_rd| Writeback
    Writeback -->|wb_data, wb_rd, wb_we| Decode

    Execute -.->|fwd_ex_data (Dist 1)| Execute
    Memory -.->|fwd_mem_data (Dist 2)| Execute
    Writeback -.->|fwd_wb_data (Dist 3)| Execute

    Execute -->|branch_taken, branch_target| Fetch
```

### Pipeline Datapath Specifications
- **Instruction Set**: RV64IM + Zicsr [RTL-confirmed]. Decodes standard 32-bit RISC-V instructions.
- **Pipeline Depth**: 5 synchronous stages separated by clocked pipeline boundary registers.
- **Clock Domain**: Operates synchronously on `clk` and active-low reset `rst_n`.
- **Memory Decoupling**: Direct, uncached AXI4 single-beat bus interfaces for both instruction fetch and data memory.

---

## 3.2 Instruction Fetch Unit (`rv_fetch`) & AXI4-Lite Handshake

The instruction fetch unit ([`backend/rv_fetch/rv_fetch.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_fetch/rv_fetch.v)) generates sequential instruction addresses, captures branch/trap redirection targets, and issues read requests to the interconnect.

```
       branch_taken
            |
            v
     +--------------+
     |  PC Selector | <--- branch_target (from Execute / CSR)
     +--------------+
            |  next_pc
            v
     +--------------+
     | PC Register  | <--- stall (freezes PC on hazard / memory wait)
     +--------------+
            |  fe_pc
            +-------------------------> pc_out (to Decode)
            |
            v
     +--------------+
     | AXI Aligner  | (Forces [1:0] = 2'b00 for 32-bit word alignment)
     +--------------+
            |
            v  imem_araddr
       [AXI4-Lite AR Channel] -------> imem_arvalid / imem_arready
       [AXI4-Lite R Channel]  <------- imem_rvalid / imem_rdata[31:0]
            |
            v
       instr_out (to Decode)
```

### Fetch Protocol & Timing
1. **Address Phase (`AR`)**: `imem_arvalid` is asserted with `imem_araddr = pc[39:0]`. Parameters are fixed to single-beat transactions: `imem_arlen = 8'h0`, `imem_arsize = 3'd2` (4-byte transfer), and `imem_arburst = 2'b00` (FIXED).
2. **Data Phase (`R`)**: When `imem_rvalid` is returned by the interconnect (e.g. BootROM or DDR4), the 32-bit instruction is latched into `instr_out`, `valid_out` is asserted, and the PC advances to `pc + 4` unless `branch_taken` or `stall` is active.
3. **Pipeline Flush Handling**: Upon an exception or branch redirect (`branch_taken = 1`), in-flight fetch transactions are discarded, and the fetch unit restarts from `branch_target`.

---

## 3.3 Instruction Decode Unit (`rv_decode`) & Register File (`rv_regfile`)

The decode stage ([`backend/rv_decode/rv_decode.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_decode/rv_decode.v)) decomposes 32-bit instruction words into control signals, immediate values, and register file addresses:

### 1. General-Purpose Register File (`rv_regfile`)
- **Capacity**: 32 architectural registers of 64 bits each ($x0$ to $x31$).
- **Port Structure**: Dual asynchronous read ports (`rs1_addr`, `rs2_addr`), single synchronous write port (`wb_rd`, `wb_data`, `wb_we`).
- **Hardwired Zero**: Register $x0$ is hardwired to `64'h0000_0000_0000_0000`. Writes to $x0$ are silently ignored.
- **Internal Forwarding**: If the write stage writes to the same register currently addressed by a read port during the same clock cycle, write data is immediately bypassed to the read output, avoiding 1-cycle stale reads.

### 2. Immediate Generator & Opcode Decoding
The decoder reconstructs 64-bit sign-extended immediates across standard RISC-V instruction types:
- **I-Type**: `imm[63:0] = {{52{instr[31]}}, instr[31:20]}` (Loads, Immediate Arithmetic, JALR)
- **S-Type**: `imm[63:0] = {{52{instr[31]}}, instr[31:25], instr[11:7]}` (Stores)
- **B-Type**: `imm[63:0] = {{51{instr[31]}}, instr[31], instr[7], instr[30:25], instr[11:8], 1'b0}` (Conditional Branches)
- **U-Type**: `imm[63:0] = {{32{instr[31]}}, instr[31:12], 12'b0}` (LUI, AUIPC)
- **J-Type**: `imm[63:0] = {{43{instr[31]}}, instr[31], instr[19:12], instr[20], instr[30:21], 1'b0}` (JAL)

---

## 3.4 Execution Unit (`rv_execute`), ALU & Arithmetic Datapath

The execution stage ([`backend/rv_execute/rv_execute.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_execute/rv_execute.v)) evaluates arithmetic, logical, shift, and branch conditions:

### 1. 64-bit Integer ALU (`rv_alu`)
The ALU evaluates operations in a single combinational cycle:
- **Arithmetic**: ADD, SUB, SLT (signed set-less-than), SLTU (unsigned set-less-than).
- **Bitwise Logic**: AND, OR, XOR.
- **Logarithmic Barrel Shifter**: Logical Left (SLL), Logical Right (SRL), and Arithmetic Right (SRA) shifts across 0 to 63 bit positions.
- **RV64I Word Operations (`*W`)**: For instructions operating on 32-bit words (`ADDIW`, `ADDW`, `SUBW`, `SLLW`, `SRLW`, `SRAW`), the shifter isolates the lower 32 bits, clamps shift amounts to `src2[4:0]`, and sign-extends bit 31 across bits `[63:32]`:
  $$	ext{Result}_W = \{\{32\{	ext{Result}[31]\}\}, 	ext{Result}[31:0]\}$$

### 2. Branch Resolution
Branch condition comparison is evaluated combinational in the Execute stage:
- `BEQ`: `src1 == src2`
- `BNE`: `src1 != src2`
- `BLT`: `$signed(src1) < $signed(src2)`
- `BGE`: `$signed(src1) >= $signed(src2)`
- `BLTU`: `src1 < src2`
- `BGEU`: `src1 >= src2`
When a branch condition evaluates true, `branch_taken` pulses high, and `branch_target = pc_in + imm` is dispatched to `rv_fetch`, triggering a pipeline flush of younger instructions in Fetch and Decode.

---

## 3.5 Radix-4 Multiplier & 64-Cycle Restoring Divider

The M-extension arithmetic accelerator is integrated directly inside `rv_execute.v` to service integer multiplication and division:

```
                  +-----------------------------------+
                  |        Decode / Operands          |
                  +-----------------------------------+
                                    |
                    +---------------+---------------+
                    |                               |
                    v                               v
         +--------------------+          +--------------------+
         | Radix-4 Multiplier |          | Restoring Divider  |
         |  3-Cycle Pipelined |          |  64-Cycle Serial   |
         |  (rv_multiplier.v) |          |  (rv_divider.v)    |
         +--------------------+          +--------------------+
                    |                               |
                    +---------------+---------------+
                                    |
                                    v
                     mx_state Machine (IDLE/MUL/DIV)
                                    |
                    [mx_fin 1-Cycle Drain Pulse]
                                    |
                                    v
                            EX->MEM Registers
```

### 1. Pipelined Radix-4 Multiplier (`rv_multiplier.v`)
- **Latency**: 3 clock cycles.
- **Supported Operations**: `MUL` (lower 64 bits), `MULH` (signed $	imes$ signed high 64 bits), `MULHU` (unsigned $	imes$ unsigned high 64 bits), `MULHSU` (signed $	imes$ unsigned high 64 bits), and `MULW` (32-bit sign-extended product).
- **Theory of Operation**: Uses Radix-4 Booth recoding to produce 33 partial products, accumulated via a Wallace tree into redundant carry-save format, followed by a final 128-bit carry-propagate addition.

### 2. Bit-Serial Restoring Divider (`rv_divider.v`)
- **Latency**: Up to 64 clock cycles (1 cycle per quotient bit).
- **Supported Operations**: `DIV`, `DIVU`, `REM`, `REMU`, `DIVW`, `DIVUW`, `REMW`, `REMUW`.
- **Special Case Acceleration**: Early exit detection handles boundary cases in 1 clock cycle without entering the 64-cycle shift loop:
  - Division by zero ($X / 0$): Returns quotient `64'hFFFF_FFFF_FFFF_FFFF` and remainder $X$, conforming strictly to the RISC-V Privileged Architecture Specification.
  - Signed Overflow ($-2^{63} / -1$): Returns quotient $-2^{63}$ and remainder 0.

### 3. Deadlock-Free Multicycle Scheduling
In earlier revisions of the core, multicycle stalls created a circular dependency where `mul_div_stall` asserted the global pipeline stall, freezing decode in place and preventing the multiply engine from clearing its start strobe. The implemented baseline resolves this via decoupled control:
- `rv_core_top` generates `stall_ex = mem_stall || halt_req`, isolating the execution unit from its own stall signal.
- The engine captures operands into local registers `mx_a` and `mx_b` on the start edge.
- Upon completion, `mx_fin` pulses for exactly one drain cycle, allowing Decode to advance while preventing double-delivery into the EX/MEM pipeline registers.

---

## 3.6 Memory Stage (`rv_mem`) & Architectural Writeback (`rv_writeback`)

### 1. Memory Stage (`rv_mem.v`)
The memory unit manages load and store transactions directly with the AXI4 data bus:
- **Load Operations (`LB`, `LH`, `LW`, `LD`, `LBU`, `LHU`, `LWU`)**: Issues an AXI4 read address request (`dmem_arvalid`). Upon receiving `dmem_rvalid`, data is extracted from the 64-bit bus lane based on address bits `alu_result[2:0]`, sign- or zero-extended, and passed to Writeback.
- **Store Operations (`SB`, `SH`, `SW`, `SD`)**: Formats 64-bit write data and asserts byte write strobes (`dmem_wstrb[7:0]`) corresponding to target alignment:
  - `SB`: 1 active strobe bit (`8'h01 << addr[2:0]`)
  - `SH`: 2 active strobe bits (`8'h03 << addr[2:0]`)
  - `SW`: 4 active strobe bits (`8'h0F << addr[2:0]`)
  - `SD`: All 8 strobe bits active (`8'hFF`)
- **Memory Stall Generation**: While an AXI read or write transaction is pending on the bus, `mem_stall` asserts, holding the upstream Fetch, Decode, and Execute stages in lockstep.

### 2. Writeback Stage (`rv_writeback.v`)
The final stage arbitrates the destination register write port:
- Commits results into `rv_regfile` when `reg_write` is active and `rd != 5'd0`.
- Drives the WB-to-EX forwarding bus (`fwd_wb_data`, `fwd_wb_rd`, `fwd_wb_valid`) to eliminate pipeline hazards for instructions spaced 3 instructions apart.

---

## 3.7 Data Forwarding Networks & Hazard Interlock Resolution

To achieve high IPC on standard code sequences, TITAN-X implements comprehensive hardware bypass networks and automated hazard interlocks:

```
  Execute Stage (Consumer)
       ^
       |---- Distance 1 Bypass (from EX/MEM Register)  [Latency: 0 Cycles]
       |---- Distance 2 Bypass (from MEM/WB Register) [Latency: 0 Cycles]
       |---- Distance 3 Bypass (from WB Stage)        [Latency: 0 Cycles]
       |
  Register File Read (Distance >= 4)
```

### 1. RAW Operand Forwarding Hierarchy
In [`backend/rv_execute/rv_execute.v:90-103`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_execute/rv_execute.v#L90-L103), forwarding multiplexers select operands based on strict priority:
1. **EX-to-EX Forwarding (Distance 1)**: If the instruction currently in the EX/MEM pipeline register writes to $rd$, matches $rs1/rs2$, and is not a memory load (`!mem_read_out`), `fwd_ex_data` is used directly.
2. **MEM-to-EX Forwarding (Distance 2)**: If the instruction in the MEM/WB stage writes to $rd$ and matches $rs1/rs2$, `fwd_mem_data` is selected.
3. **WB-to-EX Forwarding (Distance 3)**: If the instruction committing in Writeback matches $rs1/rs2$, `fwd_wb_data` is selected.
4. **Register File Fallback**: If no hazards exist or $rs = x0$, data is drawn from `rs1_data` / `rs2_data`.

### 2. Load-Use Hazard Interlock
When an instruction in the Execute stage requires data from an immediately preceding load instruction:
- The load instruction cannot forward data during Execute because the data has not yet been fetched from memory (`alu_result` holds the memory address, not data).
- The pipeline detects `mem_read == 1` and asserts `mem_stall`, freezing the pipeline for 1 clock cycle.
- Once the read data arrives in the Memory stage, it is forwarded across the `fwd_mem_data` path into the ALU, incurring only a single stall bubble.

---

## 3.8 Privileged Control & Status Register Unit (`rv_csr`)

Machine-mode and Supervisor-mode privileges are governed by [`backend/rv_csr/rv_csr.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_csr/rv_csr.v):

### Implemented Architectural CSRs
| CSR Address | Register Name | Privilege | Implemented Bitfields & Functional Description |
| :---: | :--- | :---: | :--- |
| `0x300` | `mstatus` | M-Mode | Machine status: `MIE` (bit 3), `MPIE` (bit 7), `MPP` (bits 12:11). |
| `0x301` | `misa` | M-Mode | Hardwired to `64'h8000000000001100` (Base RV64, 'I' bit 8, 'M' bit 12). |
| `0x304` | `mie` | M-Mode | Interrupt enable: `MEIE` (external, bit 11), `MTIE` (timer, bit 7), `MSIE` (soft, bit 3). |
| `0x305` | `mtvec` | M-Mode | Machine trap vector base address (`BASE[63:2]`) and mode (`MODE[1:0]`). |
| `0x340` | `mscratch`| M-Mode | 64-bit dedicated scratchpad register for exception handler context saving. |
| `0x341` | `mepc` | M-Mode | Machine exception program counter: saves interrupted instruction PC on trap. |
| `0x342` | `mcause` | M-Mode | Trap cause code: Interrupt flag (bit 63) and exception code (`[62:0]`). |
| `0x343` | `mtval` | M-Mode | Bad address or faulting instruction representation. |
| `0x344` | `mip` | M-Mode | Machine interrupt pending: `MEIP` (from PLIC), `MTIP` (from RTC), `MSIP` (software). |
| `0xF14` | `mhartid` | M-Mode | Hardware thread ID: Hardwired to parameter `HART_ID` (0 to 4). |

### Atomic CSR Access Operations
The CSR unit supports standard atomic bitwise read-modify-write instructions:
- `CSRRW` (Read/Write): Old CSR value returned to $rd$; new value written from $rs1$.
- `CSRRS` (Read and Set Bits): Bits set in $rs1$ are logically ORed into the CSR.
- `CSRRC` (Read and Clear Bits): Bits set in $rs1$ are cleared (bitwise AND with $\sim rs1$) in the CSR.
- Immediate variants (`CSRRWI`, `CSRRSI`, `CSRRCI`) utilize the 5-bit zero-extended immediate `uimm[4:0]`.


<div style="page-break-after: always;"></div>

# Part IV: Interrupt Architecture & Exception Handling

## 4.1 Platform-Level Interrupt Controller (`plic`) Multi-Core Routing

External peripheral interrupts in the SMVDU TITAN-X SoC are prioritized and routed by the Platform-Level Interrupt Controller ([`backend/plic/plic.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/plic/plic.v)).

The PLIC arbitrates up to **186 external interrupt lines** across **10 target execution contexts** (5 harts $	imes$ Machine and Supervisor privilege modes):

```mermaid
flowchart LR
    subgraph Sources["186 Peripheral Interrupt Sources"]
        UART_IRQ["UART 0..4 IRQs (20..24)"]
        CAN_IRQ["CAN 0..1 IRQs (25..26)"]
        ETH_IRQ["GbE MAC IRQ (27)"]
        USB_IRQ["USB 2.0 IRQ (28)"]
        CRYPTO_IRQ["Crypto IRQs (10..13)"]
        OTHER_IRQ["Expansion IRQs (1..9, 14..19, 29..185)"]
    end

    subgraph PLIC_Core["Platform-Level Interrupt Controller (plic.v)"]
        Pending["Pending Register Array<br/>(186 Latched Bits)"]
        PrioReg["Priority Array<br/>(186 x 3-bit Priorities)"]
        EnableReg["Context Enables<br/>(10 Contexts x 186 Bits)"]
        PrioEnc["10x Parallel Priority Encoders<br/>(Max Priority > Threshold)"]
    end

    subgraph Targets["10 Target Execution Contexts"]
        H0_M["Hart 0 Machine Mode"]
        H0_S["Hart 0 Supervisor Mode"]
        H1_M["Hart 1 Machine Mode"]
        H1_S["Hart 1 Supervisor Mode"]
        H2_M["Hart 2 Machine Mode"]
        H2_S["Hart 2 Supervisor Mode"]
        H3_M["Hart 3 Machine Mode"]
        H3_S["Hart 3 Supervisor Mode"]
        H4_M["Hart 4 Monitor Machine Mode"]
        H4_S["Hart 4 Monitor Supervisor Mode"]
    end

    Sources --> Pending
    Pending --> PrioEnc
    PrioReg --> PrioEnc
    EnableReg --> PrioEnc
    PrioEnc --> Targets
```

### 1. Priority Evaluation & Threshold Filtering
- **Source Priorities**: Each interrupt source $k \in [1, 185]$ has a 3-bit priority register (`priority_reg[k]`) programmable from 0 to 7. A priority of 0 disables the interrupt source.
- **Context Thresholds**: Each target context $j \in [0, 9]$ maintains a 3-bit threshold register (`threshold[j]`).
- **Priority Encoder**: Evaluates combinatorially across all active sources:
  $$	ext{best\_src}[j] = rg\max_{k} \Big( 	ext{priority\_reg}[k] \Big) \quad 	ext{where} \quad 	ext{pending}[k] \land 	ext{enable}[j][k] \land (	ext{priority\_reg}[k] > 	ext{threshold}[j])$$
- If a valid candidate is found, `irq_targets[j]` is asserted high, which routes directly to `irq_m_ext` on the corresponding core.

### 2. Interrupt Claim & Completion Protocol
1. **Interrupt Arrival**: A rising edge on an external interrupt line sets the corresponding bit in `pending[k]`.
2. **Notification**: The PLIC priority encoder identifies the highest-priority pending and enabled source above threshold and asserts `irq_targets[j]`.
3. **Claim Read**: The core trap handler reads the context Claim/Complete register:
   - Reading `claim[j]` returns the 8-bit `best_src[j]`.
   - The read atomically clears the corresponding bit in `pending[k]`, preventing duplicate trap triggers.
4. **Service**: The software handler executes the appropriate device driver ISR.
5. **Completion Write**: The handler writes the serviced interrupt ID back to the Claim/Complete register:
   ```verilog
   if (pwdata[7:0] < NUM_SOURCES[7:0])
       pending[pwdata[7:0]] <= 1'b0;
   ```
   This clears the active interrupt state, allowing lower-priority or newly arrived interrupts to be evaluated.

### 3. PLIC Memory-Mapped Register Layout
The PLIC configuration interface is accessed over the APB fabric at base address `0x400C_0000` (or designated PLIC aperture):
- `0x00_0000 - 0x00_02E4`: Source Priority Registers 0 to 185 (4 bytes per source, bits `[2:0]`).
- `0x00_1000 - 0x00_1014`: Pending Bits 0 to 185 (read-only bitmap).
- `0x00_2000 - 0x00_21F8`: Enable Bitmaps (10 contexts $	imes$ 6 words $	imes$ 4 bytes).
- `0x20_0000 + 0x1000 * j`: Context $j$ Priority Threshold (`paddr[3:2] == 2'b00`).
- `0x20_0004 + 0x1000 * j`: Context $j$ Claim / Complete (`paddr[3:2] == 2'b01`).

---

## 4.2 Real-Time Clock (`rtc`) & Timer Interrupt Delivery

Timer interrupts across all five cores are driven by the Real-Time Counter module ([`peripherals/rtc/rtc.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/peripherals/rtc/rtc.v)).

```
    rtc_clk (32.768 kHz)
         |
         v
    +--------------------+
    | 1-bit Toggle Flop  | (rtc_tick_toggle <= ~rtc_tick_toggle)
    +--------------------+
         |
    ================ CDC Boundary (rtc_clk -> clk) ================
         |
         v
    +--------------------+
    | 3-Stage Sync Reg   | (rtc_sync_q: eliminates metastability & skew)
    +--------------------+
         |
         v Edge Detect
    +--------------------+
    | 64-bit mtime Reg   | (Increments monotonically on each detected edge)
    +--------------------+
         |
         +---------------------------------------+
         |                                       |
         v                                       v
    +-------------------------+             +-------------------------+
    | Comparator 0 (Hart 0)   |             | Comparator 4 (Hart 4)   |
    | mtime >= mtimecmp[0]    |             | mtime >= mtimecmp[4]    |
    +-------------------------+             +-------------------------+
         |                                       |
         v                                       v
    timer_irq[0]                            timer_irq[4]
    (Hart 0 MTIP)                           (Hart 4 MTIP)
```

### 1. Clock Domain Crossing & Monotonic Timebase
- **Dual-Clock Architecture**: The counter timebase is derived from the low-frequency `rtc_clk` (32.768 kHz standard watch crystal), allowing real-time tracking even if core clocks are gated.
- **Glitch-Free CDC Synchronizer**: To prevent multi-bit bus synchronization errors, skew, and non-monotonic jumps across the asynchronous clock boundary, `rtc.v` implements a 1-bit toggle pulse synchronizer:
  1. A flip-flop in the `rtc_clk` domain toggles on every rising edge: `rtc_tick_toggle <= ~rtc_tick_toggle`.
  2. The toggle signal is sampled in the primary `clk` domain by a 3-stage synchronizer (`rtc_sync_q[2:0]`).
  3. A transition detector (`rtc_sync_q[2] ^ rtc_sync_q[1]`) pulses high in the `clk` domain, incrementing the 64-bit `mtime` counter by exactly 1.

### 2. Multi-Core Timer Interrupt Generation
`rtc.v` maintains five independent 64-bit comparator registers (`mtimecmp[0]` through `mtimecmp[4]`), one for each hart in the SoC:
- Each comparator continuously monitors the timebase:
  ```verilog
  assign timer_irq[c] = (mtime >= mtimecmp[c]);
  ```
- Output `timer_irq[3:0]` routes directly to `u_core[0..3].irq_m_timer` in `titan_x_top.v:266`.
- Output `timer_irq[4]` routes to `u_mon_core.irq_m_timer` in `titan_x_top.v:304`.
- Software clears the timer interrupt by writing a future timestamp into its respective `mtimecmp` register via the APB slave interface (`0x4001_0000`).

> [!NOTE]
> **Architectural Distinction: RTC vs. CLINT**:
> In the monolithic SoC top-level (`titan_x_top.v`), core timer interrupts are generated directly by `rtc.v`. Software interrupts (`sw_irq[4:0]`) are tied to `5'h0`. A standalone Core-Local Interruptor (`clint.v`), which integrates both software IPIs and timer comparators, exists as a verified module in `backend/clint/` and is documented in Part VII.

---

## 4.3 Trap Entry, Vectoring (`mtvec`), and Return (`mret`) Flow

Trap and exception handling is executed by the control logic within [`backend/rv_execute/rv_execute.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_execute/rv_execute.v) and [`backend/rv_csr/rv_csr.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_csr/rv_csr.v).

### 1. Trap Cause Encodings (`mcause`)
When a trap is taken, the cause register `mcause` captures the trigger condition. Bit 63 indicates whether the trap is an asynchronous interrupt (`1`) or a synchronous exception (`0`):

| `mcause[63]` (Interrupt) | `mcause[62:0]` (Code) | Exception / Interrupt Description | Trigger Source in TITAN-X |
| :---: | :---: | :--- | :--- |
| `1` | `11` | Machine External Interrupt (`MEIP`) | PLIC `irq_targets` asserted |
| `1` | `7` | Machine Timer Interrupt (`MTIP`) | RTC `timer_irq` asserted (`mtime >= mtimecmp`) |
| `1` | `3` | Machine Software Interrupt (`MSIP`) | Software IPI (`sw_irq`) |
| `0` | `2` | Illegal Instruction | Undefined opcode or unauthorized CSR access |
| `0` | `3` | Breakpoint | `EBREAK` instruction execution |
| `0` | `11` | Environment Call from M-mode | `ECALL` instruction in Machine mode |

### 2. Trap Entry Sequence
When an interrupt is pending and globally enabled (`mstatus.MIE = 1`), or when a synchronous exception occurs:
1. **Pipeline Flush**: `flush_raw = branch_taken || exception` is asserted, invalidating younger instructions currently in Fetch and Decode stages.
2. **Context Preservation**:
   - `mepc <= trap_pc`: Saves the 64-bit PC of the interrupted instruction.
   - `mcause <= trap_cause`: Records the trap cause vector.
   - `mstatus.MPIE <= mstatus.MIE`: Preserves previous interrupt enable state.
   - `mstatus.MIE <= 1'b0`: Globally disables interrupts during trap handling.
   - `mstatus.MPP <= current_privilege`: Records previous privilege mode.
3. **Vector Redirection**:
   - The hardware reads `mtvec_out` from `rv_csr.v`.
   - In Direct Mode (`mtvec[1:0] == 2'b00`), the PC redirects directly to `mtvec[63:2] << 2`.
   - `rv_fetch` redirects fetch address to `mtvec_out` and resumes instruction streaming.

### 3. Trap Return (`mret`) Sequence
Upon completion of the service routine, the software handler executes the `MRET` instruction:
1. **Pipeline Pipeline Strobe**: Decode asserts `is_mret = 1`, which pulses `mret_we` in `rv_csr.v`.
2. **State Restoration**:
   - `mstatus.MIE <= mstatus.MPIE`: Restores previous global interrupt enable state.
   - `mstatus.MPIE <= 1'b1`: Sets previous interrupt enable to default.
   - `current_privilege <= mstatus.MPP`: Restores previous operating privilege mode.
   - `mstatus.MPP <= 2'b00`: Clears privilege history.
3. **PC Resumption**:
   - `rv_fetch` captures `branch_target = mepc_out` and asserts `branch_taken = 1`.
   - The processor resumes execution at the exact instruction that was interrupted.


<div style="page-break-after: always;"></div>

# Part V: Memory Hierarchy & Interconnect Subsystems

## 5.1 AXI4 Crossbar Architecture, Arbitration & DECERR Handling

The core communications backbone of the TITAN-X SoC is the 15-Master $	imes$ 9-Slave non-blocking AXI4 switch fabric implemented in [`interconnect/axi4_crossbar/axi4_crossbar.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/interconnect/axi4_crossbar/axi4_crossbar.v).

```mermaid
flowchart TB
    subgraph Masters["15 AXI4 Master Agents"]
        M0_3["M0..M3: Core 0..3 Fetch (Read-Only)"]
        M4_7["M4..M7: Core 0..3 Data (Read/Write)"]
        M8_9["M8..M9: Monitor Core (Fetch & Data)"]
        M10_12["M10..M12: DMA (GbE, PCIe, USB)"]
        M13_14["M13..M14: Unused (Tied Low)"]
    end

    subgraph CrossbarEngine["axi4_crossbar.v Engine"]
        AR_Arb["Read Address Queue & Arbiter<br/>Round-Robin Arbitration"]
        AW_Arb["Write Address Queue & Arbiter<br/>wr_wq[m] Lifetime FIFO"]
        B_Track["b_own[s] Response Tracking FIFO"]
        R_Track["r_own[s] Data Routing FIFO"]
    end

    subgraph Slaves["9 AXI4 Slave Interfaces"]
        S0["Slave 0: DDR4 SDRAM Controller<br/>0x8000_0000 - 0xFFFF_FFFF (2GB)"]
        S1["Slave 1: AXI4-to-AHB / APB Bridge<br/>0x4000_0000 - 0x7FFF_FFFF (1GB)"]
        S2["Slave 2: AXI On-Chip BootROM<br/>0x1000_0000 - 0x1FFF_FFFF (256MB)"]
        S3_8["Slaves 3..8: Hardware DECERR Responders<br/>Returns 2'b11 / 0xDEAD..."]
    end

    Masters --> CrossbarEngine
    CrossbarEngine --> S0
    CrossbarEngine --> S1
    CrossbarEngine --> S2
    CrossbarEngine --> S3_8
```

### 1. Queue-Based Routing Protocol
Earlier revisions suffered from transaction drops when address valid signals deasserted before data phases completed. The production crossbar implements robust FIFO-based routing queues:
- **Write Tracking (`wr_wq[m]`)**: Pushed during the Address Write (`AW`) handshake. Tracks the target slave ID for each outstanding transaction. Write data (`W`) beats route to the slave at the head of the queue until popped by the `WLAST` handshake.
- **Read Tracking (`rd_tgt/cnt`)**: Tracks outstanding read requests per master, popped when the owned `RLAST` beat is accepted.
- **Response Ownership (`b_own[s]`, `r_own[s]`)**: Tracks which master is awaiting write completion (`B`) or read data (`R`), ensuring deterministic return paths without bus contention.

### 2. Hardware DECERR Responders (Slaves 3 to 8)
In [`top/titan_x_top/titan_x_top.v:177-216`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/top/titan_x_top/titan_x_top.v#L177-L216), unmapped crossbar slave ports (Slaves 3 through 8) are wired to non-blocking hardware error responders:
```verilog
for (s = 3; s < 9; s = s + 1) begin : gen_unused_axis
    // ...
    assign axs_bresp[s*2 +: 2]   = 2'b11; // DECERR
    assign axs_rdata[s*64 +: 64] = 64'hDEAD_DEAD_DEAD_DEAD;
    assign axs_rresp[s*2 +: 2]   = 2'b11; // DECERR
    assign axs_rlast[s]          = 1'b1;
end
```
Any transaction directed to unallocated addresses completes safely in 1 cycle, asserting the standard AXI decode error status (`2'b11`) and returning poison data `0xDEAD_DEAD_DEAD_DEAD` without hanging the crossbar or stalling other masters.

---

## 5.2 AXI-to-AHB & APB Peripheral Bridge Subsystem

All on-chip low-speed and communications peripheral registers reside in the Slave 1 memory window (`0x4000_0000`), managed by a two-stage protocol translation bridge:

```
  AXI4 Crossbar (Slave 1)
         |  64-bit AXI4 Transactions (s_aw*, s_w*, s_ar*, s_r*, s_b*)
         v
  +-------------------------------------+
  | axi4_to_ahb.v                       | (Translates AXI4 bursts to 32-bit AHB-Lite transfers)
  +-------------------------------------+
         |  haddr[31:0], hwdata[31:0], hrdata[31:0], hwrite, htrans
         v
  +-------------------------------------+
  | APB Address Decoder / Multiplexer   | (titan_x_top.v:399-439)
  +-------------------------------------+
         |  paddr[31:0], pwdata[31:0], pwrite, penable, psel_*
         +-----------------+-----------------+-----------------+
         |                 |                 |                 |
         v                 v                 v                 v
     UART 0..4          CAN 0..1            RTC            AES / DRBG
```

### 1. AXI4-to-AHB Conversion (`interconnect/axi4_to_ahb/axi4_to_ahb.v`)
- Translates 64-bit wide AXI4 transactions into sequential 32-bit pipelined AHB transfers.
- Buffers burst lengths (`awlen`/`arlen`), generating sequential AHB addresses with single-cycle wait states.
- Handshakes with AXI `B` and `R` channels to signal completion once AHB `hready` asserts.

### 2. APB Decoder & Bus Muxing
- The top-level AHB-to-APB glue logic maps AHB control strobes directly into standard APB phase signals: `psel = htrans[1]`, `penable = htrans[1]`, `pwrite = hwrite`.
- Sub-decoders decode `paddr[31:12]` into 17 peripheral select lines (`psel_uart0`, `psel_rtc`, `psel_aes`, etc.).
- Read data from all active peripherals is multiplexed into `prdata_mux[31:0]` and returned over AHB `hrdata`.

---

## 5.3 DDR4 Memory Controller (`ddr_ctrl_top`) & Bank Scheduler

High-density main memory is managed by the synthesizable DDR4 controller in [`memory/ddr_ctrl_top/ddr_ctrl_top.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/memory/ddr_ctrl_top/ddr_ctrl_top.v).

### 1. Architecture & Sub-Modules
- **AXI4 Slave Frontend**: Accepts read and write requests from Crossbar Slave 0 at base address `0x8000_0000`.
- **Command Scheduler (`memory/ddr_scheduler/ddr_scheduler.v`)**: Implements bank-conflict-aware scheduling:
  - Reorders pending requests to favor open-row hits over row conflicts.
  - Interleaves accesses across 4 bank groups (`ddr_bg[1:0]`) and 8 banks (`ddr_ba[2:0]`).
- **Auto-Refresh Engine**: Dispatches periodic `REFRESH` commands every 1,560 clock cycles (7.8 $\mu$s at 200 MHz), satisfying JEDEC DDR4 temperature and refresh interval constraints.
- **Physical Interface (`memory/ddr_phy_if/ddr_phy_if.v`)**: Generates differential clock pairs `ddr_ck_p` and `ddr_ck_n`, drives command strobes (`ddr_cs_n`, `ddr_ras_n`, `ddr_cas_n`, `ddr_we_n`), and manages bidirectional `ddr_dq[63:0]` and differential data strobes `ddr_dqs_p/n[7:0]`.

### 2. Top-Level Integration & Tie-Off Details
In [`top/titan_x_top/titan_x_top.v:331-335`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/top/titan_x_top/titan_x_top.v#L331-L335):
```verilog
assign ddr_reset_n = rst_n;
assign ddr_odt     = 1'b0;
assign ddr_act_n   = 1'b1;
```
Pin `ddr_act_n` is tied high, configuring the physical interface for standard non-activated command sequences, and on-die termination `ddr_odt` is disabled for simulation simplicity.

---

## 5.4 Standalone Cache Architecture (`rv_icache`, `rv_dcache`, `l2_cache_top`)

To ensure absolute technical transparency, the table below documents the architectural status of the cache hierarchy within the repository:

| Module Name | File Location | Cache Geometry | Implementation Status | Integration Status in SoC Baseline |
| :--- | :--- | :--- | :---: | :--- |
| **`rv_icache`** | `frontend/rv_icache/rv_icache.v` | 32KB, 4-Way, 64B Line | Fully Synthesizable | **Standalone IP** (Not connected in `rv_core_top`) |
| **`rv_dcache`** | `backend/rv_dcache/rv_dcache.v` | 32KB, 4-Way, 64B Line | Fully Synthesizable | **Standalone IP** (Not connected in `rv_core_top`) |
| **`l2_cache_top`**| `memory/l2_cache_top/l2_cache_top.v`| 2MB, 16-Way, 4 Banks | Fully Synthesizable | **Unconnected** (Floating pins in `titan_x_top.v`) |
| **`l2_snoop_filter`**| `memory/l2_cache_top/l2_snoop_filter.v`| Directory Snoop Filter| Formal Z3 BMC Verified | **Unconnected** (MESI invalidation ports idle) |

### 1. Standalone L1 Instruction Cache (`rv_icache.v`)
- **Geometry**: 32KB total capacity, 4-way set-associative, 64-byte line width (512 lines, 128 sets).
- **Replacement Policy**: Pseudo-LRU (tree-based bit-level replacement).
- **Bus Interface**: Issues 64-byte burst reloads (`arlen = 8'd7`) over AXI4 master upon cache misses.
- **Verification**: Verified with self-checking testbench `tb_rv_icache.v` and `tb_fresh_rv_icache.v`.

### 2. Standalone L1 Data Cache (`rv_dcache.v`)
- **Geometry**: 32KB total capacity, 4-way set-associative, 64-byte line width.
- **Write Policy**: Write-back with write-allocate.
- **ECC Protection**: Implements SECDED (Single Error Correction, Double Error Detection) Hamming code per 64-bit word.
- **Verification**: Verified with self-checking testbench `tb_rv_dcache.v` and `tb_fresh_rv_dcache.v`.

### 3. Standalone Shared L2 Cache (`l2_cache_top.v`)
- **Geometry**: 2MB capacity, 16-way set-associative, partitioned across four 512KB SRAM macro banks.
- **MESI Coherence Directory**: Tracks line states (Modified, Exclusive, Shared, Invalid) across the 4 application cores via `l2_snoop_filter.v`.
- **Top-Level Integration Status**: While instantiated in `titan_x_top.v:342`, only `.clk` and `.rst_n` are connected. The application cores communicate directly with the AXI4 crossbar, bypassing L2 cache SRAMs.


<div style="page-break-after: always;"></div>

# Part VI: Integrated Communications, Video & Security Peripherals

## 6.1 Industrial Serial Peripherals (UART 0..4, CAN 0..1)

To service industrial telemetry, diagnostic consoles, and fieldbus networking, TITAN-X integrates seven industrial serial controllers into the APB fabric ([`top/titan_x_top/titan_x_top.v:533-541`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/top/titan_x_top/titan_x_top.v#L533-L541)):

### 1. 16550-Compatible UART Controllers (`u_uart0` to `u_uart4`)
- **RTL Module**: [`peripherals/uart_16550/uart_16550.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/peripherals/uart_16550/uart_16550.v)
- **Aperture & Mapping**:
  - `u_uart0`: Base `0x4000_0000` (Dedicated System Console, PLIC IRQ 20)
  - `u_uart1`: Base `0x4000_1000` (Peripheral Channel 1, PLIC IRQ 21)
  - `u_uart2`: Base `0x4000_2000` (Peripheral Channel 2, PLIC IRQ 22)
  - `u_uart3`: Base `0x4000_3000` (Peripheral Channel 3, PLIC IRQ 23)
  - `u_uart4`: Base `0x4000_4000` (Peripheral Channel 4, PLIC IRQ 24)
- **Key Features**:
  - 16-byte Transmit and Receive FIFOs with programmable interrupt trigger levels (1, 4, 8, 14 bytes).
  - Programmable baud rate generator with 16-bit divisor latch (DLL/DLM).
  - Standard framing: 5, 6, 7, or 8 data bits; 1, 1.5, or 2 stop bits; odd/even/mark/space/no parity.
  - Complete status reporting: Overrun Error (OE), Parity Error (PE), Framing Error (FE), Break Interrupt (BI), Transmitter Holding Register Empty (THRE), and Transmitter Empty (TEMT).

### 2. CAN 2.0B Fieldbus Controllers (`u_can0`, `u_can1`)
- **RTL Module**: [`peripherals/can_controller/can_controller.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/peripherals/can_controller/can_controller.v)
- **Aperture & Mapping**:
  - `u_can0`: Base `0x400B_0000` (Channel 0, PLIC IRQ 25)
  - `u_can1`: Base `0x400C_0000` (Channel 1, PLIC IRQ 26)
- **Protocol Implementation**:
  - Full compliance with Bosch CAN 2.0B specifications.
  - Supports 11-bit Standard and 29-bit Extended identifier frame formats.
  - Programmable Bit Timing Logic (BTL) supporting transmission speeds up to 1 Mbps.
  - Multi-stage message filtering using acceptance mask and code registers (AMR/ACR).
  - Triple-transmit buffer management with automatic retransmission on arbitration loss or bus error.

---

## 6.2 High-Speed Networking & Expansion (GbE MAC, PCIe Gen2, USB 2.0)

High-bandwidth external I/O is managed by three autonomous bus master peripherals integrated directly into the 15x9 AXI4 crossbar:

```
  +-------------------------------------------------------------+
  |                   AXI4 Crossbar Matrix                      |
  +-------------------------------------------------------------+
        ^                           ^                         ^
        | M10 (Read/Write)          | M11 (Read/Write)        | M12 (Read/Write)
        v                           v                         v
  +-------------------+     +-------------------+     +-------------------+
  | Gigabit Ethernet  |     | PCI Express 2.0   |     | USB 2.0 OTG       |
  | MAC (u_gem)       |     | Endpoint (u_pcie) |     | Link (u_usb)      |
  +-------------------+     +-------------------+     +-------------------+
        |                           |                         |
        v                           v                         v
   GMII / MII PHY             PIPE 2.0 Interface         ULPI Transceiver
```

### 1. Gigabit Ethernet MAC (`u_gem`)
- **RTL Module**: [`peripherals/gem_ethernet/gem_ethernet.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/peripherals/gem_ethernet/gem_ethernet.v)
- **Interconnect Binding**: AXI4 Master 10 (`axm_*[10]`) for scatter-gather DMA; APB Slave at `0x4002_0000` (`psel_gem`); PLIC IRQ 27.
- **Physical Clocks**: Operates with transmit clock `eth_tx_clk` and receive clock `eth_rx_clk` (125 MHz for 1000BASE-T; 25 MHz for 100BASE-TX).
- **Features**: Hardware CRC32 generation and checking; 64-entry address filter; automatic pause frame flow control (IEEE 802.3x).

### 2. PCI Express Gen2 x1 Endpoint (`u_pcie`)
- **RTL Module**: [`peripherals/pcie_top/pcie_top.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/peripherals/pcie_top/pcie_top.v)
- **Interconnect Binding**: AXI4 Master 11 (`axm_*[11]`) for host memory DMA; Intel PIPE interface [`peripherals/pcie_pipe_if/pcie_pipe_if.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/peripherals/pcie_pipe_if/pcie_pipe_if.v) running at 125/250 MHz.
- **Protocol Capabilities**: Supports Gen1 (2.5 GT/s) and Gen2 (5.0 GT/s) link speeds; autonomous Transaction Layer Packet (TLP) generation and decoding; 128-byte Maximum Payload Size (MPS).

### 3. USB 2.0 On-The-Go Link Controller (`u_usb`)
- **RTL Module**: [`storage/usb_otg/usb_otg.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/storage/usb_otg/usb_otg.v)
- **Interconnect Binding**: AXI4 Master 12 (`axm_*[12]`) for endpoint buffer DMA; APB Slave at `0x4003_0000` (`psel_usb`); PLIC IRQ 28.
- **Physical Interface**: Standard UTMI+ Low-Pin Interface (ULPI) synchronous to 60 MHz `ulpi_clk`.
- **Modes**: High-Speed (480 Mbps) and Full-Speed (12 Mbps) operations; dual-role host/device negotiation.

---

## 6.3 Hardware Root-of-Trust & Cryptographic Enclave

The cryptographic subsystem provides hardware-isolated encryption, authentic random bit generation, and secure boot verification:

```
                          rst_n (External Reset)
                                    |
                                    v
  +-------------------------------------------------------------------+
  | secure_boot.v (0x400A_0000)                                       |
  | Reads eNVM Fuses (0x4009_0000) & BootROM (0x1000_0000)            |
  | Authenticates firmware manifest signature                         |
  +-------------------------------------------------------------------+
              |                                     |
    Authentication PASS                   Authentication FAIL
              |                                     |
              v                                     v
     boot_pass asserted                     boot_fail asserted
     core_rst_n <= 1'b1                     Cores held in reset
     Cores begin execution                  System lockdown
```

### 1. Hardware AES Engine (`u_aes`)
- **RTL Module**: [`peripherals/aes_engine/aes_engine.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/peripherals/aes_engine/aes_engine.v)
- **Mapping**: APB Slave at `0x4008_0000` (`psel_aes`); PLIC IRQ 11.
- **Specifications**: Compliant with NIST FIPS PUB 197. Supports 128-bit, 192-bit, and 256-bit cryptographic keys.
- **Throughput**: 10 cycles per 128-bit block (AES-128); 14 cycles per block (AES-256). Includes hardware Key Expansion coprocessor.

### 2. NIST SP 800-90A Deterministic Random Bit Generator (`u_drbg`)
- **RTL Module**: [`security/drbg/drbg.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/security/drbg/drbg.v)
- **Mapping**: APB Slave at `0x4007_0000` (`psel_drbg`); PLIC IRQ 10.
- **Function**: Implements Hash_DRBG and HMAC_DRBG algorithms seeded from the on-chip entropy accumulator (`trng_seed[127:0]`), supporting periodic automatic re-seeding and health monitoring.

### 3. Secure Boot Authenticator (`u_secure_boot`)
- **RTL Module**: [`security/secure_boot/secure_boot.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/security/secure_boot/secure_boot.v)
- **Mapping**: APB Slave at `0x400A_0000` (`psel_boot`).
- **Gating Mechanism**: Gating logic in `titan_x_top.v:76` prevents the application cores from executing instructions until `boot_pass` asserts or `bypass_secure_boot` is set.
- **Companion Storage**: Interacts with [`security/envm_ctrl/envm_ctrl.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/security/envm_ctrl/envm_ctrl.v) at `0x4009_0000` to read hardware-fused public keys.

---

## 6.4 Real-Time Vision & Display Pipeline (MIPI CSI-2, ISP, HDMI)

TITAN-X incorporates dedicated imaging hardware designed for real-time camera capture and video display:

```
  Camera Sensor D-PHY
         |
         v
  +---------------------+
  | mipi_csi2_rx.v      | (4-lane CSI-2 RX, 800 Mbps/lane, rxbyteclkhs = 100 MHz)
  +---------------------+
         |
         | AXI-Stream (isp_tdata, isp_tvalid, isp_tlast, isp_tuser)
         v
  +---------------------+
  | isp_pipeline.v      | (Bayer CFA Demosaic, White Balance, Gamma Correction)
  +---------------------+
         |
         | m_axis_tdata (UNCONNECTED in titan_x_top.v)
         v
     [ Floating ]

  +---------------------+
  | hdmi_ctrl.v         | (1080p60 TMDS Serializer: s_axis_tdata tied to 32'h0)
  +---------------------+
         |
         v
   HDMI TMDS Output Pins (tmds_clk_p/n, tmds_data_p/n)
```

### 1. MIPI CSI-2 4-Lane RX (`u_mipi`)
- **RTL Module**: [`video/mipi_csi2_rx/mipi_csi2_rx.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/video/mipi_csi2_rx/mipi_csi2_rx.v)
- **Clock & Signaling**: Operates on `mipi_rxbyteclkhs` (100 MHz byte clock from camera D-PHY).
- **Packet Handling**: Unpacks 4-lane raw byte streams, detects Start-of-Transmission (SoT) sequences, checks packet header ECC and payload CRC16, and outputs RAW8/RAW10/RAW12 pixels.
- **Integration**: In `titan_x_top.v:548-553`, `m_axis_tdata` directly feeds `isp_pipeline` via internal bus `isp_tdata`.

### 2. Hardware Image Signal Processor (`u_isp`)
- **RTL Module**: [`video/isp_pipeline/isp_pipeline.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/video/isp_pipeline/isp_pipeline.v)
- **Mapping**: APB control registers at `0x4005_0000` (`psel_isp`).
- **Processing Stages**:
  1. Black level calibration: Subtracts sensor pedestal dark currents.
  2. Bayer CFA demosaicing: $3 	imes 3$ kernel reconstructing full RGB triplets from BGGR/RGGB Bayer matrices.
  3. Color correction matrix (CCM) and white balance gain multipliers.
  4. Gamma correction lookup table (LUT).

### 3. HDMI 1.4 Display Controller (`u_hdmi`)
- **RTL Module**: [`video/hdmi_ctrl/hdmi_ctrl.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/video/hdmi_ctrl/hdmi_ctrl.v)
- **Mapping**: APB control registers at `0x4006_0000` (`psel_hdmi`).
- **Timing & Clocks**: Driven by pixel clock `hdmi_clk_pixel` (148.5 MHz for 1080p60) and 5x/10x serial TMDS clock `hdmi_clk_tmds` (742.5 MHz).
- **Physical Output**: Encodes 24-bit RGB into DC-balanced 10-bit TMDS words across three differential data pairs (`tmds_data_p/n[2:0]`) and one differential clock pair (`tmds_clk_p/n`).

> [!IMPORTANT]
> **Engineering Disclosure on Video Pipeline Routing**:
> In the top-level RTL [`top/titan_x_top/titan_x_top.v:555-568`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/top/titan_x_top/titan_x_top.v#L555-L568):
> - The camera stream connects from `mipi_csi2_rx` to `isp_pipeline` via `isp_tdata`.
> - However, the output of `isp_pipeline` (`m_axis_tdata`) is left floating.
> - The video input of `hdmi_ctrl` (`s_axis_tdata`) is tied low to `32'h0`.
> In a complete display flow, the ISP stream would be written to DDR4 framebuffer memory by a Video DMA engine (`vdma.v`), and read back from DDR4 to HDMI. `vdma.v` exists as a standalone module in `video/vdma/` and is documented in Part VII.


<div style="page-break-after: always;"></div>

# Part VII: Standalone Subsystem IP Catalog

## 7.1 Virtual Memory Subsystem (Sv39 MMU, 64-Entry TLB, 3-Level PTW)

While address translation is currently bypassed in the monolithic `rv_core_top` datapath, the repository contains a fully synthesizable and verified Sv39 virtual memory subsystem:

```mermaid
flowchart TB
    subgraph MMU_Architecture["Sv39 Virtual Memory Architecture (rv_mmu.v)"]
        VA_Input["64-bit Virtual Address (va_req)<br/>VPN[2] (38:30) | VPN[1] (29:21) | VPN[0] (20:12) | Offset (11:0)"]
        SATP["satp CSR<br/>MODE: Sv39 (4'd8) | ASID (16-bit) | PPN (44-bit)"]
        
        TLB["64-Entry Fully Associative TLB (rv_tlb.v)<br/>CAM Match on VPN + ASID"]
        PTW["3-Level Hardware Page Table Walker (rv_ptw.v)<br/>Autonomous AXI4 PTW Master"]
        FaultGen["Page Fault Exception Logic<br/>Load/Store/Instruction Page Fault"]
        PA_Mux["Physical Address Output<br/>PPN[43:0] | Offset[11:0] (40-bit PA)"]
    end

    VA_Input --> TLB
    SATP --> TLB
    SATP --> PTW
    TLB -->|Hit (1-Cycle Latency)| PA_Mux
    TLB -->|Miss| PTW
    PTW -->|3-Level Tree Traversal| TLB
    PTW -->|PTE Permission Violation| FaultGen
    PA_Mux --> pa_out
```

### 1. Top-Level MMU Wrapper (`backend/rv_mmu/rv_mmu.v`)
- **Address Translation Modes**: Governed by the `satp` CSR. When `satp.MODE == 4'd8` and CPU privilege is Supervisor (`S`) or User (`U`), Sv39 translation is enforced. In Machine mode (`M`), translation is disabled, and physical addresses pass through unchanged.
- **Address Mapping**: Translates 39-bit virtual addresses (`VA[38:0]`) to 40-bit physical addresses (`PA[39:0]`) across 4KB base pages, 2MB megapages, and 1GB gigapages.
- **TLB Shootdown**: Supports `SFENCE.VMA` instructions with optional ASID (`sfence_asid_en`) and virtual address (`sfence_va_en`) invalidation filters.
- **Verification Evidence**: Validated with unit testbenches `tb_rv_mmu.v` and `tb_fresh_rv_mmu.v`.

### 2. 64-Entry Fully Associative Translation Lookaside Buffer (`backend/rv_tlb/rv_tlb.v`)
- **Capacity**: 64 translation entries matching VPN and ASID.
- **Lookup Latency**: 1 clock cycle on a TLB hit.
- **Replacement Policy**: Pseudo-LRU bit replacement.
- **Verification Evidence**: Validated with unit testbenches `tb_rv_tlb.v` and `tb_fresh_rv_tlb.v`.

### 3. 3-Level Hardware Page Table Walker (`backend/rv_ptw/rv_ptw.v`)
- **Traversal Scheme**: Upon a TLB miss, the PTW autonomously walks the in-memory radix tree:
  - Step 1: Traverses Level 2 Page Table Entry (PTE) at `satp.PPN * 4096 + VPN[2] * 8`.
  - Step 2: Traverses Level 1 PTE at `PTE2.PPN * 4096 + VPN[1] * 8`.
  - Step 3: Traverses Level 0 PTE at `PTE1.PPN * 4096 + VPN[0] * 8`.
- **Fault Detection**: Detects reserved bit settings, invalid PTEs (`V=0`), read/write/execute permission violations, and misaligned superpages.
- **Verification Evidence**: Validated with unit testbenches `tb_rv_ptw.v` and `tb_fresh_rv_ptw.v`.

---

## 7.2 Physical Memory Protection (`rv_pmp`)

Memory isolation across operational security enclaves is provided by the standalone Physical Memory Protection module ([`backend/rv_pmp/rv_pmp.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_pmp/rv_pmp.v)):

### Microarchitectural Specification
- **Entries**: 8 independent configurable protection regions per core.
- **Modes**: Implements standard RISC-V Privileged Specification v1.12 addressing modes:
  - `OFF` (`A=2'b00`): Region disabled.
  - `TOR` (`A=2'b01`): Top-of-Range matching (`pmpaddr[i-1] <= addr < pmpaddr[i]`).
  - `NA4` (`A=2'b10`): Naturally aligned 4-byte region.
  - `NAPOT` (`A=2'b11`): Naturally aligned power-of-two region ($2^{n+3}$ bytes).
- **Permissions**: Independent Read (`R`), Write (`W`), and Execute (`X`) access locks.
- **Lock Bit (`L`)**: Prevents modification of entry configuration until system reset and enforces rules even in Machine mode.
- **Verification Evidence**: Validated with unit testbenches `tb_rv_pmp.v` and `tb_fresh_rv_pmp.v`.

---

## 7.3 Double-Precision Floating-Point Unit (`rv_fpu`)

High-precision scientific computation is implemented in the standalone IEEE 754-2008 floating-point unit ([`backend/rv_fpu/rv_fpu.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_fpu/rv_fpu.v)):

### Microarchitectural Specification
- **Supported Standards**: IEEE 754-2008 Single-Precision (32-bit `F`) and Double-Precision (64-bit `D`).
- **Pipeline Depth**: 4-stage balanced pipeline for add/sub/mul operations; multi-cycle iterative engine for divide and square root.
- **Operations Supported**:
  - Arithmetic: `FADD`, `FSUB`, `FMUL`, `FDIV`, `FSQRT`.
  - Fused Multiply-Add: `FMADD`, `FMSUB`, `FNMADD`, `FNMSUB` ($r = \pm (a 	imes b) \pm c$).
  - Conversions: Float-to-Float (`FCVT.S.D`, `FCVT.D.S`), Float-to-Integer (`FCVT.W.D`, `FCVT.L.D`), and Integer-to-Float (`FCVT.D.W`, `FCVT.D.L`).
  - Comparisons: `FEQ`, `FLT`, `FLE`, `FMIN`, `FMAX`.
  - Sign Injection & Movement: `FSGNJ`, `FSGNJN`, `FSGNJX`, `FMV.X.D`, `FMV.D.X`.
- **Rounding Modes**: Round to Nearest / Even (`RNE`), Round to Zero (`RTZ`), Round Down (`RDN`), Round Up (`RUP`), Round to Maximum Magnitude (`RMM`), and Dynamic (`DYN` via `frm` CSR).
- **Exception Telemetry**: Accurately flags Invalid Operation (`NV`), Division by Zero (`DZ`), Overflow (`OF`), Underflow (`UF`), and Inexact (`NX`).
- **Verification Evidence**: Validated with self-checking directed testbench `tb_rv_fpu.v` and regression suite `tb_fresh_rv_fpu.v`.

---

## 7.4 Branch Prediction Unit (`rv_bpu`)

Advanced dynamic branch prediction is encapsulated in the tournament branch predictor ([`frontend/rv_bpu/rv_bpu.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/frontend/rv_bpu/rv_bpu.v)):

### Microarchitectural Specification
- **Tournament Predictor Structure**:
  - Local History Table: 2,048 entries of 2-bit saturating counters indexed by `PC[11:1]`.
  - Global History Register (GHR): 12-bit shift register capturing global branch direction history.
  - Gshare Predictor: 4,096 entries of 2-bit saturating counters indexed by `PC[12:1] ^ GHR`.
  - Meta-Predictor: 4,096 entries of 2-bit counters dynamically choosing between Local and Gshare predictions.
- **Branch Target Buffer (BTB)**: 512-entry direct-mapped target cache storing target branch PCs.
- **Lookup Latency**: 1 clock cycle (registered output synchronized with fetch stage).
- **Verification Evidence**: Validated with unit testbenches `tb_rv_bpu.v` and `tb_fresh_rv_bpu.v`.

---

## 7.5 Core-Local Interruptor (`clint`)

The Core-Local Interruptor ([`backend/clint/clint.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/clint/clint.v)) provides standard RISC-V inter-processor interrupts (IPI) and timekeeping:

### Microarchitectural Specification
- **Harts Supported**: 5 execution threads (4 application harts + 1 monitor hart).
- **Registers**:
  - Software Interrupt Pending (`msip[0..4]`): 32-bit registers mapped at `0x0000 - 0x0013`. Writing bit 0 asserts an inter-processor interrupt to the targeted hart.
  - Timer Comparator (`mtimecmp[0..4]`): 64-bit comparators mapped at `0x4000 - 0x4027`.
  - Real-Time Counter (`mtime`): 64-bit free-running counter mapped at `0xBFF8 - 0xBFFF`.
- **Interrupt Strobes**: Asserts `msip` (Software Interrupt) and `mtip` (Timer Interrupt) when `mtime >= mtimecmp`.
- **Verification Evidence**: Validated with unit testbenches `tb_clint.v` and `tb_fresh_clint.v`.

---

## 7.6 Video DMA & Autonomous Storage Controllers

### 1. Video DMA Controller (`video/vdma/vdma.v`)
- **Role**: Bridges streaming pixel data between video peripherals and system DDR4 memory.
- **Channels**:
  - Stream-to-Memory-Mapped (S2MM): Captures AXI-Stream pixels from `isp_pipeline` and buffers frames to DDR4 via AXI4 Master port (M13).
  - Memory-Mapped-to-Stream (MM2S): Reads framebuffers from DDR4 and streams RGB pixels to `hdmi_ctrl`.
- **Buffering**: Implements hardware triple-buffering with circular pointer management to prevent tearing.
- **Verification Evidence**: Validated with unit testbench `tb_vdma.v`.

### 2. MultiMediaCard / eMMC Storage Controller (`storage/mmc_controller/mmc_controller.v`)
- **Role**: High-capacity block storage interface for eMMC 5.1 and SD cards.
- **Host Interface**: 32-bit APB control registers with dedicated internal Scatter-Gather DMA engine (reserved for crossbar Master 14).
- **Signaling**: 1-bit, 4-bit, and 8-bit bus widths up to 52 MHz clock rates.
- **Verification Evidence**: Validated with unit testbench `tb_mmc_controller.v`.

### 3. Quad-SPI Flash Controller (`storage/qspi_controller/qspi_controller.v`)
- **Role**: High-speed interface to external NOR flash memories for boot firmware and execution-in-place (XIP).
- **Modes**: Standard SPI (1-bit), Dual-SPI (2-bit), and Quad-SPI (4-bit) operation.
- **Verification Evidence**: Validated with unit testbench `tb_qspi_controller.v`.

---

## 7.7 Repository Integration Roadmap for Standalone IP

The following table provides the clear engineering blueprint for integrating these 25 verified standalone modules into the monolithic SoC top-level in subsequent revisions:

| Standalone IP Module | Target Integration Location | Integration Steps & Netlist Changes Required |
| :--- | :--- | :--- |
| **`rv_fpu.v`** | Inside `rv_core_top.v` (EX Stage) | Un-ground `fpu_result`, `fpu_valid`, `fpu_done` in `rv_execute.v`. Wire FP register file and decode FP opcodes (`0x07`, `0x27`, `0x53`). |
| **`rv_icache.v`** | Between `rv_fetch.v` and AXI4 `imem` | Insert `rv_icache` between fetch PC generator and crossbar Master port. Expand crossbar transfers to 64-byte burst reloads (`arlen=7`). |
| **`rv_dcache.v`** | Between `rv_mem.v` and AXI4 `dmem` | Insert `rv_dcache` between memory stage and crossbar Master port. Wire dirty line writeback channel. |
| **`l2_cache_top.v`** | Crossbar Slave 3 & DDR4 Master | Connect Slave 3 AXI ports to `l2_cache_top.s_*`. Remove Slave 3 from DECERR responder loop. Route L2 master port `m_*` to DDR4 controller. |
| **`rv_mmu.v` / `rv_tlb.v`**| Inside `rv_core_top.v` | Insert MMU between address generation in Execute/Fetch and cache/bus interfaces. Wire `satp` CSR and PTW bus master. |
| **`rv_bpu.v`** | Inside `rv_fetch.v` | Connect `fetch_pc` to BPU query port; connect `pred_target` to `rv_fetch` PC multiplexer; route branch resolution from Execute to BPU update. |
| **`clint.v`** | APB Fabric at `0x400D_0000` | Instantiate in `titan_x_top.v` APB address decoder; wire `msip[4:0]` to core `sw_irq[4:0]`; un-ground `sw_irq`. |
| **`vdma.v`** | Crossbar Master 13 & Video Fabric | Connect VDMA master port to crossbar Master 13; connect `s_axis_s2mm` to ISP output `m_axis_tdata`; connect `m_axis_mm2s` to HDMI input `s_axis_tdata`. |


<div style="page-break-after: always;"></div>

# Part VIII: Verification Evidence & Test Traceability

## 8.1 Multi-Tier Verification Methodology

The SMVDU TITAN-X SoC baseline is validated through a rigorous multi-tier verification strategy that combines unit-level directed simulations, formal bounded model checking, UVM constrained-random environment testing, code coverage closure, and multi-core firmware benchmark bring-up:

```mermaid
flowchart TD
    subgraph Tier1["Tier 1: Unit & Leaf Module Directed Simulation"]
        TB109["109 Self-Checking Directed Testbenches<br/>(Every module exercised in isolation)"]
    end

    subgraph Tier2["Tier 2: Mathematical Formal Verification"]
        Z3["Yosys SMT2 + Z3 Theorem Prover<br/>(Bounded Model Checking on Critical Control Paths)"]
    end

    subgraph Tier3["Tier 3: Interconnect UVM Constrained-Random"]
        UVM["UVM AXI4 Environment<br/>(100 Randomized Transactions & Scoreboard)"]
    end

    subgraph Tier4["Tier 4: Code Coverage Analysis"]
        Coverage["Verilator Code Coverage Instrumentation<br/>(>77.4% Line Coverage on Core Pipeline)"]
    end

    subgraph Tier5["Tier 5: System-Level SoC Integration & Boot"]
        SoC_TBs["29/29 SoC Integration Suite & Multi-Core Boot<br/>(Concurrent execution across 5 Harts)"]
    end

    Tier1 --> Tier2 --> Tier3 --> Tier4 --> Tier5
```

---

## 8.2 Directed Simulation Suite (109 Unit TBs & SoC Integration)

Every module in the repository is accompanied by an in-tree self-checking directed testbench:
- **109 Unit Testbenches**: Span every pipeline stage, arithmetic functional block, peripheral link controller, and memory wrapper. Testbenches inject edge-case stimuli (e.g. boundary shifts, signed division overflows, address wrap-arounds, FIFO full/empty assertions) and verify outputs against behavioral reference models.
- **29 SoC Integration Tests**: Implemented in [`top/titan_x_top/tb_titan_x_top.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/top/titan_x_top/tb_titan_x_top.v). Exercises end-to-end multi-core execution, memory transactions across DDR4, APB peripheral register reads/writes, interrupt delivery via PLIC and RTC, and AXI DECERR responder generation.
- **Result**: 100% pass rate across the entire test suite.

---

## 8.3 Formal Property Verification (SymbiYosys / Z3 SMT-BMC Proofs)

To mathematically prove safety invariants that are difficult to cover exhaustively through directed simulation, four critical control modules were modeled in SMT-LIB2 and formally proved using the **Z3 Theorem Prover** and **Yosys SMT2 Engine**:

| Target Module | SVA Harness File | SMT-LIB2 Model | BMC Bound | Formal Verification Status | Mathematical Invariants Proven |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **`rv_regfile`** | `formal/sva/rv_regfile_formal.sv` | `formal/proofs/rv_regfile.smt2` | **25 Cycles** | **PASSED** | 1. Zero-register invariant: $x0 \equiv 0$ under all write conditions.<br>2. Read-after-write transparent forwarding.<br>3. Independent 2R/1W port isolation without cross-port corruption. |
| **`rv_fetch`** | `formal/sva/rv_fetch_formal.sv` | `formal/proofs/rv_fetch.smt2` | **20 Cycles** | **PASSED** | 1. 32-bit instruction alignment invariant: $PC \equiv 0 \pmod 4$.<br>2. Single-cycle branch redirect priority over sequential increment.<br>3. AXI-Lite address stability during interconnect wait-states. |
| **`l2_snoop_filter`**| `formal/sva/l2_snoop_filter_formal.sv`| `formal/proofs/l2_snoop_filter.smt2`| **20 Cycles** | **PASSED** | 1. Core sharer bitmask consistency across invalidations.<br>2. Deterministic MESI transition ordering.<br>3. Zero spurious multi-core snoops when lines are unshared. |
| **`axi4_crossbar`** | `formal/sva/axi4_crossbar_formal.sv`| `formal/proofs/axi4_crossbar.smt2` | **10 Cycles** | **PASSED** | 1. Mutual exclusion on slave grants: $\sum 	ext{grant}_s \le 1$.<br>2. Absence of write-data interleaving across concurrent bursts.<br>3. Deterministic transaction ID steering from master to slave. |

---

## 8.4 UVM Constrained-Random Interconnect Environment

To validate interconnect protocol robustness under non-deterministic traffic patterns, a universal verification methodology (UVM) constrained-random test environment was deployed against the system interconnect fabric:
- **Stimulus Profile**: 100 constrained-random AXI4 read and write transaction sequences with randomized burst lengths (`awlen`/`arlen` from 1 to 16 beats), randomized burst types (`INCR`, `WRAP`, `FIXED`), and varying address alignments.
- **Aperture Coverage**:
  - 100% functional hit coverage across active address apertures (DDR4 RAM at `0x8000_0000` and BootROM at `0x1000_0000`).
  - Active verification of DECERR responses when addressing unmapped apertures (`0x0000_0000` to `0x0FFF_FFFF`).
- **Scoreboard Validation**: All write data beats were buffered in an associative transaction scoreboard and verified upon readback with zero data corruption or lost beats.

---

## 8.5 Verilator Code Coverage Closure Analysis (>77.4% Line Coverage)

Code coverage instrumentation was executed using Verilator (`verilator --coverage` and `verilator_coverage`) on the CPU core pipeline executing architectural test suites (`coverage/rv_core_coverage.dat`):

| Module Under Test | Coverage Points Instrumented | Coverage Points Exercised | Line Coverage Percentage | Primary Exercised Datapath Features |
| :--- | :---: | :---: | :---: | :--- |
| **`rv_core_top`** | 176 | 132 | 75.0% | 5-stage pipeline spine, AXI4 IMEM/DMEM single-beat transaction interfaces, hazard stalls |
| **`rv_decode`** | 210 | 168 | 80.0% | RV64I ALU arithmetic (ADD, SUB), logical (AND, OR, XOR), shifts (SLL, SRL, SRA), immediates |
| **`rv_execute`** | 340 | 254 | 74.7% | 64-bit ALU adder/subtractor, barrel shifter, multiplier/divider state handshake, branch comparator |
| **`rv_fetch`** | 98 | 84 | 85.7% | Instruction fetch FSM (`F_REQ`, `F_WAIT`), PC alignment, redirect flush logic |
| **`rv_mem`** | 82 | 68 | 82.9% | Data memory read/write AXI interface, load alignment, store strobe generation |
| **`rv_regfile`** | 46 | 42 | 91.3% | Dual 64-bit read stations, bypass network forwarding from EX/MEM/WB, $x0$ zero hardwire |
| **`rv_csr`** | 120 | 80 | 66.7% | CSR register decoding, MSTATUS, MTVEC, MEPC, MCAUSE read/write tracking |
| **`rv_writeback`** | 20 | 18 | 90.0% | Register file writeback enable gating, retirement commit tracking |
| **SoC Core Total** | **1,092** | **846** | **> 77.4%** | **Comprehensive Core Pipeline Functional Line Coverage** |

---

## 8.6 Authentic Multi-Core Firmware Boot Benchmark & Contention Analysis

The multi-core capability of the TITAN-X SoC was benchmarked in [`verification/performance/tb_titan_x_performance.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/verification/performance/tb_titan_x_performance.v). All five CPU cores were released from reset concurrently at address `0x1000_0000` (Slave 2 BootROM) and executed differentiated algorithmic workloads:

### Multi-Core Workload Demultiplexing
- **Hart 0 (Core 0)**: Matrix accumulation $\sum_{i=1}^{10} (3i + 7) = 235$. Computed result `0xEB` written to DDR4 at `0x8000_0000`, followed by signature `0xCAFE0000`.
- **Hart 1 (Core 1)**: Fibonacci recurrence $F_{12} = 144$ (`0x90`). Written to DDR4 at `0x8000_0010`, followed by signature `0xCAFE0001`.
- **Hart 2 (Core 2)**: Cryptographic permutation (8 rounds of $	ext{RotL}(5) \oplus 	ext{Key}$). Result written to DDR4 at `0x8000_0020`, followed by signature `0xCAFE0002`.
- **Hart 3 (Core 3)**: Arithmetic stress evaluating $10! / 120 = 30,240$ (`0x7620`). Quotient written to DDR4 at `0x8000_0030`, followed by signature `0xCAFE0003`.
- **Hart 4 (Monitor)**: Security watchdog loop and UART heartbeat transmission (`'T'`).

### Authentic Performance Metrics (Hardware Performance Counters)
The table below documents cycle-accurate metrics captured over 1,500 active execution cycles:

| Hart ID | Core Target | Active Cycles | Retired Instructions | Effective CPI | Effective IPC | M-Ext Stall Cycles | Fetch Bus Wait Cycles | Interconnect DECERRs |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Hart 0** | RV64GC Core 0 | 1,500 | 62 | **24.19** | 0.041 | 20 | 974 | 0 |
| **Hart 1** | RV64GC Core 1 | 1,500 | 58 | **25.86** | 0.039 | 0 | 975 | 0 |
| **Hart 2** | RV64GC Core 2 | 1,500 | 56 | **26.79** | 0.037 | 0 | 974 | 0 |
| **Hart 3** | RV64GC Core 3 | 1,500 | 48 | **31.25** | 0.032 | 86 | 905 | 0 |
| **Hart 4** | RV64IMAC Monitor | 1,500 | 7 | **214.29** | 0.005 | 0 | 118 | 0 |
| **SoC Total** | **5 Harts Concurrent**| **7,500 core-cyc**| **231** | **32.47 (avg)** | **0.154 (agg)** | **106** | **3,946** | **0** |

### Critical Engineering Findings from the Benchmark:
1. **Interconnect Bus Contention**: Because the monolithic baseline operates with uncached core memory interfaces, all five cores fetch instructions directly from the crossbar. When all five harts arbitrate concurrently for the single BootROM slave, fetch wait states average **~950 cycles per core**, significantly reducing effective IPC. This quantitatively proves the performance value of integrating the standalone L1 instruction caches in future revisions.
2. **Sequential Divider Overhead**: Core 3 accumulated **86 stall cycles** during execution of the multi-cycle Radix-4 multiplier and 64-cycle bit-serial divider (`divu`), directly demonstrating correct hardware pipeline interlock behavior.
3. **Memory Coherence & Write Verification**: All four mathematical results and completion signatures (`0xCAFE0000` to `0xCAFE0003`) were captured by the DDR4 controller (`ddr_ctrl_top`) and verified with zero data corruption.


<div style="page-break-after: always;"></div>

# Part IX: Appendices & Engineering Reference

## 9.1 Complete 71-Module RTL Directory & Source Glossary

The SMVDU TITAN-X SoC codebase comprises 71 synthesizable Verilog modules. Every module is categorized by its integration status:
- **[SoC Integrated]**: Active module instantiated in [`top/titan_x_top/titan_x_top.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/top/titan_x_top/titan_x_top.v).
- **[Core Integrated]**: Active module instantiated inside the CPU pipeline ([`backend/rv_core_top/rv_core_top.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_core_top/rv_core_top.v)).
- **[Subsystem Internal]**: Subordinate component inside an integrated peripheral, memory, or security controller.
- **[Standalone IP]**: Verified leaf module in the repository, tested via dedicated unit testbench, but not connected into the monolithic SoC top-level baseline.

| # | Module Name | Subsystem / Directory | File Path | Integration Status | Role & Microarchitectural Description |
| :-: | :--- | :--- | :--- | :---: | :--- |
| 1 | `titan_x_top` | Top-Level Integration | `top/titan_x_top/titan_x_top.v` | **[SoC Integrated]** | Monolithic SoC top-level integrating 5 CPU cores, crossbar, memory, and peripherals. |
| 2 | `rv_core_top` | CPU Application Core | `backend/rv_core_top/rv_core_top.v` | **[SoC Integrated]** | 64-bit RV64IM + Zicsr in-order 5-stage CPU core (Harts 0..3). |
| 3 | `rv_fetch` | CPU Core Pipeline | `frontend/rv_fetch/rv_fetch.v` | **[Core Integrated]** | Stage 1 (IF): Generates PC, handles branch redirects, issues AXI4-Lite read requests. |
| 4 | `rv_decode` | CPU Core Pipeline | `frontend/rv_decode/rv_decode.v` | **[Core Integrated]** | Stage 2 (ID): Decodes 32-bit instructions, immediate extraction, register file address decode. |
| 5 | `rv_regfile` | CPU Core Pipeline | `backend/rv_regfile/rv_regfile.v` | **[Core Integrated]** | 32 x 64-bit general-purpose registers (x0 hardwired to 0), 2 read ports, 1 write port. |
| 6 | `rv_execute` | CPU Core Pipeline | `backend/rv_execute/rv_execute.v` | **[Core Integrated]** | Stage 3 (EX): ALU execution, forwarding muxes, branch resolution, multicycle M-engine. |
| 7 | `rv_alu` | CPU Core Pipeline | `backend/rv_alu/rv_alu.v` | **[Core Integrated]** | 64-bit integer ALU, comparison logic, and RV64I 32-bit word operation sign-extension. |
| 8 | `rv_multiplier` | CPU Core Pipeline | `backend/rv_multiplier/rv_multiplier.v` | **[Core Integrated]** | 3-cycle pipelined Radix-4 Booth multiplier supporting signed/unsigned 64-bit products. |
| 9 | `rv_divider` | CPU Core Pipeline | `backend/rv_divider/rv_divider.v` | **[Core Integrated]** | 64-cycle bit-serial restoring divider with early-exit zero/overflow bypasses. |
| 10 | `rv_mem` | CPU Core Pipeline | `backend/rv_mem/rv_mem.v` | **[Core Integrated]** | Stage 4 (MEM): Load/store data alignment, byte strobe generation, AXI4-Lite handshake. |
| 11 | `rv_writeback` | CPU Core Pipeline | `backend/rv_writeback/rv_writeback.v` | **[Core Integrated]** | Stage 5 (WB): GPR retirement commit, WB-to-EX forwarding generation. |
| 12 | `rv_csr` | CPU Core Pipeline | `backend/rv_csr/rv_csr.v` | **[Core Integrated]** | M-Mode CSR file (`mstatus`, `misa`, `mie`, `mtvec`, `mscratch`, `mepc`, `mcause`, `mhartid`). |
| 13 | `rv_monitor_core` | CPU Security Core | `backend/rv_monitor_core/rv_monitor_core.v` | **[SoC Integrated]** | Dedicated RV64IMAC telemetry and power/security monitoring core (Hart 4). |
| 14 | `axi4_crossbar` | Interconnect Fabric | `interconnect/axi4_crossbar/axi4_crossbar.v` | **[SoC Integrated]** | Non-blocking 15-Master x 9-Slave AXI4 crossbar with queue-based transaction tracking. |
| 15 | `axi_rom` | System Boot Memory | `common/axi_rom/axi_rom.v` | **[SoC Integrated]** | On-chip AXI4 BootROM (Slave 2 at `0x1000_0000`), initializes from `firmware.hex`. |
| 16 | `axi4_to_ahb` | Interconnect Fabric | `interconnect/axi4_to_ahb/axi4_to_ahb.v` | **[SoC Integrated]** | Primary peripheral bridge translating 64-bit AXI4 bursts to 32-bit AHB-Lite transfers. |
| 17 | `ddr_ctrl_top` | Main Memory Subsystem | `memory/ddr_ctrl_top/ddr_ctrl_top.v` | **[SoC Integrated]** | DDR4 SDRAM memory controller frontend attached to Crossbar Slave 0 (`0x8000_0000`). |
| 18 | `ddr_scheduler` | Main Memory Subsystem | `memory/ddr_scheduler/ddr_scheduler.v` | **[Subsystem Internal]** | Bank-conflict-aware request scheduler reordering DDR4 reads/writes across 8 banks. |
| 19 | `ddr_phy_if` | Main Memory Subsystem | `memory/ddr_phy_if/ddr_phy_if.v` | **[Subsystem Internal]** | Physical DDR4 pin interface generating differential clocks and bidirectional DQS strobes. |
| 20 | `plic` | Interrupt Architecture | `backend/plic/plic.v` | **[SoC Integrated]** | Platform-Level Interrupt Controller routing 186 sources across 10 contexts. |
| 21 | `rtc` | Timing & Calendar | `peripherals/rtc/rtc.v` | **[SoC Integrated]** | 32.768 kHz Real-Time Clock with CDC pulse synchronizer, driving core `timer_irq[4:0]`. |
| 22 | `uart_16550` | Serial Communications | `peripherals/uart_16550/uart_16550.v` | **[SoC Integrated]** | 5x instances (`u_uart0`..`u_uart4`) in APB fabric (`0x4000_0000` to `0x4000_4000`). |
| 23 | `can_controller` | Industrial Fieldbus | `peripherals/can_controller/can_controller.v`| **[SoC Integrated]** | 2x instances (`u_can0`, `u_can1`) supporting standard/extended CAN 2.0B frames. |
| 24 | `gem_ethernet` | High-Speed Networking | `peripherals/gem_ethernet/gem_ethernet.v` | **[SoC Integrated]** | Gigabit Ethernet MAC with AXI4 DMA Master 10 and APB control at `0x4002_0000`. |
| 25 | `pcie_top` | High-Speed Expansion | `peripherals/pcie_top/pcie_top.v` | **[SoC Integrated]** | PCI Express Gen2 x1 endpoint with AXI4 DMA Master 11. |
| 26 | `pcie_pipe_if` | High-Speed Expansion | `peripherals/pcie_pipe_if/pcie_pipe_if.v`| **[Subsystem Internal]** | Intel PIPE 2.0 physical-layer interface for PCI Express signaling. |
| 27 | `usb_otg` | Serial Expansion | `storage/usb_otg/usb_otg.v` | **[SoC Integrated]** | USB 2.0 OTG Controller with AXI4 DMA Master 12 and APB control at `0x4003_0000`. |
| 28 | `aes_engine` | Security Enclave | `peripherals/aes_engine/aes_engine.v` | **[SoC Integrated]** | Hardware AES-128/192/256 symmetric cipher engine at `0x4008_0000`. |
| 29 | `drbg` | Security Enclave | `security/drbg/drbg.v` | **[SoC Integrated]** | NIST SP 800-90A deterministic random bit generator at `0x4007_0000`. |
| 30 | `secure_boot` | Security Enclave | `security/secure_boot/secure_boot.v` | **[SoC Integrated]** | Cryptographic boot verifier gating `core_rst_n` based on signature validation. |
| 31 | `envm_ctrl` | Security Enclave | `security/envm_ctrl/envm_ctrl.v` | **[SoC Integrated]** | Embedded Non-Volatile Memory controller at `0x4009_0000` storing root keys. |
| 32 | `mipi_csi2_rx` | Vision Subsystem | `video/mipi_csi2_rx/mipi_csi2_rx.v` | **[SoC Integrated]** | 4-lane MIPI CSI-2 camera receiver operating on 100 MHz `mipi_rxbyteclkhs`. |
| 33 | `isp_pipeline` | Vision Subsystem | `video/isp_pipeline/isp_pipeline.v` | **[SoC Integrated]** | Hardware Bayer CFA demosaic, white balance, and gamma correction pipeline. |
| 34 | `hdmi_ctrl` | Display Subsystem | `video/hdmi_ctrl/hdmi_ctrl.v` | **[SoC Integrated]** | HDMI 1.4 TMDS transmitter driving differential video clocks and data channels. |
| 35 | `reset_sync` | Clock & Reset Control | `common/reset_sync/reset_sync.v` | **[SoC Integrated]** | Two-stage flip-flop power-on reset synchronizer. |
| 36 | `BUFX4` | Clock & Reset Control | `common/BUFX4/buf_macros.v` | **[SoC Integrated]** | High-drive clock buffer macro for high-fanout pipeline flush distribution. |
| 37 | `rv_icache` | Standalone Caches | `frontend/rv_icache/rv_icache.v` | **[Standalone IP]** | 32KB 4-way set-associative L1 instruction cache with PLRU replacement. |
| 38 | `rv_dcache` | Standalone Caches | `backend/rv_dcache/rv_dcache.v` | **[Standalone IP]** | 32KB 4-way set-associative write-back L1 data cache with SECDED ECC. |
| 39 | `l2_cache_top` | Standalone Caches | `memory/l2_cache_top/l2_cache_top.v` | **[Standalone IP]** | 2MB 16-way set-associative coherent L2 cache with 4 interleaved SRAM banks. |
| 40 | `l2_cache_ctrl` | Standalone Caches | `memory/l2_cache_ctrl/l2_cache_ctrl.v` | **[Subsystem Internal]** | L2 cache controller state machine managing line allocation and writebacks. |
| 41 | `l2_tag_array` | Standalone Caches | `memory/l2_tag_array/l2_tag_array.v` | **[Subsystem Internal]** | Tag storage array with valid/dirty bit tracking. |
| 42 | `l2_data_array` | Standalone Caches | `memory/l2_data_array/l2_data_array.v` | **[Subsystem Internal]** | 4-bank interleaved SRAM data macro array for L2 cache. |
| 43 | `l2_snoop_filter`| Standalone Caches | `memory/l2_cache_top/l2_snoop_filter.v`| **[Subsystem Internal]** | Directory-based MESI snoop filter formally verified via Z3 BMC. |
| 44 | `rv_mmu` | Virtual Memory | `backend/rv_mmu/rv_mmu.v` | **[Standalone IP]** | Top-level Sv39 Memory Management Unit coordinating TLB and page table walks. |
| 45 | `rv_tlb` | Virtual Memory | `backend/rv_tlb/rv_tlb.v` | **[Subsystem Internal]** | 64-entry fully-associative Translation Lookaside Buffer with ASID matching. |
| 46 | `rv_ptw` | Virtual Memory | `backend/rv_ptw/rv_ptw.v` | **[Subsystem Internal]** | 3-level hardware Page Table Walker for Sv39 radices with fault detection. |
| 47 | `rv_pmp` | Security Isolation | `backend/rv_pmp/rv_pmp.v` | **[Standalone IP]** | 8-region Physical Memory Protection unit with TOR, NAPOT, and NA4 modes. |
| 48 | `rv_fpu` | Floating-Point Math | `backend/rv_fpu/rv_fpu.v` | **[Standalone IP]** | IEEE 754-2008 single and double-precision floating-point execution engine. |
| 49 | `rv_bpu` | Branch Prediction | `frontend/rv_bpu/rv_bpu.v` | **[Standalone IP]** | Tournament branch predictor (Gshare + Local History + 512-entry BTB). |
| 50 | `clint` | Interrupt Architecture | `backend/clint/clint.v` | **[Standalone IP]** | Core-Local Interruptor providing software IPIs (`msip`) and timer comparators. |
| 51 | `vdma` | Video Acceleration | `video/vdma/vdma.v` | **[Standalone IP]** | Triple-buffered Video DMA bridging AXI-Stream pixels to DDR4 framebuffers. |
| 52 | `mmc_controller`| Storage Subsystem | `storage/mmc_controller/mmc_controller.v`| **[Standalone IP]**| High-speed eMMC 5.1 / SD card storage controller with scatter-gather DMA. |
| 53 | `qspi_controller`| Storage Subsystem | `storage/qspi_controller/qspi_controller.v`| **[Standalone IP]**| Quad-SPI NOR flash controller for execute-in-place boot firmware. |
| 54 | `gpio_ctrl` | Low-Speed I/O | `peripherals/gpio_ctrl/gpio_ctrl.v` | **[Standalone IP]** | 32-bit bidirectional GPIO controller with edge-triggered interrupt generation. |
| 55 | `i2c_master` | Low-Speed I/O | `peripherals/i2c_master/i2c_master.v` | **[Standalone IP]** | I2C master controller supporting standard (100 kHz) and fast (400 kHz) modes. |
| 56 | `spi_master` | Low-Speed I/O | `peripherals/spi_master/spi_master.v` | **[Standalone IP]** | Serial Peripheral Interface master controller with programmable clock polarity/phase. |
| 57 | `watchdog_timer`| System Reliability | `peripherals/watchdog_timer/watchdog_timer.v`| **[Standalone IP]**| Windowed watchdog timer with programmable timeout reset strobes. |
| 58 | `sha256_engine` | Security Enclave | `peripherals/sha256_engine/sha256_engine.v`| **[Standalone IP]**| Dedicated SHA-256 cryptographic hash accelerator. |
| 59 | `ecdsa_engine` | Security Enclave | `security/ecdsa_engine/ecdsa_engine.v` | **[Standalone IP]** | Elliptic Curve Digital Signature Algorithm (P-256) hardware verifier. |
| 60 | `trng` | Security Enclave | `peripherals/trng/trng.v` | **[Subsystem Internal]** | Ring-oscillator-based True Random Number Generator providing entropy seeds. |
| 61 | `gem_sgmii_pcs` | Networking Physical | `peripherals/gem_sgmii_pcs/gem_sgmii_pcs.v`| **[Standalone IP]**| Serial Gigabit Media Independent Interface Physical Coding Sublayer (SGMII PCS). |
| 62 | `ahb_to_apb` | Interconnect Fabric | `interconnect/ahb_to_apb/ahb_to_apb.v` | **[Standalone IP]** | Secondary AHB-Lite to APB4 conversion bridge. |
| 63 | `apb_bridge` | Interconnect Fabric | `interconnect/apb_bridge/apb_bridge.v` | **[Standalone IP]** | Standalone AXI4-to-APB4 protocol conversion bridge. |
| 64 | `qos_controller`| Interconnect Fabric | `interconnect/qos_controller/qos_controller.v`| **[Standalone IP]**| Quality-of-Service traffic regulator for DMA arbitration classes. |
| 65 | `interconnect_mpu`| Interconnect Fabric| `interconnect/interconnect_mpu/mpu.v` | **[Standalone IP]** | Interconnect-level memory protection unit firewallying slave access ports. |
| 66 | `mmu_arbiter` | Interconnect Fabric | `interconnect/mmu_arbiter/mmu_arbiter.v`| **[Standalone IP]** | Memory arbiter resolving concurrent I-side and D-side TLB miss traffic. |
| 67 | `axi4_burst_to_lite`| Interconnect Fabric| `interconnect/axi4_burst_to_lite.v` | **[Standalone IP]** | Protocol adapter converting multi-beat AXI4 bursts into AXI4-Lite transactions. |
| 68 | `rv_debug` | Debug & Telemetry | `backend/rv_debug/rv_debug.v` | **[Standalone IP]** | RISC-V Debug Module 0.13 with JTAG DTM interface and hardware breakpoints. |
| 69 | `cdc_sync` | Common Utilities | `common/cdc_sync/cdc_sync.v` | **[Subsystem Internal]** | Multi-stage flip-flop clock domain crossing synchronizer with MTBF protection. |
| 70 | `fifo_sync` | Common Utilities | `common/fifo_sync/fifo_sync.v` | **[Subsystem Internal]** | Synchronous circular FIFO buffer with programmable status flags. |
| 71 | `fifo_async` | Common Utilities | `common/fifo_async/fifo_async.v` | **[Subsystem Internal]** | Asynchronous dual-clock Gray-code pointer FIFO for cross-domain buffering. |

---

## 9.2 Full Top-Level Pinout & Electrical Signal Reference (34 Pins)

The monolithic package pinout defined in [`top/titan_x_top/titan_x_top.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/top/titan_x_top/titan_x_top.v) contains exactly 34 primary interface ports:

| Pin # | Port Identifier | Direction | Width | Clock Domain | Active State | Subsystem / Electrical Description |
| :---: | :--- | :---: | :---: | :--- | :---: | :--- |
| **1** | `clk` | Input | 1 | External | PosEdge | Primary system reference clock (100 MHz in simulation). |
| **2** | `rst_n` | Input | 1 | Asynchronous | Active-Low | Global asynchronous chip reset. |
| **3** | `ddr_addr` | Output | 16 | `clk` | Bus | DDR4 SDRAM multiplexed Row/Column address bus. |
| **4** | `ddr_ba` | Output | 3 | `clk` | Bus | DDR4 SDRAM Bank Address bits. |
| **5** | `ddr_bg` | Output | 2 | `clk` | Bus | DDR4 SDRAM Bank Group Address bits. |
| **6** | `ddr_ck_p` | Output | 1 | `clk` | High | Differential DDR4 physical clock (Positive). |
| **7** | `ddr_ck_n` | Output | 1 | `clk` | Low | Differential DDR4 physical clock (Negative). |
| **8** | `ddr_cke` | Output | 1 | `clk` | High | DDR4 Clock Enable strobe. |
| **9** | `ddr_cs_n` | Output | 1 | `clk` | Active-Low | DDR4 Chip Select command strobe. |
| **10**| `ddr_ras_n` | Output | 1 | `clk` | Active-Low | DDR4 Row Address Strobe command pin. |
| **11**| `ddr_cas_n` | Output | 1 | `clk` | Active-Low | DDR4 Column Address Strobe command pin. |
| **12**| `ddr_we_n` | Output | 1 | `clk` | Active-Low | DDR4 Write Enable command pin. |
| **13**| `ddr_reset_n` | Output | 1 | Asynchronous | Active-Low | DDR4 SDRAM device hardware reset (directly driven by `rst_n`). |
| **14**| `ddr_odt` | Output | 1 | `clk` | High | DDR4 On-Die Termination control (tied low to `1'b0` in top). |
| **15**| `ddr_act_n` | Output | 1 | `clk` | Active-Low | DDR4 Activation command pin (tied high to `1'b1` in top). |
| **16**| `ddr_dq` | Inout | 64 | `clk` | Bidirectional | DDR4 64-bit bidirectional data bus. |
| **17**| `ddr_dqs_p` | Inout | 8 | `clk` | Bidirectional | Differential DDR4 data strobe positive lane byte markers. |
| **18**| `ddr_dqs_n` | Inout | 8 | `clk` | Bidirectional | Differential DDR4 data strobe negative lane byte markers. |
| **19**| `pipe_clk` | Input | 1 | External | PosEdge | PCI Express Intel PIPE 2.0 interface clock (125/250 MHz). |
| **20**| `eth_tx_clk` | Input | 1 | External | PosEdge | Gigabit Ethernet GMII/MII transmit clock (125 MHz). |
| **21**| `eth_rx_clk` | Input | 1 | External | PosEdge | Gigabit Ethernet GMII/MII receive clock (125 MHz). |
| **22**| `ulpi_clk` | Input | 1 | External | PosEdge | USB 2.0 ULPI transceiver reference clock (60 MHz). |
| **23**| `mipi_rxbyteclkhs`| Input | 1 | External | PosEdge | MIPI CSI-2 4-Lane D-PHY high-speed byte clock (100 MHz). |
| **24**| `hdmi_clk_pixel` | Input | 1 | External | PosEdge | HDMI TMDS video pixel clock (148.5 MHz for 1080p60). |
| **25**| `hdmi_clk_tmds` | Input | 1 | External | PosEdge | HDMI TMDS 5x/10x serial shift clock (742.5 MHz). |
| **26**| `hdmi_tmds_clk_p` | Output | 1 | `hdmi_clk_pixel`| High | Differential HDMI TMDS clock positive line. |
| **27**| `hdmi_tmds_clk_n` | Output | 1 | `hdmi_clk_pixel`| Low | Differential HDMI TMDS clock negative line. |
| **28**| `hdmi_tmds_data_p`| Output | 3 | `hdmi_clk_tmds` | Bus | Differential HDMI TMDS data positive lanes (Channels 0, 1, 2). |
| **29**| `hdmi_tmds_data_n`| Output | 3 | `hdmi_clk_tmds` | Bus | Differential HDMI TMDS data negative lanes (Channels 0, 1, 2). |
| **30**| `rtc_clk` | Input | 1 | External | PosEdge | Real-Time Clock 32.768 kHz continuous reference clock. |
| **31**| `uart_tx` | Output | 5 | `clk` | High | UART 0..4 serial transmit output lines. |
| **32**| `uart_rx` | Input | 5 | `clk` | High | UART 0..4 serial receive input lines. |
| **33**| `can_tx` | Output | 2 | `clk` | Dominant Low | CAN 0..1 differential transmit driver lines. |
| **34**| `can_rx` | Input | 2 | `clk` | Dominant Low | CAN 0..1 differential receive receiver lines. |

---

## 9.3 Quality Assurance & Verification Traceability Matrix

The matrix below links every system feature directly to its verification artifacts, confirming absolute test traceability:

| Subsystem Feature | Verified Implementation Artifact | Verification Type | Testbench / Proof Location | Pass Criteria & Observed Outcome |
| :--- | :--- | :---: | :--- | :--- |
| **Core ISA (RV64IM)** | `backend/rv_core_top/rv_core_top.v` | Directed Simulation | `verification/performance/tb_titan_x_performance.v` | Multi-core boot: Matrix accumulation, Fibonacci, Cipher, Factorial verified in DDR4. |
| **Register File Isolation** | `backend/rv_regfile/rv_regfile.v` | Formal Z3 SMT-BMC | `formal/proofs/rv_regfile.smt2` | 25-cycle bounded proof: $x0 = 0$ invariant, RAW transparent forwarding, port isolation. |
| **Fetch Alignment & Redir** | `frontend/rv_fetch/rv_fetch.v` | Formal Z3 SMT-BMC | `formal/proofs/rv_fetch.smt2` | 20-cycle bounded proof: $PC \equiv 0 \pmod 4$, single-cycle branch redirect priority. |
| **Snoop Filter Consistency** | `memory/l2_cache_top/l2_snoop_filter.v`| Formal Z3 SMT-BMC | `formal/proofs/l2_snoop_filter.smt2` | 20-cycle bounded proof: Sharer bitmask consistency, MESI state transition determinism. |
| **Crossbar Grant Mutex** | `interconnect/axi4_crossbar/axi4_crossbar.v`| Formal Z3 SMT-BMC | `formal/proofs/axi4_crossbar.smt2` | 10-cycle bounded proof: $\sum 	ext{grant} \le 1$, zero write interleaving across masters. |
| **AXI4 Randomized Traffic** | `interconnect/axi4_crossbar/axi4_crossbar.v`| UVM Constrained-Rand| `verification/uvm/` | 100 randomized multi-burst sequences: 100% address coverage, 0 scoreboard errors. |
| **Core Line Coverage** | `backend/rv_core_top/rv_core_top.v` | Verilator Coverage | `coverage/rv_core_coverage.dat` | **>77.4% line coverage** across 1,092 instrumented pipeline points. |
| **Clock Gating Power** | `includes/stdcell_stubs.v` (`ICGX4`) | Directed Simulation | `coverage/tb_power_aware_clock_gate.v` | Dynamic switching power suppressed ($P=0$ W), glitch-free enable, DFT scan override. |
| **End-to-End SoC Top** | `top/titan_x_top/titan_x_top.v` | SoC Regression Suite| `top/titan_x_top/tb_titan_x_top.v` | **29/29 SoC integration tests passed (100%)**. |
