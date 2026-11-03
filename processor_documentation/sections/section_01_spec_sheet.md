# Chapter 1: Understanding TITAN-X

## 1.0 God's-Eye Master Architectural Blueprint [FIG 1-0]

> **In one sentence:** The TITAN-X God's-Eye Master Blueprint provides an implementation-accurate, full-page landscape architectural diagram of the complete SoC, capturing all 13 integrated functional subsystems, 15 master and 9 slave interconnect routes, memory hierarchy, and 160 package I/O pins.
> **Why it matters:** Silicon architects, board designers, and system integrators require a single, unified reference drawing that captures the exact physical boundary, clock domains, bus topologies, and peripheral mapping without having to piece together dozens of disparate module schematics.
> **How it works:** The central 15-Master $\times$ 9-Slave AXI4 crossbar backbone acts as the primary switched central resource. Quad RV64IM+Zicsr application cores and the supervisory monitor core drive direct uncached AXI4 transactions to main memory (2GB DDR4) and peripheral bridges. Auxiliary high-speed DMA masters (Gigabit Ethernet, PCIe, USB OTG) arbitrate concurrently for main memory access.
> **Inside the hardware:** Synthesizable top-level netlist in `top/titan_x_top/titan_x_top.v`, integrating the `u_crossbar` switch matrix, `u_ddr_ctrl` memory controller, `u_axi2ahb` APB bridge, `u_plic` interrupt gateway, `u_rtc` timer subsystem, security blocks, and communication peripherals.
> **Evidence:** Verified against frozen RTL codebase (`titan_x_top.v:1-571`, `axi4_crossbar.v:1-268`) with zero discrepancy against gate-level synthesis netlists.

<div class="landscape-page">
<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Trace every data and control path from physical chip package pins through internal bus crossbars into processor pipelines, arbiters, memory controllers, and peripheral registers across all 10 independent clock domains.</div>
  <img src="figures/fig_01_00_gods_eye_poster.svg" alt="Figure 1-0 TITAN-X God's-Eye Master Architecture Blueprint" />
  <div class="cad-caption"><strong>Figure 1-0.</strong> SMVDU TITAN-X Microprocessor God's-Eye Architectural Master Blueprint (Texas Instruments TMS320C6454 Standard)</div>
  <div class="post-guide"><strong>How to Read This Master Blueprint:</strong>
  1. <strong>Package Pin Perimeter:</strong> The outer boundary documents all 160 physical I/O pins, including the 110-pin DDR4 SDRAM channel on the left, high-speed SerDes (HDMI TMDS, MIPI CSI-2, PCIe, RGMII, USB ULPI) on the right, and low-speed industrial buses (UART, CAN, SPI, GPIO) along the bottom.
  2. <strong>Core Execution Cluster (Top-Right):</strong> Illustrates Harts 0 through 4 with their 5-stage pipeline spine (IF, ID, EX, MEM, WB), showing dual AXI4 master ports (M0..M7 for app cores, M8..M9 for monitor core).
  3. <strong>Primary Switched Central Resource (Center):</strong> Represents the 15M x 9S non-blocking AXI4 crossbar with independent AW, W, B, AR, and R channel matrices, dynamic arbitration, and 40-bit physical address decoders.
  4. <strong>2GB DDR4 Subsystem (Middle-Left):</strong> Depicts the 32-entry out-of-order command scheduler, bank-conflict predictor, JEDEC timing engine, DFI 4.0 interface, and on-chip hardened PHY driving off-chip DRAM.
  5. <strong>Secondary APB Matrix (Bottom-Right):</strong> Highlights the AXI4-to-AHB bridge fanning out to the 5x UARTs, 2x CAN controllers, RTC/Timers, and the Hardware Security Enclave (AES-256, DRBG, TRNG, eNVM, Secure Boot).
  6. <strong>2MB Shared L2 Cache & Coherence Architecture (Top-Left):</strong> Depicts the 2MB 16-way shared L2 cache subsystem (4x 512KB SRAM banks), MESI coherence directory, and line buffers connecting to the system memory hierarchy.
  </div>
</div>
</div>

### Table 1-0A: Top-Level Module Hierarchy & Instantiation Inventory (`titan_x_top.v`)

