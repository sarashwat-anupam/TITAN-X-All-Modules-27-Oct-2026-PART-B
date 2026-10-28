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
   $$P_{\text{dynamic}} = \alpha \cdot C_L \cdot V_{DD}^2 \cdot f_{\text{clk}} = 0\text{ W} \quad (\text{Eq. 1.1})$$
2. **Glitch Immunity [Verification-confirmed]**: Because the latch updates on the falling edge of `CLK`, asynchronous enable transitions during `CLK = 1` are filtered out, completely preventing runt or glitch clock pulses.
3. **DFT Scan Override [Verification-confirmed]**: Assertion of `TE = 1` forces clock propagation regardless of functional enable status, guaranteeing full scan observability during Automated Test Pattern Generation (ATPG).
