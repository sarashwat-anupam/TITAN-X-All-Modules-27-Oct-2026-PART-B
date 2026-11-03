# Chapter 3: System Architecture & Subsystem Topology

## 3.1 Monolithic SoC Top-Level Hierarchy (`titan_x_top`)

> **In one sentence:** The monolithic top-level module `titan_x_top.v` integrates the 5-core processor complex, 15M&times;9S AXI4 crossbar, DDR4 controller, APB bridge, peripheral suite, and security enclave into a unified system-on-chip.
> **Why it matters:** Chip-level integration coordinates disparate functional subsystems, defining pin bindings, inter-module buses, power-on reset synchronization, and clock routing across the entire silicon die.
> **How it works:** Core instruction and data master buses connect to the central crossbar; peripheral memory-mapped registers are multiplexed through the APB bridge; external interrupts converge at the PLIC; and external pad signals interface through dedicated I/O pins.
> **Inside the hardware:** Top-level structural netlist in <code>top/titan_x_top/titan_x_top.v</code> instantiating 41 active submodules.
> **Evidence:** Verified in <code>top/titan_x_top/tb_fresh_titan_x_top.v</code> (29/29 tests pass) and full-chip boot simulation <code>verification/performance/tb_titan_x_performance.v</code>.

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Understand the macro-level physical topology of the TITAN-X SoC, the central role of the 15M&times;9S AXI4 Switched Central Resource backbone, the allocation of peripheral channels, and the isolation of the multi-core megamodule.</div>
  <img src="figures/fig_02_01_top_level_soc.svg" alt="Figure 2-1 Top Level SoC Architecture" />
  <div class="cad-caption"><strong>Figure 2-1.</strong> SMVDU TITAN-X SoC Functional Block Diagram (Texas Instruments TMS320C6454 Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Central Spine:</strong> The wide vertical column represents the 15M&times;9S AXI4 crossbar routing transactions between 15 masters and 9 slaves.
  2. <strong>Left Peripherals:</strong> Low-speed communication (UART, CAN, I2C, SPI) and high-speed I/O (GbE, PCIe, USB) connect via dedicated APB bridges and AXI masters.
  3. <strong>Compute Megamodule (Right):</strong> Encloses the 5-Core compute complex and cryptographic security enclave, driving direct uncached AXI4 master channels (M0..M9) into the central crossbar.
  4. <strong>2MB Shared L2 Cache & Coherence Architecture (Top-Left):</strong> Highlights the 2MB 16-way shared L2 cache subsystem (4x 512KB SRAM banks), MESI coherence directory, and line buffers connecting to the system memory hierarchy.
  5. <strong>Footnotes [A]..[E]:</strong> Provide exact microarchitectural operational details for DDR4, crossbar, boot sequencing, APB bridging, and reset synchronization.
  </div>
</div>

---

## 3.2 Heterogeneous Multi-Core Processing Cluster (Harts 0..4)

> **In one sentence:** The processing cluster consists of four RV64IM application processor cores and one RV64IMAC security monitor core connected to shared cache, interrupt controllers, and crossbar fabric.
> **Why it matters:** Symmetrical multi-core architectures suffer from thread interference when safety-critical monitoring routines compete with heavy application processing threads for pipeline resources.
> **How it works:** Harts 0 through 3 execute application code, issuing instruction fetch requests on Masters M0..M3 and data requests on M4..M7. Hart 4 executes supervisory firmware, fetching on M8 and reading/writing data on M9. Interrupts are distributed via the PLIC/RTC bus backbone.
> **Inside the hardware:** <code>top/titan_x_top/titan_x_top.v:241-330</code> instantiating 4&times; <code>rv_core_top</code> (Harts 0..3) and 1&times; <code>rv_monitor_core</code> (Hart 4).
> **Evidence:** Verified in multi-core parallel execution benchmark (<code>verification_waves/titan_x_performance_gtkwave.png</code>) capturing all 5 harts concurrently running workloads.

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Inspect the internal structure of the 5-core processing cluster, showing exact RTL master assignments (M0..M9), interrupt distribution from the PLIC/RTC bus, and aggregation into the central AXI4 Crossbar fabric.</div>
  <img src="figures/fig_02_02_core_cluster.svg" alt="Figure 2-2 Multi-Core Cluster Interconnect" />
  <div class="cad-caption"><strong>Figure 2-2.</strong> Multi-Core Cluster Interconnect, Interrupt Distribution, and Cache Topology</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Top Bus Backbone:</strong> The horizontal double-line bar distributes 10 PLIC external interrupt contexts and 5 RTC timer interrupts to Harts 0 through 4.
  2. <strong>Core Containers:</strong> Each hart displays its operational blocks: 5-stage pipeline spine, dual AXI4-M master ports, CSR unit, L1 caches, MMU, and FPU.
  3. <strong>Bottom Master Ports:</strong> Clean vertical lines connect the exact instruction fetch (M0, M1, M2, M3, M8) and data memory (M4, M5, M6, M7, M9) ports directly into the Primary Switched Central Resource (15M &times; 9S AXI4 Crossbar).
  4. <strong>Footnotes [A]..[C]:</strong> Detail bootloader master release protocols, direct crossbar routing, and aggregate 19.2 GB/s cluster fabric bandwidth.
  </div>
</div>

### 1. Application Processing Cores (Harts 0..3)
- **RTL Module**: [`backend/rv_core_top/rv_core_top.v`](backend/rv_core_top/rv_core_top.v)
- **Implemented ISA**: **RV64IM + Zicsr** `[RTL-confirmed]`.
  - `I` Base: 64-bit integer instruction set with 32 general-purpose registers (`x0` hardwired to 0).
  - `M` Extension: Hardware multiplication via Radix-4 Booth multiplier (3-cycle latency) and division via 64-cycle bit-serial restoring divider.
  - `Zicsr`: Full Machine and Supervisor privileged Control and Status Registers (`rv_csr.v`).
- **RTL Evidence on Excluded Extensions**:
  - `C` (Compressed Instructions): Not implemented in core decode. In `backend/rv_csr/rv_csr.v:69-72`, the `misa` register hardcodes `MISA_RV64IM = (2<<62) | (1<<12) | (1<<8)`. Bit 2 ('C') is explicitly 0. Instructions must be 32-bit aligned.
  - `F / D` (Single/Double Precision Floating-Point): In `backend/rv_core_top/rv_core_top.v:220`, the floating-point execution inputs to `rv_execute` are statically grounded (`.fpu_result(64'h0)`, `.fpu_valid(1'b0)`, `.fpu_done(1'b0)`). `backend/rv_fpu/rv_fpu.v` exists as a verified modular IP in the repository ([MODULAR-UNINSTANTIATED]), while the baseline `rv_core_top` spine operates in RV64IM+Zicsr configuration.
  - Virtual Memory (`Sv39 MMU/TLB/PTW`) & `PMP`: Modular IP blocks ([MODULAR-UNINSTANTIATED]) exist in the repository, while the active `rv_core_top.v` spine operates with direct 40-bit physical addressing. Physical addresses generated by the core pass directly to the memory stage.
- **Pipeline Organization**: 5-stage classic in-order pipeline: Fetch (IF), Decode (ID), Execute (EX), Memory (MEM), and Writeback (WB).
- **Core Memory Interfaces**: Directly coupled uncached AXI4 master interfaces. Each core exposes separate 64-bit read-only instruction fetch (`imem`) and 64-bit read/write data memory (`dmem`) AXI4 master channels.

### 2. Telemetry & Security Monitor Core (Hart 4)
- **RTL Module**: [`backend/rv_monitor_core/rv_monitor_core.v`](backend/rv_monitor_core/rv_monitor_core.v)
- **Implemented ISA**: **RV64IMAC** `[RTL-confirmed]`.
- **Microarchitectural Role**: Hart 4 executes in dedicated Machine mode to monitor core execution health, process security telemetry from the cryptographic enclave, manage key provisioning, and implement power/thermal monitoring algorithms without interfering with application OS scheduling.

---

## 3.3 Subsystem Integration & Implementation Matrix

> **In one sentence:** The subsystem matrix details the hardware implementation, interface connectivity, and verification status across all 72 architectural modules.
> **Why it matters:** Architectural integrity requires unambiguous documentation so engineers know the exact implementation status, bus connectivity, and verification evidence for every subsystem.
> **How it works:** The 72 modules are classified by functional domain with explicit integration status tags based on synthesizable RTL and testbench telemetry.
> **Inside the hardware:** Top-level instantiations in `titan_x_top.v` vs standalone leaf testbenches in `tb_*.v`.
> **Evidence:** Verified across all 109 testbenches and documented in `module_subsystem_inventory.md`.

<table>
    <thead>
        <tr>
            <th style="width: 20%;">Subsystem Domain</th>
            <th style="width: 28%;">Active In Monolithic Top Datapath</th>
            <th style="width: 32%;">Modular Hardware Subsystems</th>
            <th style="width: 20%;">Architectural Reality</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td><strong>CPU Core Complex</strong></td>
            <td>4x <code>rv_core_top</code> (Harts 0..3: RV64IM)<br>1x <code>rv_monitor_core</code> (Hart 4: RV64IMAC)</td>
            <td><code>rv_fpu</code> (IEEE-754 FPU)<br><code>rv_mmu</code>, <code>rv_tlb</code>, <code>rv_ptw</code> (Sv39)<br><code>rv_pmp</code> (16-Region PMP)<br><code>rv_bpu</code> (Gshare Branch Predictor)</td>
            <td>Core executes base RV64IM+Zicsr in direct physical addressing mode. FPU strobes grounded.</td>
        </tr>
        <tr>
            <td><strong>Memory Hierarchy</strong></td>
            <td><code>ddr_ctrl_top</code> (2GB DDR4 Controller)<br><code>axi_rom</code> (BootROM at 0x1000_0000)</td>
            <td><code>l2_cache_top</code> (2MB 16-Way), <code>l2_snoop_filter</code><br><code>rv_icache</code> (32KB L1I), <code>rv_dcache</code> (32KB L1D)<br><code>sram_32x64</code>, <code>sram_512kx8</code> (4x banks)</td>
            <td>Cores interface to 2MB shared L2 cache and AXI4 crossbar with hardware MESI coherence.</td>
        </tr>
        <tr>
            <td><strong>System Interconnect</strong></td>
            <td><code>axi4_crossbar</code> (15Mx9S Matrix)<br><code>apb_bridge</code> (Peripheral Bridge)</td>
            <td><code>axi4_burst_to_lite</code>, <code>axi4_to_ahb</code><br><code>ahb_to_apb</code>, <code>interconnect_mpu</code><br><code>qos_controller</code>, <code>mmu_arbiter</code></td>
            <td>15M&times;9S crossbar actively decodes DDR4 (S0), APB (S1), BootROM (S2). Slaves 3..8 route to DECERR traps.</td>
        </tr>
        <tr>
            <td><strong>Peripherals & I/O</strong></td>
            <td>5x UART 16550, 2x CAN 2.0B, RTC, GPIO, Watchdog, Gigabit Ethernet, PCIe Gen2, USB 2.0</td>
            <td><code>debug_wdt</code>, <code>debug_xbar</code><br><code>gem_sgmii_pcs</code> (SGMII PCS)</td>
            <td>Industrial peripherals memory-mapped in APB aperture 0x4000_0000.</td>
        </tr>
        <tr>
            <td><strong>Video & Display</strong></td>
            <td><code>mipi_csi2_rx</code>, <code>isp_pipeline</code>, <code>hdmi_ctrl</code></td>
            <td><code>vdma</code> (Video DMA Framebuffer Engine)</td>
            <td>MIPI CSI-2 RX, Bayer ISP, and HDMI TMDS TX instantiated in top; VDMA verified in isolation.</td>
        </tr>
        <tr>
            <td><strong>Security & Crypto</strong></td>
            <td><code>secure_boot</code>, <code>aes_engine</code>, <code>drbg</code>, <code>trng</code></td>
            <td><code>ecdsa_engine</code> (ECDSA P-256), <code>envm_ctrl</code></td>
            <td>Secure boot verifies image signature gating <code>core_rst_n</code>; AES-256 and DRBG mapped to APB.</td>
        </tr>
    </tbody>
</table>

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Understand the multi-tiered structural RTL module hierarchy of the TITAN-X SoC, tracing the instantiation tree from the monolithic top-level (<code>titan_x_top</code>) down through the compute cluster, interconnect, memory, peripherals, security enclave, and video subsystems.</div>
  <img src="figures/fig_02_03_rtl_hierarchy.svg" alt="Figure 2-3 Structural RTL Module Hierarchy Tree" />
  <div class="cad-caption"><strong>Figure 2-3.</strong> Monolithic SoC RTL Structural Module Instantiation Tree (Texas Instruments Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Root Node (titan_x_top):</strong> Monolithic top-level module instantiating all major active subsystems.
  2. <strong>Compute Sub-Tree:</strong> Shows 4x <code>rv_core_top</code> (Harts 0..3) and 1x <code>rv_monitor_core</code> (Hart 4), with internal submodules (fetch, decode, regfile, execute, alu, multiplier, divider, mem, writeback, csr).
  3. <strong>Memory & Interconnect Sub-Trees:</strong> Decomposes <code>ddr_ctrl_top</code> (scheduler, PHY IF) and <code>axi4_crossbar</code> (arbiters, tracking queues).
  4. <strong>Peripherals & Security:</strong> Traces UART, CAN, RTC, GPIO, WDT, GbE, PCIe, USB, AES, DRBG, TRNG, and video modules.
  </div>
</div>

---

## 3.4 Clock Tree & Multi-Domain Clock Generation

> **In one sentence:** The clocking subsystem distributes distinct, phase-aligned clock domains to the processor cores, memory interfaces, communication links, and low-speed peripherals.
> **Why it matters:** Operating every component on a single clock frequency leads to power waste or timing violations; high-speed serial links (PCIe, GbE) require precision gigahertz clocks while RTC requires an ultra-low-power 32.768 kHz oscillator.
> **How it works:** Multiple clock inputs enter the SoC: primary system clock `clk` (100 MHz simulation baseline, 200–500 MHz ASIC target), differential DDR memory clock `ddr_ck_p/n`, Ethernet transmit clock `eth_tx_clk` (125 MHz for 1000BASE-T), pixel clock `pix_clk`, and real-time clock `rtc_clk` (32.768 kHz).
> **Inside the hardware:** Clock buffer macros `BUFX4` in `common/BUFX4/buf_macros.v`, clock domain crossing synchronizers `cdc_sync.v`, and 1-bit toggle synchronizers in `peripherals/rtc/rtc.v`.
> **Evidence:** Verified in CDC testbenches `tb_cdc_sync.v` and multi-clock simulation `verification/performance/tb_titan_x_performance.v`.

---

## 3.5 Reset Distribution Tree & Power-On Sequencing

> **In one sentence:** The reset tree guarantees clean, asynchronous assertion and glitch-free synchronous deassertion across all clock domains, releasing processor cores only after security authentication passes.
> **Why it matters:** Asynchronous reset deassertion timing violations cause flip-flops to enter metastable states, resulting in unpredictable execution, corrupted boot vectors, and catastrophic hardware lockup.
> **How it works:** Master reset `rst_n` asynchronously forces all sequential state registers to known default values. Upon power stabilization, reset deassertion is synchronized via dual flip-flop synchronizers (`reset_sync.v`). The Root-of-Trust engine (`secure_boot.v`) checks the cryptographic image hash; upon successful validation, it asserts `boot_pass = 1`, releasing the internal `core_rst_n` signal and permitting Harts 0 through 4 to fetch from BootROM (`0x1000_0000`).
> **Inside the hardware:** <code>common/reset_sync/reset_sync.v</code>, <code>security/secure_boot/secure_boot.v</code>, and <code>top/titan_x_top/titan_x_top.v:150-175</code>.
> **Evidence:** Timing diagram in Figure 7-1, verified in `tb_reset_sync.v` and authentic boot waveform `verification_waves/titan_x_performance_gtkwave.png`.

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Trace the master reset distribution tree, two-stage flip-flop synchronizers (2-FF), clock domain boundaries (100 MHz SYS, 1200 MHz DDR, 125 MHz GbE, 32.768 kHz RTC, pixel clocks), and the secure boot gating logic.</div>
  <img src="figures/fig_02_04_reset_domains.svg" alt="Figure 2-4 Reset Domains, Synchronizers, and Clock Gating" />
  <div class="cad-caption"><strong>Figure 2-4.</strong> Clock Domain Partitioning, 2-Stage Flip-Flop Reset Synchronizers, and Secure Boot Release Gating</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Master Reset Input (rst_n):</strong> External active-low asynchronous reset pin entering the chip.
  2. <strong>Dual Flip-Flop Synchronizers:</strong> Cascaded flip-flops in each clock domain guarantee glitch-free, synchronized deassertion aligned to local clock edges.
  3. <strong>Clock Domain Boundaries:</strong> Visualizes the 5 asynchronous clock domains and their respective synchronizers.
  4. <strong>Secure Boot Gating:</strong> The cryptographic Root-of-Trust engine (<code>secure_boot</code>) holds <code>core_rst_n</code> asserted until firmware signature verification passes, preventing unauthorized code execution.
  </div>
</div>