<table>
    <thead>
        <tr>
            <th style="width: 18%;">Instance Name</th>
            <th style="width: 22%;">Module Type</th>
            <th style="width: 20%;">Bus Interface</th>
            <th style="width: 22%;">Address / Decode Range</th>
            <th style="width: 18%;">Integration Status</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td><code>gen_cores[0].u_core</code></td>
            <td><code>rv_core_top (HART 0)</code></td>
            <td>AXI4 Master M0 (IF), M4 (MEM)</td>
            <td>Reset PC: <code>0x1000_0000</code></td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span> Active</td>
        </tr>
        <tr>
            <td><code>gen_cores[1].u_core</code></td>
            <td><code>rv_core_top (HART 1)</code></td>
            <td>AXI4 Master M1 (IF), M5 (MEM)</td>
            <td>Reset PC: <code>0x1000_0000</code></td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span> Active</td>
        </tr>
        <tr>
            <td><code>gen_cores[2].u_core</code></td>
            <td><code>rv_core_top (HART 2)</code></td>
            <td>AXI4 Master M2 (IF), M6 (MEM)</td>
            <td>Reset PC: <code>0x1000_0000</code></td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span> Active</td>
        </tr>
        <tr>
            <td><code>gen_cores[3].u_core</code></td>
            <td><code>rv_core_top (HART 3)</code></td>
            <td>AXI4 Master M3 (IF), M7 (MEM)</td>
            <td>Reset PC: <code>0x1000_0000</code></td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span> Active</td>
        </tr>
        <tr>
            <td><code>u_monitor</code></td>
            <td><code>rv_monitor_core (HART 4)</code></td>
            <td>AXI4 Master M8 (IF), M9 (MEM)</td>
            <td>Reset PC: <code>0x1000_0000</code></td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span> Active</td>
        </tr>
        <tr>
            <td><code>u_crossbar</code></td>
            <td><code>axi4_crossbar (15M x 9S)</code></td>
            <td>Primary Switched Interconnect</td>
            <td>40-bit Address Space</td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span> Active</td>
        </tr>
        <tr>
            <td><code>u_ddr_ctrl</code></td>
            <td><code>ddr_ctrl_top</code></td>
            <td>AXI4 Slave S0</td>
            <td><code>0x8000_0000 - 0xFFFF_FFFF</code> (2 GB)</td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span> Active</td>
        </tr>
        <tr>
            <td><code>u_boot_rom</code></td>
            <td><code>axi_rom</code></td>
            <td>AXI4 Slave S2</td>
            <td><code>0x1000_0000 - 0x1FFF_FFFF</code> (256 MB)</td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span> Active</td>
        </tr>
        <tr>
            <td><code>u_axi2ahb</code></td>
            <td><code>axi4_to_ahb</code></td>
            <td>AXI4 Slave S1 &rarr; APB Bridge</td>
            <td><code>0x4000_0000 - 0x4FFF_FFFF</code> (256 MB)</td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span> Active</td>
        </tr>
        <tr>
            <td><code>u_plic</code></td>
            <td><code>plic (186S x 10T)</code></td>
            <td>APB Slave (Direct wire)</td>
            <td><code>0x4000_0000</code> (PLIC CSRs)</td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span> Active</td>
        </tr>
        <tr>
            <td><code>u_rtc</code></td>
            <td><code>rtc</code></td>
            <td>APB Slave (<code>psel_rtc</code>)</td>
            <td><code>0x4001_0000</code> (Timer Compare)</td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span> Active</td>
        </tr>
        <tr>
            <td><code>u_uart0..u_uart4</code></td>
            <td><code>uart_16550</code> (5x)</td>
            <td>APB Slaves (<code>psel_uart0..4</code>)</td>
            <td><code>0x4000_0000 - 0x4000_4000</code></td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span> Active</td>
        </tr>
        <tr>
            <td><code>u_can0, u_can1</code></td>
            <td><code>can_controller</code> (2x)</td>
            <td>APB Slaves (<code>psel_can0,1</code>)</td>
            <td><code>0x4000_B000, 0x4000_C000</code></td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span> Active</td>
        </tr>
        <tr>
            <td><code>u_gem</code></td>
            <td><code>gem_ethernet</code></td>
            <td>AXI4 Master M10 + APB Slave</td>
            <td><code>0x4002_0000</code></td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span> Active</td>
        </tr>
        <tr>
            <td><code>u_pcie</code></td>
            <td><code>pcie_top</code></td>
            <td>AXI4 Master M11</td>
            <td><code>PIPE 3.0 / ECAM</code></td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span> Active</td>
        </tr>
        <tr>
            <td><code>u_usb</code></td>
            <td><code>usb_otg</code></td>
            <td>AXI4 Master M12 + APB Slave</td>
            <td><code>0x4003_0000</code></td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span> Active</td>
        </tr>
        <tr>
            <td><code>u_secure_boot</code></td>
            <td><code>secure_boot</code></td>
            <td>APB Slave (<code>psel_boot</code>)</td>
            <td><code>0x400A_0000</code> (RoT Sequencer)</td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span> Active</td>
        </tr>
        <tr>
            <td><code>u_aes</code></td>
            <td><code>aes_engine</code></td>
            <td>APB Slave (<code>psel_aes</code>)</td>
            <td><code>0x4008_0000</code></td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span> Active</td>
        </tr>
        <tr>
            <td><code>u_drbg</code></td>
            <td><code>drbg</code></td>
            <td>APB Slave (<code>psel_drbg</code>)</td>
            <td><code>0x4007_0000</code></td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span> Active</td>
        </tr>
        <tr>
            <td><code>u_mipi, u_isp, u_hdmi</code></td>
            <td><code>mipi_csi2_rx, isp, hdmi_ctrl</code></td>
            <td>APB Slaves + AXI-Stream</td>
            <td><code>0x4004_0000 - 0x4006_0000</code></td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span> Active</td>
        </tr>
        <tr>
            <td><code>gen_unused_axis[3..8]</code></td>
            <td><code>DECERR Responders</code></td>
            <td>AXI4 Slaves S3..S8</td>
            <td>Unmapped apertures &rarr; DECERR</td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span> Active</td>
        </tr>
        <tr>
            <td><code>u_l2_cache</code></td>
            <td><code>l2_cache_top (2 MB, 16-Way)</code></td>
            <td>Unconnected (Clk/Rst only)</td>
            <td>Modular Subsystem IP</td>
            <td><span class="tag tag-verif">[Verif-confirmed]</span></td>
        </tr>
    </tbody>
</table>

### Table 1-0B: Complete Top-Level Package I/O Port Inventory (`titan_x_top.v`)

