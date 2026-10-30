# Chapter 1: Understanding TITAN-X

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

> **In one sentence:** The TITAN-X hardware ecosystem consists of 72 synthesizable Verilog modules, with 41 modules actively integrated into the primary monolithic SoC top-level datapath and 31 modules verified as standalone IP libraries.
> **Why it matters:** Professional semiconductor engineering demands transparent distinction between features physically wired into the monolithic tape-out top-level and standalone IP modules validated in isolated testbenches.
> **How it works:** The monolithic top-level (`titan_x_top.v`) instantiates the essential operational spine: the 5-core cluster, AXI4 crossbar, DDR4 controller, APB bridge, primary communication peripherals, video serializers, and security enclave. Standalone modules (such as floating-point units, virtual memory page-table walkers, and L1 caches) reside in the repository as unit-verified intellectual property for future system-level integration.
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
            <td><span class="tag tag-standalone">[Standalone IP]</span></td>
            <td><code>rv_fpu.v</code><br><code>tb_rv_fpu.v</code></td>
        </tr>
        <tr>
            <td><strong>Virtual Memory & MMU</strong></td>
            <td>Sv39 3-Level Page Table Walker & 64-Entry TLB (Leaf IP in repo; core top executes in direct physical addressing mode)</td>
            <td><span class="tag tag-standalone">[Standalone IP]</span></td>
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
            <td>512KB 4-Way Set-Associative L2 Cache, MESI Snoop Filter (Synthesizable leaf IP; bypassed in monolithic top baseline where cores operate in direct uncached AXI4 mode)</td>
            <td><span class="tag tag-standalone">[Standalone IP]</span><br><span class="tag tag-verif">[Verif-confirmed]</span></td>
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
  2. <strong>Low Memory (0x0000_0000 - 0x0007_FFFF):</strong> Maps the 512 KB Shared L2 SRAM Cache for fast scratchpad and snooping.
  3. <strong>Boot & MMIO (0x1000_0000 - 0x4003_FFFF):</strong> Encapsulates the 64 KB BootROM and APB peripheral control registers (PLIC, UART0, Security Enclave, RTC).
  4. <strong>High Memory (0x8000_0000 - 0x8FFF_FFFF):</strong> Allocated to the 256 MB DDR4 SDRAM space via Slave 0 (S0).
  5. <strong>Unmapped Regions:</strong> Any transaction hitting outside these defined apertures is intercepted by the central crossbar DECERR responder, returning error code <code>2b11</code>.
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
            <td><code>0x0000_0000 - 0x0007_FFFF</code></td>
            <td>512 KB</td>
            <td>Slave 1 (S1)</td>
            <td>Shared L2 SRAM Cache Aperture (Fast Scratchpad / Snoop)</td>
            <td>R / W / Execute</td>
        </tr>
        <tr>
            <td><code>0x1000_0000 - 0x1000_FFFF</code></td>
            <td>64 KB</td>
            <td>Slave 2 (S2)</td>
            <td>On-Chip BootROM (Hardware Reset Vector at 0x1000_0000)</td>
            <td>R / Execute Only</td>
        </tr>
        <tr>
            <td><code>0x4000_0000 - 0x4000_0FFF</code></td>
            <td>4 KB</td>
            <td>Slave 1 (APB)</td>
            <td>Platform-Level Interrupt Controller (PLIC) Registers</td>
            <td>R / W (Atomic)</td>
        </tr>
        <tr>
            <td><code>0x4001_0000 - 0x4001_0FFF</code></td>
            <td>4 KB</td>
            <td>Slave 1 (APB)</td>
            <td>UART0 (16550 Industrial Serial Console, 115200 Baud)</td>
            <td>R / W (Non-Cacheable)</td>
        </tr>
        <tr>
            <td><code>0x4002_0000 - 0x4002_0FFF</code></td>
            <td>4 KB</td>
            <td>Slave 1 (APB)</td>
            <td>Hardware Security Enclave (AES-256 / DRBG / TRNG Control)</td>
            <td>R / W (Privileged M-Mode)</td>
        </tr>
        <tr>
            <td><code>0x4003_0000 - 0x4003_0FFF</code></td>
            <td>4 KB</td>
            <td>Slave 1 (APB)</td>
            <td>Real-Time Clock (RTC) & Core Timer Interrupt Comparators</td>
            <td>R / W (Non-Cacheable)</td>
        </tr>
        <tr>
            <td><code>0x8000_0000 - 0x8FFF_FFFF</code></td>
            <td>256 MB</td>
            <td>Slave 0 (S0)</td>
            <td>DDR4 SDRAM Main Memory (32-bit Single-Channel 1.2 GHz)</td>
            <td>R / W / Execute / DMA</td>
        </tr>
        <tr>
            <td><code>All Other Apertures</code></td>
            <td>&mdash;</td>
            <td>Slaves 3..8</td>
            <td>DECERR Error Trap (Returns 2b11 and 64hDEAD_DEAD_DEAD_DEAD)</td>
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