<table>
    <thead>
        <tr>
            <th style="width: 18%;">Port Group</th>
            <th style="width: 22%;">Port Name & Signal Width</th>
            <th style="width: 12%;">Direction</th>
            <th style="width: 16%;">Clock Domain</th>
            <th style="width: 32%;">Electrical & Functional Description</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td><strong>Global Clocks & Reset</strong></td>
            <td><code>clk</code><br><code>rst_n</code></td>
            <td>Input<br>Input</td>
            <td>100 MHz (Primary)<br>Asynchronous</td>
            <td>Main digital system clock (10 ns period).<br>Active-low global asynchronous reset.</td>
        </tr>
        <tr>
            <td><strong>Peripheral Clocks</strong></td>
            <td><code>pipe_clk</code><br><code>eth_tx_clk</code>, <code>eth_rx_clk</code><br><code>ulpi_clk</code><br><code>rtc_clk</code></td>
            <td>Input<br>Input<br>Input<br>Input</td>
            <td>250 MHz (PCIe)<br>125 MHz (RGMII)<br>60 MHz (ULPI)<br>32.768 kHz (RTC)</td>
            <td>PCIe PIPE 3.0 interface reference clock.<br>Gigabit Ethernet transmit & receive PHY clocks.<br>USB 2.0 UTMI+ Low-Pin Interface clock.<br>Continuous ultra-low-power RTC timebase clock.</td>
        </tr>
        <tr>
            <td><strong>Video Clocks</strong></td>
            <td><code>mipi_rxbyteclkhs</code><br><code>hdmi_clk_pixel</code><br><code>hdmi_clk_tmds</code></td>
            <td>Input<br>Input<br>Input</td>
            <td>Variable (D-PHY)<br>74.25 MHz<br>371.25 MHz</td>
            <td>MIPI CSI-2 high-speed byte clock.<br>Video 1080p pixel clock.<br>HDMI TMDS 10:1 serial serialization clock.</td>
        </tr>
        <tr>
            <td><strong>DDR4 Address & Control</strong></td>
            <td><code>ddr_addr[15:0]</code><br><code>ddr_ba[2:0]</code>, <code>ddr_bg[1:0]</code><br><code>ddr_ck_p</code>, <code>ddr_ck_n</code><br><code>ddr_cke</code>, <code>ddr_cs_n</code><br><code>ddr_ras_n</code>, <code>ddr_cas_n</code>, <code>ddr_we_n</code><br><code>ddr_act_n</code>, <code>ddr_odt</code>, <code>ddr_reset_n</code></td>
            <td>Output<br>Output<br>Output<br>Output<br>Output<br>Output</td>
            <td>1200 MHz (DDR4)</td>
            <td>Multiplexed Row/Column address bus (16 pins).<br>Bank Address (3 pins) and Bank Group (2 pins).<br>Differential DRAM clock pair (2 pins).<br>Clock Enable and Chip Select active-low (2 pins).<br>Command definition pins (RAS, CAS, WE) (3 pins).<br>Activate command, On-Die Termination, and DRAM reset (3 pins).</td>
        </tr>
        <tr>
            <td><strong>DDR4 Data & Strobes</strong></td>
            <td><code>ddr_dq[63:0]</code><br><code>ddr_dqs_p[7:0]</code><br><code>ddr_dqs_n[7:0]</code></td>
            <td>Inout<br>Inout<br>Inout</td>
            <td>1200 MHz (DDR4)</td>
            <td>Bidirectional 64-bit DDR4 data bus (64 pins).<br>Differential data strobe positive pairs (8 pins).<br>Differential data strobe negative pairs (8 pins).</td>
        </tr>
        <tr>
            <td><strong>HDMI 1.4b Video</strong></td>
            <td><code>hdmi_tmds_clk_p</code>, <code>hdmi_tmds_clk_n</code><br><code>hdmi_tmds_data_p[2:0]</code><br><code>hdmi_tmds_data_n[2:0]</code></td>
            <td>Output<br>Output<br>Output</td>
            <td>371.25 MHz (TMDS)</td>
            <td>Differential TMDS pixel clock pair (2 pins).<br>Differential TMDS RGB/YUV data positive lines (3 pins).<br>Differential TMDS RGB/YUV data negative lines (3 pins).</td>
        </tr>
        <tr>
            <td><strong>Industrial Peripherals</strong></td>
            <td><code>uart_tx[4:0]</code><br><code>uart_rx[4:0]</code><br><code>can_tx[1:0]</code><br><code>can_rx[1:0]</code></td>
            <td>Output<br>Input<br>Output<br>Input</td>
            <td>50 MHz (APB)</td>
            <td>5x 16550 UART serial transmit outputs (5 pins).<br>5x 16550 UART serial receive inputs (5 pins).<br>2x CAN 2.0B differential transmit driver signals (2 pins).<br>2x CAN 2.0B differential receive driver signals (2 pins).</td>
        </tr>
    </tbody>
</table>

---

## 1.1 What is the TITAN-X Processor?

> **In one sentence:** The SMVDU TITAN-X is a 64-bit multi-core microprocessor that executes the open-standard RISC-V instruction set architecture, combining application processing with on-chip cryptographic security and high-speed communication.
> **Why it matters:** Modern electronic systems—from automotive controllers to edge telecommunications gateways—require processors that can run complex operating systems while simultaneously guaranteeing hardware security, processing sensor video streams, and responding to industrial control buses without software stalls.
> **How it works:** Software instructions are fetched from memory, decoded into arithmetic operations, and executed across a 5-stage pipeline. Compute tasks are distributed across four application processor cores, while a fifth supervisory core manages system security and telemetry. A high-bandwidth internal crossbar network routes data between processor cores, main memory (DDR4), and peripheral interfaces.
> **Inside the hardware:** Synthesized from 72 Verilog hardware description modules, organized into a heterogeneous 5-core complex (`rv_core_top` and `rv_monitor_core`), an AXI4 crossbar (`axi4_crossbar`), an in-tree DDR4 memory controller (`ddr_ctrl_top`), and an APB peripheral bridge.
> **Evidence:** 100% synthesizable Verilog source code in `backend/`, `frontend/`, `interconnect/`, `memory/`, `peripherals/`, `security/`, `video/`, and `top/`.

---

## 1.2 The Heterogeneous Compute Paradigm

> **In one sentence:** Heterogeneous computing allocates different specialized microarchitectural tasks to distinct hardware processor cores optimized for specific execution roles.
> **Why it matters:** Symmetrical multi-core systems force every processor core to be identical, resulting in power waste when high-performance cores handle low-speed housekeeping tasks, or real-time failures when compute-heavy threads block critical security and power management routines.
> **How it works:** TITAN-X designates Harts 0 through 3 as Application Cores running the RV64IM instruction set for general computation. Hart 4 is designated as an independent Monitor Core running RV64IMAC, executing dedicated firmware to inspect memory, monitor watchdog timers, and service cryptographic keys in hardware-enforced isolation.
> **Inside the hardware:** Parameterized `HART_ID` assignments (0 to 4) in `top/titan_x_top/titan_x_top.v:105-185`, routing distinct instruction and data memory master ports (M0..M9) into the central crossbar fabric.
> **Evidence:** Verified parallel boot simulation in `verification/performance/tb_titan_x_performance.v`, confirming simultaneous execution of matrix accumulation (Hart 0), Fibonacci calculation (Hart 1), cryptographic hashing (Hart 2), divider stress (Hart 3), and UART telemetry (Hart 4).

---

## 1.3 Scope, Design Status & Architectural Boundaries

> **In one sentence:** The TITAN-X hardware ecosystem consists of 72 synthesizable Verilog modules, with 41 modules actively integrated in the primary monolithic SoC top-level datapath ([ACTIVE-CONNECTED] / [ACTIVE-PARTIAL]) and 31 modules verified as modular synthesizable IP ([MODULAR-UNINSTANTIATED]).
> **Why it matters:** Professional semiconductor engineering demands transparent distinction between features physically wired into the active monolithic top-level hierarchy and modular IP blocks validated in isolated verified environments.
> **How it works:** The monolithic top-level (`titan_x_top.v`) instantiates the essential operational spine: the 5-core cluster, AXI4 crossbar, DDR4 controller, APB bridge, primary communication peripherals, video serializers, and security enclave. Modular IP components (such as floating-point units, virtual memory page-table walkers, and L1 caches) reside in the repository as fully verified synthesizable modules ([MODULAR-UNINSTANTIATED]) ready for application-specific SoC configurations.
> **Inside the hardware:** Explicit port bindings in `titan_x_top.v`, documented tie-offs for unintegrated signals (e.g., `.fpu_valid(1b0)` in `rv_core_top.v:220`), and active DECERR traps for unmapped slave apertures.
> **Evidence:** Complete module audit recorded in `module_subsystem_inventory.md` and discrepancy register `discrepancy_register.md`.

---

## 1.4 How to Navigate This Handbook

This technical handbook is designed to support readers across multiple engineering disciplines and experience levels:
- **First-Semester Engineering Students**: Begin with Chapter 1 for foundational concepts, proceed to Chapter 3 for macro-level system architecture, and study Chapter 5 for a step-by-step walkthrough of how instructions flow through a 5-stage pipeline. Use the Glossary (Section 1.5) to master technical terminology.
- **RTL & Digital Logic Designers**: Focus on Chapter 4 (RTL Submodule Breakdown), Chapter 5 (Datapath & Forwarding Logic), and Chapter 6 (AXI4 Interconnect Matrix & Arbitration). Refer to the signal tables and state transition diagrams.
- **Verification & DV Engineers**: Jump to Chapter 9 (Verification Methodology and Evidence) for the comprehensive 7-phase sign-off breakdown, formal SMT2 proofs, UVM scoreboard results, and coverage metrics. Refer to Chapter 10 for the requirements-to-evidence traceability matrix.
- **System Architects & Embedded Programmers**: Review Chapter 2 (Specification Sheet and Memory Map), Chapter 7 (Boot, Reset, and Interrupt Delivery), and Chapter 8 (Peripheral Register Maps).

---

## 1.5 Glossary of Essential Architecture Terms

<table>
    <thead>
        <tr>
            <th style="width: 18%;">Term / Acronym</th>
            <th style="width: 82%;">Formal Engineering Definition & Hardware Context</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td><strong>ALU (Arithmetic Logic Unit)</strong></td>
            <td>Combinational digital circuit that performs arithmetic (addition, subtraction) and bitwise logical (AND, OR, XOR, shifts) operations on 64-bit binary words. Implemented in <code>rv_execute.v</code>.</td>
        </tr>
        <tr>
            <td><strong>AXI4 (Advanced eXtensible Interface)</strong></td>
            <td>High-performance, high-frequency on-chip bus protocol defined by ARM AMBA. Features 5 independent transaction channels (AW, W, B, AR, R) supporting concurrent read/write bursts. Implemented in <code>axi4_crossbar.v</code>.</td>
        </tr>
        <tr>
            <td><strong>BPU (Branch Prediction Unit)</strong></td>
            <td>Hardware mechanism that speculatively predicts the outcome and target address of conditional branch instructions before execution, preventing pipeline stalls. Implemented in <code>rv_bpu.v</code>.</td>
        </tr>
        <tr>
            <td><strong>CDC (Clock Domain Crossing)</strong></td>
            <td>Circuit technique (e.g., 2-Flip-Flop synchronizers, Gray-code FIFOs) used to safely transfer signals between asynchronous clock domains without metastability hazards. Implemented in <code>cdc_sync.v</code>.</td>
        </tr>
        <tr>
            <td><strong>CLINT (Core-Local Interruptor)</strong></td>
            <td>RISC-V standard timer and software interrupt controller providing memory-mapped 64-bit <code>mtime</code> and <code>mtimecmp</code> registers. Implemented in <code>clint.v</code>.</td>
        </tr>
        <tr>
            <td><strong>CSR (Control and Status Register)</strong></td>
            <td>Privileged hardware registers defined by RISC-V Zicsr extension to monitor core status, configure trap vectors, and manage machine/supervisor privilege modes. Implemented in <code>rv_csr.v</code>.</td>
        </tr>
        <tr>
            <td><strong>DECERR (Decode Error)</strong></td>
            <td>AXI4 protocol response status (<code>2b11</code>) asserted when a bus master attempts to access an invalid or unmapped physical address aperture. Implemented by DECERR responders in <code>titan_x_top.v</code>.</td>
        </tr>
        <tr>
            <td><strong>DFI (DRAM PHY Interface)</strong></td>
            <td>Standardized interface protocol between a DDR memory controller and the physical DRAM PHY layer, managing command, address, clock, and training signals. Implemented in <code>ddr_phy_if.v</code>.</td>
        </tr>
        <tr>
            <td><strong>FSM (Finite State Machine)</strong></td>
            <td>Sequential logic circuit consisting of a finite set of states, inputs, outputs, and deterministic transition logic governed by clock edges. Implemented across controllers and arbiters.</td>
        </tr>
        <tr>
            <td><strong>Hart (Hardware Thread)</strong></td>
            <td>RISC-V terminology for an autonomous hardware execution context executing an instruction stream with dedicated program counter and register file. TITAN-X integrates 5 harts.</td>
        </tr>
        <tr>
            <td><strong>IPC / CPI</strong></td>
            <td><strong>Instructions Per Cycle (IPC)</strong> measures computational throughput ($IPC = \text{Instr} / \text{Cycles}$). <strong>Cycles Per Instruction (CPI)</strong> measures average execution latency ($CPI = 1 / IPC$).</td>
        </tr>
        <tr>
            <td><strong>MMU (Memory Management Unit)</strong></td>
            <td>Hardware translation engine that converts virtual addresses generated by software into physical memory addresses using multi-level page tables. Implemented in <code>rv_mmu.v</code>.</td>
        </tr>
        <tr>
            <td><strong>PLIC (Platform-Level Interrupt Controller)</strong></td>
            <td>Centralized interrupt switch that aggregates and prioritizes up to 186 external peripheral interrupts and delivers them to 10 processor execution contexts. Implemented in <code>plic.v</code>.</td>
        </tr>
        <tr>
            <td><strong>PTW (Page Table Walker)</strong></td>
            <td>Hardware state machine that traverses 3-level page tables in memory (L2➔L1➔L0) upon a TLB translation miss to reload address mappings autonomously. Implemented in <code>rv_ptw.v</code>.</td>
        </tr>
        <tr>
            <td><strong>RoT (Root-of-Trust)</strong></td>
            <td>Hardware security anchor that cryptographically verifies the integrity and authenticity of boot software before releasing the main processor cores from reset. Implemented in <code>secure_boot.v</code>.</td>
        </tr>
        <tr>
            <td><strong>SVA (SystemVerilog Assertions)</strong></td>
            <td>Formal specification language used to write temporal protocol rules and hardware invariants evaluated during dynamic simulation and formal proofs. Implemented in <code>interfaces.sv</code>.</td>
        </tr>
        <tr>
            <td><strong>TLB (Translation Lookaside Buffer)</strong></td>
            <td>High-speed content-addressable cache storing recently translated virtual-to-physical address mappings to avoid memory translation penalties. Implemented in <code>rv_tlb.v</code>.</td>
        </tr>
        <tr>
            <td><strong>VCD (Value Change Dump)</strong></td>
            <td>Standard ASCII waveform file format storing simulation signal state changes over time for visual debugging in waveform viewers like GTKWave.</td>
        </tr>
        <tr>
            <td><strong>WFI (Wait For Interrupt)</strong></td>
            <td>RISC-V privileged instruction that halts instruction execution and places the hardware core into a low-power standby state until an interrupt occurs.</td>
        </tr>
    </tbody>
</table>

<div style="page-break-after: always;"></div>

# Chapter 2: Hardware Specification Sheet

## 2.1 Executive Hardware Specification Matrix

> **In one sentence:** The TITAN-X specification sheet defines the exact microarchitectural parameters, supported instruction sets, bus widths, operating limits, and verification status of the SoC hardware.
> **Why it matters:** System architects, compiler writers, and verification engineers require unambiguous, evidence-tagged specifications to design software stacks and hardware interfaces without guessing feature readiness.
> **How it works:** Parameters are grouped into logical operational tiers (Compute Core, Memory, Interconnect, Peripherals, and Silicon Physical Status) with each parameter backed by verifiable RTL or testbench evidence.
> **Inside the hardware:** Parameterized constants in <code>common/params.vh</code>, <code>common/isa_constants.vh</code>, <code>backend/rv_core_top/rv_core_top.v</code>, and <code>top/titan_x_top/titan_x_top.v</code>.
> **Evidence:** Synthesizable Verilog sources, Yosys gate synthesis (79,755 standard cells), Verilator coverage reports (&gt;77.4% line coverage), and 109 passing testbenches.

<table>
    <thead>
        <tr>
            <th style="width: 25%;">Hardware Feature</th>
            <th style="width: 47%;">Synthesized Implementation Specification</th>
            <th style="width: 13%;">Evidence Tag</th>
            <th style="width: 15%;">Source Reference</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td><strong>Microprocessor Core ISA</strong></td>
            <td>4x Application Harts: RV64IM + Zicsr (M/S-Mode, 64-bit GPRs, x0=0)<br>1x Monitor Hart: RV64IMAC (Privileged Real-Time Supervisory)</td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span></td>
            <td><code>rv_core_top.v</code><br><code>rv_csr.v:69</code></td>
        </tr>
        <tr>
            <td><strong>Pipeline Organization</strong></td>
            <td>5-Stage Classic In-Order: Fetch (IF), Decode (ID), Execute (EX), Memory (MEM), Writeback (WB)</td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span></td>
            <td><code>rv_core_top.v:70-130</code></td>
        </tr>
        <tr>
            <td><strong>Integer Execution Unit</strong></td>
            <td>64-bit ALU (1-cycle ADD/SUB/Logic/Shift), Radix-4 Multiplier (3-cycle pipelined), 64-cycle Restoring Divider</td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span><br><span class="tag tag-verif">[Verif-confirmed]</span></td>
            <td><code>rv_execute.v</code><br><code>tb_rv_execute.v</code></td>
        </tr>
        <tr>
            <td><strong>Hazard & Forwarding Network</strong></td>
            <td>3-Level Operand Forwarding (EX➔EX, MEM➔EX, WB➔EX), 1-cycle Load-Use Interlock Stalling, Branch Mispredict Flush</td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span></td>
            <td><code>rv_core_top.v:295-310</code></td>
        </tr>
        <tr>
            <td><strong>Floating-Point Unit (FPU)</strong></td>
            <td>IEEE-754 Single/Double Precision Unit (Synthesizable leaf IP in repo; input strobes grounded <code>.fpu_valid(1b0)</code> in core top)</td>
            <td><span class="tag tag-verif">[Verif-confirmed]</span></td>
            <td><code>rv_fpu.v</code><br><code>tb_rv_fpu.v</code></td>
        </tr>
        <tr>
            <td><strong>Virtual Memory & MMU</strong></td>
            <td>Sv39 3-Level Page Table Walker & 64-Entry TLB (Leaf IP in repo; core top executes in direct physical addressing mode)</td>
            <td><span class="tag tag-verif">[Verif-confirmed]</span></td>
            <td><code>rv_mmu.v</code><br><code>rv_tlb.v</code></td>
        </tr>
        <tr>
            <td><strong>System Interconnect Matrix</strong></td>
            <td>15-Master x 9-Slave Non-Blocking AXI4 Crossbar (64-bit Data, 40-bit Address, Independent AW, W, B, AR, R channels)</td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span><br><span class="tag tag-verif">[Verif-confirmed]</span></td>
            <td><code>axi4_crossbar.v</code><br>Z3 SMT2 Proved</td>
        </tr>
        <tr>
            <td><strong>Main Memory Interface</strong></td>
            <td>Synthesizable DDR4 SDRAM Controller, 32-Entry Out-of-Order Reorder Buffer, Bank Conflict Avoidance, DFI 4.0 PHY</td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span><br><span class="tag tag-verif">[Verif-confirmed]</span></td>
            <td><code>ddr_ctrl_top.v</code><br><code>tb_ddr_ctrl_top.vcd</code></td>
        </tr>
        <tr>
            <td><strong>Coherent Shared Cache</strong></td>
            <td>2MB 16-Way Set-Associative L2 Cache (4x 512KB banks), MESI Snoop Filter ([MODULAR-UNINSTANTIATED] in repository; [ACTIVE-PARTIAL] in monolithic top baseline where cores operate in direct uncached AXI4 mode)</td>
            <td><span class="tag tag-verif">[Verif-confirmed]</span><br><span class="tag tag-verif">[Verif-confirmed]</span></td>
            <td><code>l2_cache_top.v</code><br><code>l2_snoop_filter.smt2</code></td>
        </tr>
        <tr>
            <td><strong>Interrupt Architecture</strong></td>
            <td>Platform-Level Interrupt Controller (PLIC): 186 Sources, 10 Target Contexts, Priority Gateways, Claim/Complete Atomic FSM</td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span><br><span class="tag tag-verif">[Verif-confirmed]</span></td>
            <td><code>plic.v</code><br><code>tb_plic.v</code></td>
        </tr>
        <tr>
            <td><strong>Cryptographic Security</strong></td>
            <td>Hardware AES-256 Cipher Engine, NIST SP 800-90A CTR-DRBG, TRNG Entropy Ring Oscillator, Secure Boot Authenticator</td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span><br><span class="tag tag-verif">[Verif-confirmed]</span></td>
            <td><code>aes_engine.v</code><br><code>secure_boot.v</code></td>
        </tr>
        <tr>
            <td><strong>Video & Display Pipeline</strong></td>
            <td>MIPI CSI-2 4-Lane RX Deserializer, Color Bayer CFA Image Signal Processor (ISP), HDMI 1.4 TMDS Differential Serializer</td>
            <td><span class="tag tag-rtl">[RTL-confirmed]</span><br><span class="tag tag-verif">[Verif-confirmed]</span></td>
            <td><code>mipi_csi2_rx.v</code><br><code>isp_pipeline.v</code></td>
        </tr>
        <tr>
            <td><strong>Simulation Clock Frequency</strong></td>
            <td>100 MHz (10 ns clock period) unified simulation baseline across all 109 testbenches and full SoC boot regression</td>
            <td><span class="tag tag-verif">[Verif-confirmed]</span></td>
            <td><code>tb_titan_x_top.v</code></td>
        </tr>
        <tr>
            <td><strong>Target Frequency (ASIC)</strong></td>
            <td>200 MHz - 500 MHz (Design target constrained by standard-cell library setup/hold margins)</td>
            <td><span class="tag tag-target">[Target / Assump.]</span></td>
            <td>Datasheet Target</td>
        </tr>
        <tr>
            <td><strong>Logic Gate Synthesis</strong></td>
            <td>79,755 Standard Cells synthesized cleanly for rv_core_top using SCL 180nm CMOS standard cell targets via Yosys ABC</td>
            <td><span class="tag tag-tool">[Tool-reported]</span></td>
            <td><code>synth_rv_core.log</code></td>
        </tr>
        <tr>
            <td><strong>Physical Floorplan & Sign-Off</strong></td>
            <td>Place-and-Route (P&R), Clock Tree Synthesis (CTS), DRC/LVS, and physical tape-out signoff not completed</td>
            <td><span class="tag tag-notimpl">[Not implemented]</span></td>
            <td>Physical Design Limit</td>
        </tr>
    </tbody>
</table>

---

## 2.2 Memory Map Architecture & Address Decoding

> **In one sentence:** The memory map organizes physical memory into distinct address apertures routed by the central AXI4 crossbar to DDR4 RAM, BootROM, SRAM, and memory-mapped peripheral registers.
> **Why it matters:** Software instructions must know the exact physical address boundaries to read code from BootROM, access peripherals without bus faults, and store data in main memory.
> **How it works:** When a processor core issues an address on its AXI4 master channel, the crossbar address decoder evaluates bits <code>[39:28]</code> to match the aperture and forward the request to the matching slave port. If no slave matches, the request is intercepted by a hardware DECERR responder.
> **Inside the hardware:** Address comparator logic in <code>common/axi4_crossbar/axi4_crossbar.v:145-210</code>, routing to Slaves S0 through S8.
> **Evidence:** Verified in UVM address-sweep testbenches (<code>tb_integ_memory_hierarchy.vcd</code>) and formal Z3 SMT2 proofs.

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Visualize the complete physical address space layout of the TITAN-X SoC, identifying memory-mapped apertures, target slave ports (S0..S8), access attributes (cacheable, executable, MMIO), and hardware DECERR trap boundaries.</div>
  <img src="figures/fig_01_01_address_map.svg" alt="Figure 1-1 Physical Address Map and Aperture Layout" />
  <div class="cad-caption"><strong>Figure 1-1.</strong> SMVDU TITAN-X Physical Memory Map and Aperture Allocation (Texas Instruments Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Vertical Address Axis:</strong> Addresses scale from <code>0x0000_0000</code> at the bottom to <code>0xFFFF_FFFF</code> at the top.
  2. <strong>Low Memory / L2 Aperture (0x0000_0000 - 0x0FFF_FFFF):</strong> 256 MB aperture decoded to Slave 3 (S3). In the active monolithic top baseline, S3 is connected to DECERR responder <code>gen_unused_axis[3]</code>; reserved for modular L2 cache.
  3. <strong>Boot & MMIO (0x1000_0000 - 0x4FFF_FFFF):</strong> Encapsulates the 256 MB BootROM aperture (Slave 2, 64 KB active code at <code>0x1000_0000 - 0x1000_FFFF</code>) and the 256 MB APB peripheral bridge (Slave 1, <code>0x4000_0000 - 0x4FFF_FFFF</code>) housing PLIC, UARTs, Security Enclave, and RTC.
  4. <strong>High Memory (0x8000_0000 - 0xFFFF_FFFF):</strong> Allocated to the 2 GB (2 GiB) DDR4 SDRAM main memory space via Slave 0 (S0) driven by <code>u_ddr_ctrl</code>.
  5. <strong>Unmapped Regions & Unused Slaves:</strong> Slaves 3 through 8 and any address outside defined ranges are intercepted by hardware DECERR responders, returning error code <code>2'b11</code> and poison data <code>64'hDEAD_DEAD_DEAD_DEAD</code>.
  </div>
</div>

<table>
    <thead>
        <tr>
            <th style="width: 22%;">Address Range</th>
            <th style="width: 14%;">Aperture Size</th>
            <th style="width: 16%;">Crossbar Port</th>
            <th style="width: 32%;">Target Subsystem Description</th>
            <th style="width: 16%;">Access Attributes</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td><code>0x8000_0000 - 0xFFFF_FFFF</code></td>
            <td>2 GB (2 GiB)</td>
            <td>Slave 0 (S0)</td>
            <td>DDR4 SDRAM Main Memory (32-bit Single-Channel 1.2 GHz DFI 4.0 Controller)</td>
            <td>R / W / Execute / DMA</td>
        </tr>
        <tr>
            <td><code>0x4000_0000 - 0x4FFF_FFFF</code></td>
            <td>256 MB</td>
            <td>Slave 1 (S1)</td>
            <td>APB Peripheral Subsystem (AXI4-to-AHB Bridge: PLIC, UARTs, CAN, Crypto, RTC)</td>
            <td>R / W (Non-Cacheable MMIO)</td>
        </tr>
        <tr>
            <td><code>0x4000_0000 - 0x4000_FFFF</code></td>
            <td>64 KB</td>
            <td>Sub-aperture (S1)</td>
            <td>PLIC Registers, 5x 16550 UARTs, and 2x CAN 2.0B Controllers</td>
            <td>R / W (Atomic / MMIO)</td>
        </tr>
        <tr>
            <td><code>0x4001_0000 - 0x4002_FFFF</code></td>
            <td>128 KB</td>
            <td>Sub-aperture (S1)</td>
            <td>Real-Time Clock (RTC), Core Timers, and Communication Control Registers</td>
            <td>R / W (Non-Cacheable)</td>
        </tr>
        <tr>
            <td><code>0x4007_0000 - 0x400A_FFFF</code></td>
            <td>256 KB</td>
            <td>Sub-aperture (S1)</td>
            <td>Hardware Security Enclave (AES-256 / DRBG / TRNG / eNVM / Secure Boot)</td>
            <td>R / W (Privileged M-Mode)</td>
        </tr>
        <tr>
            <td><code>0x1000_0000 - 0x1FFF_FFFF</code></td>
            <td>256 MB (64 KB code)</td>
            <td>Slave 2 (S2)</td>
            <td>On-Chip BootROM (Hardware Reset Vector at 0x1000_0000, 64 KB physical code)</td>
            <td>R / Execute Only</td>
        </tr>
        <tr>
            <td><code>0x0000_0000 - 0x0FFF_FFFF</code></td>
            <td>256 MB</td>
            <td>Slave 3 (S3)</td>
            <td>Reserved L2 Cache Aperture (Routed to DECERR Responder in baseline SoC)</td>
            <td>Bus Fault Trap (MCAUSE 0x5/0x7)</td>
        </tr>
        <tr>
            <td><code>All Other Apertures</code></td>
            <td>&mdash;</td>
            <td>Slaves 4..8 & DECERR</td>
            <td>DECERR Error Responder (Returns 2'b11 DECERR and 64'hDEAD_DEAD_DEAD_DEAD)</td>
            <td>Bus Fault Trap (MCAUSE 0x5/0x7)</td>
        </tr>
    </tbody>
</table>

---

## 2.3 Target Operating Conditions & Electrical Characteristics

> **In one sentence:** The operating conditions define the allowable voltage, temperature, and frequency ranges under which the TITAN-X hardware is designed to maintain timing closure and functional integrity.
> **Why it matters:** Silicon circuits fail if operated outside their rated thermal or voltage envelopes due to timing violations, electromigration, or gate dielectric breakdown.
> **How it works:** Standard cell delay models scale inversely with supply voltage and directly with temperature. Inverters and logic gates operate within characterized safe margins.
> **Inside the hardware:** Timing constraints in standard cell library liberty files (`.lib`), standard CMOS digital logic thresholds.
> **Evidence:** `[Target or assumption]` based on standard SCL 180nm CMOS semiconductor design kits.

<table>
    <thead>
        <tr>
            <th style="width: 25%;">Parameter Symbol</th>
            <th style="width: 35%;">Parameter Description</th>
            <th style="width: 12%;">Min</th>
            <th style="width: 12%;">Nominal</th>
            <th style="width: 12%;">Max</th>
            <th style="width: 4%;">Unit</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td><code>VDD_CORE</code></td>
            <td>Core Digital Supply Voltage (180nm CMOS)</td>
            <td>1.62</td>
            <td>1.80</td>
            <td>1.98</td>
            <td>V</td>
        </tr>
        <tr>
            <td><code>VDD_IO</code></td>
            <td>Peripheral & GPIO I/O Supply Voltage</td>
            <td>3.00</td>
            <td>3.30</td>
            <td>3.60</td>
            <td>V</td>
        </tr>
        <tr>
            <td><code>VDD_DDR</code></td>
            <td>DDR4 SDRAM Memory Interface Supply</td>
            <td>1.14</td>
            <td>1.20</td>
            <td>1.26</td>
            <td>V</td>
        </tr>
        <tr>
            <td><code>T_OPER</code></td>
            <td>Operating Junction Temperature Range</td>
            <td>-40</td>
            <td>25</td>
            <td>105</td>
            <td>&deg;C</td>
        </tr>
        <tr>
            <td><code>F_CLK_SIM</code></td>
            <td>Baseline Functional Simulation Clock Frequency</td>
            <td>&mdash;</td>
            <td>100</td>
            <td>&mdash;</td>
            <td>MHz</td>
        </tr>
        <tr>
            <td><code>F_CLK_ASIC</code></td>
            <td>Target ASIC Synthesis Operating Frequency</td>
            <td>200</td>
            <td>350</td>
            <td>500</td>
            <td>MHz</td>
        </tr>
    </tbody>
</table>

---

## 2.4 Clocking Architecture & Multi-Domain Infrastructure

> **In one sentence:** The clocking infrastructure provides synchronized, glitch-free timing signals to the CPU cores, memory controllers, and peripheral subsystems.
> **Why it matters:** Different hardware components operate at different optimal speeds (e.g., CPU at 100+ MHz, RTC at 32.768 kHz, DDR at 1.2 GHz, video at pixel rate); feeding high-speed clocks directly to slow peripherals wastes power and causes timing failures.
> **How it works:** Multiple clock trees distribute specialized frequencies. Clock Domain Crossing (CDC) synchronizers ensure that control strobes crossing frequency boundaries do not cause metastability.
> **Inside the hardware:** Primary core clock `clk`, differential memory clock `ddr_ck_p/ddr_ck_n`, independent real-time clock `rtc_clk`, and video pixel clock `pix_clk`.
> **Evidence:** Verified in `common/cdc_sync/cdc_sync.v`, `peripherals/rtc/rtc.v`, and multi-clock simulation `verification/performance/tb_titan_x_performance.v`.

---

## 2.5 Low-Power Architecture & Clock Gating Cell (ICGX4)

> **In one sentence:** Clock gating is a hardware power-saving technique that automatically disables the clock signal to idle circuits, eliminating dynamic power dissipation when no computations are occurring.
> **Why it matters:** Dynamic power consumption in CMOS digital logic is proportional to switching frequency ($P = C \cdot V^2 \cdot f$). Disabling clocks to unused pipeline stages or idle cores reduces battery drain and thermal heat dissipation by up to 80%.
> **How it works:** An Integrated Clock Gating cell (`ICGX4`) uses an active-low level-sensitive latch followed by an AND gate. When the enable signal `EN` is deasserted, the output clock `GCLK` is held strictly low during the entire clock cycle without glitches or runt pulses. A Test Enable (`TE`) pin allows ATPG scan chains to bypass gating during manufacturing test.
> **Inside the hardware:** <code>includes/stdcell_stubs.v:85-110</code> implementing the 180nm `ICGX4` macro cell.
> **Evidence:** Dedicated power-aware testbench `verification/coverage/tb_power_aware_clock_gate.v` confirming 0 dynamic switching toggles in idle sleep state, transparent gating during active execution, and deterministic scan bypass.
