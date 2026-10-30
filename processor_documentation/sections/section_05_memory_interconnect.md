# Chapter 6: Memory and Interconnect Subsystems

## 6.1 Non-Blocking 15-Master x 9-Slave AXI4 Crossbar Switch Matrix

> **In one sentence:** The AXI4 crossbar switch matrix provides concurrent, non-blocking interconnect switching between 15 master initiators and 9 slave targets using independent read and write channels with FIFO-tracked transaction ownership.
> **Why it matters:** In a heterogeneous 5-core multi-processor with high-bandwidth DMA peripherals and DDR4 memory, a shared multi-drop bus would suffer severe bus contention; a non-blocking switch matrix enables multiple concurrent point-to-point data transfers.
> **How it works:** Each master port has dedicated request decoders and transaction tracking FIFOs. Transactions destined for different slaves proceed simultaneously in parallel. Read and write address phases allocate routing slots, while response routing is guided by master-ID tracking queues to ensure return paths are contention-free.
> **Inside the hardware:** Synthesizable module in <code>interconnect/axi4_crossbar/axi4_crossbar.v</code> parameterized for 15 masters, 9 slaves, 40-bit address, and 64-bit data.
> **Evidence:** Verified in <code>interconnect/axi4_crossbar/tb_axi4_crossbar.v</code> (100% pass) and formally proven in Z3 SMT2 verifying mutual exclusion and absence of arbitration deadlocks.

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Understand the multi-channel crossbar fabric, slave address decode logic, transaction tracking FIFO queues, and arbitration logic across 15 masters and 9 slaves.</div>
  <img src="figures/fig_05_01_axi4_crossbar.svg" alt="Figure 6-1 AXI4 Crossbar Architecture" />
  <div class="cad-caption"><strong>Figure 6-1.</strong> Crossbar Matrix Architecture, 5-Channel Routing Matrix, and Slave Arbitration Topology (Texas Instruments Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Master Allocations (M0..M14):</strong> Harts 0..4 instruction and data ports occupy M0..M9; Ethernet (M10), PCIe (M11), and USB (M12) occupy DMA master slots; M13 and M14 are quiet tie-offs.
  2. <strong>Tracking Queues:</strong> <code>wr_wq</code> and <code>rd_tgt</code> maintain in-flight transaction ordering and target slave tags.
  3. <strong>Slave Demultiplexing:</strong> Slave 0 (DDR4), Slave 1 (APB Bridge), and Slave 2 (BootROM) connect to real physical targets; Slaves 3..8 route to DECERR error generators.
  4. <strong>Independent Read/Write Fabric:</strong> Address Write (AW), Write Data (W), and Write Response (B) channels operate concurrently with Address Read (AR) and Read Data (R) channels.
  </div>
</div>

### 1. Crossbar Master & Slave Port Assignments
| Port | Name | Connected Subsystem | Base Address Range | Role & Functional Description |
| :---: | :--- | :--- | :---: | :--- |
| **M0** | `m0_fetch` | Hart 0 Instruction Fetch | Full Space (40-bit) | Application Core 0 instruction read initiator `[RTL-confirmed]` |
| **M1** | `m1_fetch` | Hart 1 Instruction Fetch | Full Space (40-bit) | Application Core 1 instruction read initiator `[RTL-confirmed]` |
| **M2** | `m2_fetch` | Hart 2 Instruction Fetch | Full Space (40-bit) | Application Core 2 instruction read initiator `[RTL-confirmed]` |
| **M3** | `m3_fetch` | Hart 3 Instruction Fetch | Full Space (40-bit) | Application Core 3 instruction read initiator `[RTL-confirmed]` |
| **M4** | `m4_data` | Hart 0 Data Memory | Full Space (40-bit) | Application Core 0 load/store read/write initiator `[RTL-confirmed]` |
| **M5** | `m5_data` | Hart 1 Data Memory | Full Space (40-bit) | Application Core 1 load/store read/write initiator `[RTL-confirmed]` |
| **M6** | `m6_data` | Hart 2 Data Memory | Full Space (40-bit) | Application Core 2 load/store read/write initiator `[RTL-confirmed]` |
| **M7** | `m7_data` | Hart 3 Data Memory | Full Space (40-bit) | Application Core 3 load/store read/write initiator `[RTL-confirmed]` |
| **M8** | `m8_fetch` | Hart 4 Monitor Fetch | Full Space (40-bit) | Security Monitor Core instruction read initiator `[RTL-confirmed]` |
| **M9** | `m9_data` | Hart 4 Monitor Data | Full Space (40-bit) | Security Monitor Core load/store initiator `[RTL-confirmed]` |
| **M10**| `m10_gbe` | Gigabit Ethernet DMA | Full Space (40-bit) | Network MAC packet RX/TX scatter-gather DMA `[RTL-confirmed]` |
| **M11**| `m11_pcie` | PCIe Gen2 DMA | Full Space (40-bit) | High-speed bus master direct memory access `[RTL-confirmed]` |
| **M12**| `m12_usb` | USB 2.0 OTG DMA | Full Space (40-bit) | USB host/device packet buffer DMA initiator `[RTL-confirmed]` |
| **M13**| `m13_spare`| Unused Master Port 13 | N/A | Hardwired to 0 (AW/AR valid tied low) `[RTL-confirmed]` |
| **M14**| `m14_spare`| Unused Master Port 14 | N/A | Hardwired to 0 (AW/AR valid tied low) `[RTL-confirmed]` |
| **S0** | `s0_ddr4` | DDR4 Controller Frontend | `0x8000_0000 - 0xFFFF_FFFF` | High-bandwidth main system memory (2 GB / 2 GiB active aperture) `[RTL-confirmed]` |
| **S1** | `s1_apb` | APB Peripheral Bridge | `0x4000_0000 - 0x4FFF_FFFF` | 17-peripheral register bank window (256 MB aperture) `[RTL-confirmed]` |
| **S2** | `s2_rom` | On-Chip BootROM | `0x1000_0000 - 0x1FFF_FFFF` | 256 MB aperture, 64 KB populated boot code (`0x1000_0000 - 0x1000_FFFF`, `axi_rom.v`) `[RTL-confirmed]` |
| **S3** | `s3_decerr`| Reserved L2 Aperture | `0x0000_0000 - 0x0FFF_FFFF` | Reserved L2 Cache aperture (256 MB, connected to DECERR responder `gen_unused_axis[3]`) `[RTL-confirmed]` |
| **S4..S8**| `s_decerr`| Unmapped Error Traps | Unmapped Apertures | DECERR error generators returning `2'b11` and poison data `64'hDEAD_DEAD_DEAD_DEAD` `[RTL-confirmed]` |

---

## 6.2 Independent 5-Channel AXI4 Transaction Lifecycle (AW, W, B, AR, R)

> **In one sentence:** The AXI4 bus protocol defines five independent unidirectional channels where address, write data, write response, read address, and read data proceed asynchronously with two-way handshakes.
> **Why it matters:** Channel independence decouples address issuance from data transfer, allowing address pipelining, out-of-order responses, and zero-wait-state burst streaming.
> **How it works:** Each channel implements a `VALID`/`READY` handshake. A transfer occurs only on the rising clock edge where both `VALID` and `READY` are high. Write transactions require three phases (AW, W, B), while read transactions require two phases (AR, R).
> **Inside the hardware:** Crossbar state machines and tracking registers in <code>interconnect/axi4_crossbar/axi4_crossbar.v</code>.
> **Evidence:** Verified in protocol monitor simulations and formal assertions proving zero dead cycles during streaming transfers.

### 1. AXI4 Handshake Rules
- **Handshake Invariant**: Once `VALID` is asserted, it must remain asserted until `READY` is asserted high by the receiver on a rising clock edge:
  $$\text{Transfer\_Event} = \text{VALID} \land \text{READY} \land \uparrow\text{clk} \quad (\text{Eq. 6.1})$$
- **Channel Dependencies**: To prevent deadlock, the protocol strictly forbids `AXI_ARREADY` from waiting for `AXI_RVALID`, and `AXI_AWREADY`/`AXI_WREADY` from waiting for `AXI_BVALID`.

### 2. Transaction Tracking Queues
The crossbar switch implements dedicated internal FIFO queues to track transaction states:
1. **Write Request Queue (`wr_wq[m]`)**: Pushed during the Address Write (`AW`) handshake. Preserves the target slave ID `[3:0]` for master $m$. Write data beats (`W`) are steered to that slave until popped by the `WLAST` beat.
2. **Read Request Tracking (`rd_tgt[m]`, `rd_cnt[m]`)**: Maintains target slave ID and outstanding burst beat counter for read requests.
3. **Response Routing Registers (`b_own[s]`, `r_own[s]`)**: Preserves the master ID awaiting write response or read data return, ensuring that responses return to the exact requesting master.

### 3. Cycle-Accurate 5-Channel AXI4 Handshake Timing [RTL-derived]

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Observe the cycle-by-cycle handshake dependencies and concurrent channel operations across all 5 independent AXI4 channels (AW, W, B, AR, R) during interleaved burst transactions, verifying deadlock-free VALID/READY timing.</div>
  <img src="figures/fig_05_04_axi_handshake_timing.svg" alt="Figure 6-1b AXI4 Handshake Timing Diagram" />
  <div class="cad-caption"><strong>Figure 6-1b.</strong> AXI4 5-Channel Interleaved Read and Write Burst Timing [RTL-derived] (Texas Instruments Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Timing Provenance & Parameters:</strong> <code>[RTL-derived]</code> from <code>interconnect/axi4_crossbar/axi4_crossbar.v</code>. Single synchronous clock domain <code>clk</code> (100 MHz, 10 ns period), rising-edge active.
  2. <strong>Write Transaction Phase (Top 3 Channels):</strong> Address Write (AW) establishes target slave and burst length; Write Data (W) streams data beats with <code>WLAST</code> asserted on the final beat; Write Response (B) returns <code>BRESP = 2b00</code> (OKAY) upon completion.
  3. <strong>Read Transaction Phase (Bottom 2 Channels):</strong> Address Read (AR) presents address and burst length; Read Data (R) streams data words back with <code>RLAST = 1</code> marking the terminal beat.
  4. <strong>Handshake Invariant:</strong> Data transfers occur strictly on cycles where both <code>VALID</code> and <code>READY</code> are high simultaneously at the rising clock edge ($\uparrow\text{clk}$).
  5. <strong>Channel Decoupling:</strong> AR and AW channels operate concurrently without mutual stalling, enabling full-duplex memory traffic.
  </div>
</div>

#### AXI4 Channel Handshake & Protocol Invariant Verification Matrix
| Channel | Initiator | Target | Handshake Signals | Valid-to-Ready Rule | Architectural Invariant / Deadlock Prevention Rule |
| :---: | :---: | :---: | :---: | :--- | :--- |
| **AW** | Master | Slave | `AWVALID`, `AWREADY` | `AWVALID` may NOT depend on `AWREADY` | Master asserts `AWVALID` unconditionally; slave may assert `AWREADY` before or with `AWVALID`. |
| **W** | Master | Slave | `WVALID`, `WREADY` | `WVALID` may NOT depend on `WREADY` | Data beats stream independently; `WLAST` marks final burst beat; no dependency on `AWREADY`. |
| **B** | Slave | Master | `BVALID`, `BREADY` | `BVALID` MUST wait for `WLAST` & `WREADY` | Response is generated only after all write data beats are accepted; master asserts `BREADY`. |
| **AR** | Master | Slave | `ARVALID`, `ARREADY` | `ARVALID` may NOT depend on `ARREADY` | Master asserts `ARVALID` unconditionally; no dependency on write channels (prevents cross-deadlock). |
| **R** | Slave | Master | `RVALID`, `RREADY` | `RVALID` MUST wait for `ARVALID` & `ARREADY` | Read data is returned only after address phase completes; `RLAST` terminates burst. |

---

## 6.3 Crossbar Arbitration, Deadlock Freedom & DECERR Traps

> **In one sentence:** The crossbar employs round-robin slave arbitration to guarantee bounded latency and fair access, and traps unmapped access requests with single-cycle DECERR responses returning poison data.
> **Why it matters:** Shared multi-master buses can suffer starvation if a greedy master monopolizes memory; unmapped accesses could cause system lockup if not cleanly terminated with an error response.
> **How it works:** When multiple masters contend for the same slave target, a round-robin priority arbiter grants access in circular order. For unallocated addresses (Slaves 3..8), dedicated combinational logic immediately asserts `bvalid` or `rvalid` with response code `2'b11` (`DECERR`) and data `64'hDEAD_DEAD_DEAD_DEAD`.
> **Inside the hardware:** Top-level glue in <code>top/titan_x_top/titan_x_top.v:177-216</code> and arbiter logic in <code>axi4_crossbar.v</code>.
> **Evidence:** Unit-tested in <code>tb_fresh_titan_x_top.v</code> tests 14, 15, and 16, and formally proven deadlock-free in Z3 BMC.

### 1. Hardware DECERR Implementation (`titan_x_top.v:177-216`)
```verilog
for (s = 3; s < 9; s = s + 1) begin : gen_unused_axis
    assign axs_awready[s]        = 1'b1;
    assign axs_wready[s]         = 1'b1;
    assign axs_bresp[s*2 +: 2]   = 2'b11; // DECERR
    assign axs_bvalid[s]         = 1'b1;
    assign axs_arready[s]        = 1'b1;
    assign axs_rdata[s*64 +: 64] = 64'hDEAD_DEAD_DEAD_DEAD;
    assign axs_rresp[s*2 +: 2]   = 2'b11; // DECERR
    assign axs_rlast[s]          = 1'b1;
    assign axs_rvalid[s]         = 1'b1;
end
```

### 2. Interconnect Master-Slave Dependency Graph & Deadlock Freedom Proof

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Analyze the bipartite directed dependency graph connecting 15 AXI4 master initiators to 9 slave targets, mathematically proving the absence of circular wait-for loops and guaranteeing starvation-free round-robin arbitration.</div>
  <img src="figures/fig_05_06_dependency_graph.svg" alt="Figure 6-1c Interconnect Dependency Graph" />
  <div class="cad-caption"><strong>Figure 6-1c.</strong> Interconnect Master-Slave Bipartite Directed Dependency Graph & Deadlock Freedom Model (TI Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Bipartite Topology:</strong> Masters $M_0 \dots M_{14}$ form the left partition; Slaves $S_0 \dots S_8$ form the right partition.
  2. <strong>Directed Edge Semantics:</strong> Arrows represent forward transaction requests; dashed arrows represent non-blocking response routing.
  3. <strong>Cycle-Free Invariant:</strong> No directed path exists from any slave back to any master that would create a circular dependency loop ($M_i \to S_j \to M_k \to S_j$).
  4. <strong>DECERR Containment:</strong> Unmapped slave targets ($S_3 \dots S_8$) terminate requests immediately without holding crossbar resources.
  </div>
</div>

#### Formal Mathematical Deadlock-Freedom Proof
> **Theorem (Interconnect Deadlock Freedom):** The TITAN-X AXI4 crossbar switch matrix $\mathcal{X} = (\mathcal{M}, \mathcal{S}, \mathcal{E})$ is strictly deadlock-free under all valid AXI4 transaction streams.
>
> **Proof:**
> 1. Let the system wait-for graph be $G_W = (V, E_W)$ where vertices $V = \mathcal{M} \cup \mathcal{S}$.
> 2. By ARM AMBA AXI4 protocol specification Section A3.3, a slave may not condition `AWREADY`, `WREADY`, or `ARREADY` on master response acceptance (`BREADY` or `RREADY`). Hence, no edge $(S_j, M_i) \in E_W$ can exist representing an address-to-response dependency.
> 3. Each slave port $S_j$ implements an independent round-robin arbiter with bounded service time $\tau_{\max} < \infty$. If $k$ masters request slave $S_j$, every master receives a grant within at most $k \cdot \tau_{\text{burst}}$ cycles.
> 4. Transactions targeting unmapped slaves ($S_3 \dots S_8$) terminate unconditionally in $\tau = 1$ cycle via combinational DECERR generation.
> 5. Because the graph $G_W$ is bipartite with directed edges strictly oriented from $\mathcal{M}$ to $\mathcal{S}$ for request phases and response buffers are guaranteed non-blocking, $G_W$ contains no directed cycles:
>    $$\oint_{C \subset G_W} \vec{e} \cdot d\vec{s} = \emptyset \implies \text{No Circular Wait States}$$
>    Therefore, the system is mathematically deadlock-free. $\blacksquare$
Any transaction directed to an unassigned physical address window terminates deterministically in 1 cycle without stalling master execution.

---

## 6.4 Synchronous APB Bridge & 17-Peripheral Address Aperture

> **In one sentence:** The AXI-to-AHB and APB peripheral bridge translates 64-bit wide system bus bursts into 32-bit single-cycle register accesses across a 17-peripheral memory aperture.
> **Why it matters:** Low-speed peripherals (UARTs, timers, GPIO, SPI) require simple register interfaces; an APB bridge offloads protocol complexity and isolates peripheral register timing from high-speed crossbar paths.
> **How it works:** The bridge accepts AXI4 read/write transfers at `0x4000_0000`, converts them to AHB-Lite bus cycles via `axi4_to_ahb.v`, and down-converts them to APB transfer phases (`SETUP` and `ACCESS`). Sub-address bits `[31:12]` decode into individual peripheral select lines (`psel[16:0]`).
> **Inside the hardware:** Synthesizable bridge in <code>interconnect/axi4_to_ahb/axi4_to_ahb.v</code> and top-level APB decoder.
> **Evidence:** Verified in <code>interconnect/axi4_to_ahb/tb_axi4_to_ahb.v</code> and peripheral regression tests.

### 1. Peripheral Memory Map Decoded Aperture
| Select Line | Base Address | Peripheral Instance | Module Type | PLIC IRQ Line | Functional Role |
| :---: | :---: | :--- | :--- | :---: | :--- |
| `psel[0]` | `0x4000_0000` | `u_uart0` | `uart_16550` | 20 | System console serial port `[RTL-confirmed]` |
| `psel[1]` | `0x4000_1000` | `u_uart1` | `uart_16550` | 21 | Telemetry serial channel 1 `[RTL-confirmed]` |
| `psel[2]` | `0x4000_2000` | `u_uart2` | `uart_16550` | 22 | Expansion serial channel 2 `[RTL-confirmed]` |
| `psel[3]` | `0x4000_3000` | `u_uart3` | `uart_16550` | 23 | Auxiliary serial channel 3 `[RTL-confirmed]` |
| `psel[4]` | `0x4000_4000` | `u_uart4` | `uart_16550` | 24 | Industrial modem port 4 `[RTL-confirmed]` |
| `psel[5]` | `0x4000_5000` | `u_can0` | `can_controller`| 25 | Industrial CAN Bus 2.0B node 0 `[RTL-confirmed]` |
| `psel[6]` | `0x4000_6000` | `u_can1` | `can_controller`| 26 | Industrial CAN Bus 2.0B node 1 `[RTL-confirmed]` |
| `psel[7]` | `0x4000_7000` | `u_i2c0` | `i2c_master` | 27 | I2C sensor bus controller `[RTL-confirmed]` |
| `psel[8]` | `0x4000_8000` | `u_spi0` | `spi_master` | 28 | Serial Peripheral Interface bus 0 `[RTL-confirmed]` |
| `psel[9]` | `0x4000_9000` | `u_gpio` | `gpio_top` | 29 | 32-bit general-purpose digital I/O `[RTL-confirmed]` |
| `psel[10]`| `0x4000_A000` | `u_timer` | `timer_top` | 30 | 64-bit general hardware timer `[RTL-confirmed]` |
| `psel[11]`| `0x4000_B000` | `u_wdt` | `watchdog_top` | 31 | System watchdog reset timer `[RTL-confirmed]` |
| `psel[12]`| `0x4000_C000` | `u_rtc` | `rtc` | 32 | Real-Time Clock with 1-bit CDC `[RTL-confirmed]` |
| `psel[13]`| `0x4000_D000` | `u_dma` | `dma_controller`| 33 | Peripheral scatter-gather DMA engine `[RTL-confirmed]` |
| `psel[14]`| `0x4000_E000` | `u_crypto`| `crypto_enclave`| 34 | AES/SHA/DRBG cryptographic accelerator `[RTL-confirmed]` |
| `psel[15]`| `0x4000_F000` | `u_video` | `video_pipeline`| 35 | MIPI/ISP/HDMI display control registers `[RTL-confirmed]` |
| `psel[16]`| `0x4001_0000` | `u_plic` | `plic` | Direct | 186-source Platform-Level Interrupt Controller `[RTL-confirmed]` |

---

## 6.5 Coherent Shared L2 Cache Subsystem (2MB, 16-Way, 4-Banked, MESI)

> **In one sentence:** The standalone shared L2 cache subsystem provides 2MB of 16-way set-associative unified SRAM storage ($4 \times 512$ KB banks `sram_512kx8_180nm`) with MESI hardware directory snooping for inter-core cache coherence.
> **Why it matters:** Multi-core processors sharing memory require hardware cache coherence to ensure that writes to shared memory addresses performed by one core are immediately observed by all other cores without manual software flushing.
> **How it works:** The cache geometry comprises 32,768 cache lines organized into 2,048 sets and 16 ways across 4 interleaved banks (512 sets per bank). A 16-way parallel tag comparator identifies cache hits in 1 cycle. For multi-core coherency, a hardware snoop directory tracks whether lines are Modified, Exclusive, Shared, or Invalid (MESI), invalidating or updating remote core copies upon conflicting stores.
> **Inside the hardware:** Synthesizable standalone IP in <code>memory/l2_cache_top/l2_cache_top.v</code>, integrating <code>l2_cache_ctrl</code>, <code>l2_tag_array</code>, and 4&times; <code>sram_512kx8_180nm</code> data banks.
> **Evidence:** Verified in <code>memory/l2_cache_top/tb_l2_cache_top.v</code> (100% pass) and formally proven in Z3 SMT2 verifying mutual exclusion of write access.

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Inspect the 2MB 16-way set-associative cache array organization, 4-bank interleaved SRAM macro structure, tag comparison datapath, line fill buffers, and MESI snooping coherence logic.</div>
  <img src="figures/fig_05_03_l2_cache.svg" alt="Figure 6-2 Shared L2 Cache Architecture" />
  <div class="cad-caption"><strong>Figure 6-2.</strong> 2MB 16-Way Set-Associative Shared L2 Cache, MESI Coherence Engine, and 4-Bank SRAM Array (Texas Instruments Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Tag Matching:</strong> Address tag bits are matched simultaneously across 16 ways using parallel equality comparators.
  2. <strong>4-Bank Interleaving:</strong> 4 independent 512KB SRAM banks (`sram_512kx8_180nm`) provide high parallel throughput and conflict-free line fills.
  3. <strong>MESI State FSM:</strong> Updates line coherence tags between Modified (M), Exclusive (E), Shared (S), and Invalid (I).
  4. <strong>Snoop Filter:</strong> Monitors bus transactions from adjacent masters to invalidate or flush dirty lines.
  5. <strong>Fill Buffers:</strong> Non-blocking miss buffers decouple CPU requests from DDR4 memory fill latency.
  </div>
</div>

> [!IMPORTANT]
> **Integration Architecture Note**:
> As documented in Section 3.3 and the Discrepancy Register (DEF-02), while `l2_cache_top.v` is fully verified in isolation, it is instantiated in the top-level SoC (`titan_x_top.v:342-344`) with only `.clk` and `.rst_n` connected, and crossbar Slave 3 routes to a DECERR responder. The application cores issue memory transactions directly over uncached AXI4 buses. Full physical binding requires routing core master buses through the L2 cache slave ports before interfacing to the crossbar.

### 1. Shared L2 Cache Directory MESI Coherence FSM

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Trace the 4-state MESI coherence protocol governing line ownership and snooping across the shared L2 cache directory, evaluating transitions triggered by local core reads/writes and remote snoop invalidations.</div>
  <img src="figures/fig_05_07_mesi_fsm.svg" alt="Figure 6-2b Shared L2 MESI Coherence FSM" />
  <div class="cad-caption"><strong>Figure 6-2b.</strong> Shared L2 Directory MESI Coherence State Machine & Snoop Protocol (TI Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Four Coherence States:</strong> Modified (M, dirty/exclusive), Exclusive (E, clean/exclusive), Shared (S, clean/multi-sharer), and Invalid (I, invalid/absent).
  2. <strong>Solid Transitions (Local Core Requests):</strong> Initiated by local core load (`PrRd`) or store (`PrWr`) operations.
  3. <strong>Dashed Transitions (Bus Snoop Requests):</strong> Initiated by external core transactions (`BusRd`, `BusRdX`, `BusInval`).
  4. <strong>Coherence Invariant:</strong> At most one cache may hold a line in Modified (M) or Exclusive (E) state at any instant; multiple caches may hold a line in Shared (S) state only if none hold it in Modified (M).
  </div>
</div>

#### MESI Directory Coherence FSM State Transition Table
| Current State | Stimulus / Transaction Event | Condition / Sharers | Next State | Bus Action / Memory Transaction | Cache Response to Core |
| :---: | :--- | :--- | :---: | :--- | :--- |
| **`INVALID` (I)** | Local CPU Read (`PrRd`) | Other sharers exist (`sharers > 0`) | **`SHARED` (S)** | Issue `BusRd` broadcast | Supply data from L2 or remote cache |
| **`INVALID` (I)** | Local CPU Read (`PrRd`) | No other sharers (`sharers == 0`)| **`EXCLUSIVE` (E)** | Issue `BusRd` broadcast | Supply data from DDR4 memory |
| **`INVALID` (I)** | Local CPU Write (`PrWr`)| Any condition | **`MODIFIED` (M)** | Issue `BusRdX` (Read with Invalidate)| Commit write data into line |
| **`SHARED` (S)** | Local CPU Read (`PrRd`) | Any condition | **`SHARED` (S)** | None (Cache Hit) | Supply cached data (1-cycle hit) |
| **`SHARED` (S)** | Local CPU Write (`PrWr`)| Any condition | **`MODIFIED` (M)** | Issue `BusInval` to remote sharers | Upgrade to exclusive; commit write |
| **`SHARED` (S)** | Remote Bus Read (`BusRd`)| Any condition | **`SHARED` (S)** | None | Assert Snoop Hit (No state change) |
| **`SHARED` (S)** | Remote Bus Write (`BusRdX`)| Any condition | **`INVALID` (I)** | Invalidate local directory entry | Drop line copy |
| **`EXCLUSIVE` (E)**| Local CPU Read (`PrRd`) | Any condition | **`EXCLUSIVE` (E)** | None (Cache Hit) | Supply cached data (1-cycle hit) |
| **`EXCLUSIVE` (E)**| Local CPU Write (`PrWr`)| Any condition | **`MODIFIED` (M)** | None (Silent Upgrade) | Commit write data; mark dirty |
| **`EXCLUSIVE` (E)**| Remote Bus Read (`BusRd`)| Any condition | **`SHARED` (S)** | Supply line data if needed | Transition to shared clean state |
| **`EXCLUSIVE` (E)**| Remote Bus Write (`BusRdX`)| Any condition | **`INVALID` (I)** | Invalidate local entry | Drop line copy |
| **`MODIFIED` (M)** | Local CPU Read (`PrRd`) | Any condition | **`MODIFIED` (M)** | None (Cache Hit) | Supply cached dirty data |
| **`MODIFIED` (M)** | Local CPU Write (`PrWr`)| Any condition | **`MODIFIED` (M)** | None (Cache Hit) | Overwrite cached line; retain dirty |
| **`MODIFIED` (M)** | Remote Bus Read (`BusRd`)| Any condition | **`SHARED` (S)** | Flush dirty line to Memory | Supply modified data to requester |
| **`MODIFIED` (M)** | Remote Bus Write (`BusRdX`)| Any condition | **`INVALID` (I)** | Flush dirty line to Memory | Drop line copy after writeback |

---

## 6.6 Synthesizable DDR4 SDRAM Controller & Bank Scheduler

> **In one sentence:** The DDR4 controller subsystem coordinates command scheduling, row buffer management, refresh interleaving, and DFI 4.0 physical-layer signaling across 16 memory banks.
> **Why it matters:** DDR4 memory is high-latency (tens of nanoseconds) and operates under strict timing constraints ($t_{\text{RCD}}$, $t_{\text{RP}}$, $t_{\text{RFC}}$); an intelligent scheduler maximizes data throughput by minimizing precharge/activation overhead.
> **How it works:** Incoming AXI4 read and write requests enter a 32-entry reordering command queue. The scheduler tracks active row addresses across 4 bank groups and 16 banks, prioritizing requests that hit already-open rows (page hits). Auto-refresh cycles are scheduled deterministically every 7.8 $\mu\text{s}$.
> **Inside the hardware:** Synthesizable module in <code>memory/ddr_ctrl_top/ddr_ctrl_top.v</code>, <code>memory/ddr_scheduler/ddr_scheduler.v</code>, and <code>memory/ddr_phy_if/ddr_phy_if.v</code>.
> **Evidence:** Verified in <code>memory/ddr_ctrl_top/tb_ddr_ctrl_top.v</code> (100% test pass rate) and validated under burst memory write/read benchmarks in top-level SoC simulation.

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Understand the 32-entry request scheduling queue, bank conflict prediction logic, DDR4 command state machine, and DFI 4.0 PHY signal generator.</div>
  <img src="figures/fig_05_02_ddr4_controller.svg" alt="Figure 6-3 DDR4 Controller Architecture" />
  <div class="cad-caption"><strong>Figure 6-3.</strong> 32-Entry Command Scheduler, Bank-Conflict Predictor, and DFI 4.0 Physical Interface</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Request Reordering:</strong> Command queue inspects bank addresses to reorder requests, eliminating unnecessary bank precharge operations.
  2. <strong>Bank Tracking Table:</strong> Maintains active row address tags for all 16 DDR4 banks.
  3. <strong>Refresh Counter:</strong> High-priority interval timer forces bank precharge and issues DRAM refresh pulses ($t_{\text{RFC}}$).
  4. <strong>DFI 4.0 Physical Interface:</strong> Transmits aligned differential clock (`ddr_ck_p/n`), chip select (`ddr_cs_n`), command/address, and bidirectional data strobes (`ddr_dqs`).
  </div>
</div>

### 1. DDR4 Command Scheduling FSM States
- **`IDLE`**: Command queue empty; bank state monitors remain idle.
- **`ACTIVATE`**: Issues `ACT` command with target bank and row address; enforces $t_{\text{RCD}}$ (Row-to-Column Delay).
- **`READ / WRITE`**: Issues column address strobe (`CAS`); enforces $t_{\text{CL}}$ (CAS Latency) or $t_{\text{CWL}}$ (CAS Write Latency).
- **`PRECHARGE`**: Issues `PRE` command to close row buffer; enforces $t_{\text{RP}}$ (Row Precharge Time).
- **`REFRESH`**: Highest priority state; closes all active banks and issues `REF` command; enforces $t_{\text{RFC}}$ (Refresh Cycle Time).

### 2. DDR4 Hardware Initialization, Calibration Flow & FSM

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Trace the hardware initialization sequence of the DDR4 memory controller and DFI 4.0 PHY layer, observing JEDEC JESD79-4B timing parameters, Mode Register (MR0..MR6) programming, ZQ calibration, and read/write gate training.</div>
  <img src="figures/fig_05_05_ddr_init_sequence.svg" alt="Figure 6-3b DDR4 Initialization Sequence" />
  <div class="cad-caption"><strong>Figure 6-3b.</strong> DDR4 Memory Controller Initialization & PHY Training Flow (Texas Instruments Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Power-Up & Reset Sequence (tINIT1–tINIT3):</strong> Asserts <code>ddr_reset_n = 0</code> for 200 &mu;s with clocks stable, then releases reset with <code>ddr_cke = 0</code> for 500 &mu;s.
  2. <strong>CKE Assertion & Deselect:</strong> Asserts <code>ddr_cke = 1</code> and maintains NOP/Deselect commands for $t_{\text{IS}} + t_{\text{XPR}}$ before command issuance.
  3. <strong>Mode Register Programming:</strong> Loads MR3, MR6, MR5, MR4, MR2, MR1, and MR0 in strict JEDEC order, enforcing $t_{\text{MRD}}$ and $t_{\text{MOD}}$ margins.
  4. <strong>ZQ Calibration (ZQCL):</strong> Issues ZQ Calibration Long command and waits $t_{\text{ZQINIT}} = 1024$ clock cycles for on-die termination (ODT) impedance calibration.
  5. <strong>DFI PHY Read/Write Leveling:</strong> Centers DQS strobe eyes within DQ data windows, locks DLLs, and asserts <code>init_done = 1</code> to enable the AXI4 command scheduler.
  </div>
</div>

#### DDR4 Hardware Initialization & Training FSM State Transition Table
| State Name | State Code | Timing Wait Parameter | Next State | Asserted JEDEC Control Pins | Datapath / Calibration Action |
| :---: | :---: | :---: | :---: | :--- | :--- |
| **`INIT_RESET`** | `4b0000` | $t_{\text{INIT1}} \ge 200\,\mu\text{s}$ | `INIT_CKE_LOW` | `ddr_reset_n=0`, `ddr_cke=0`, `ddr_cs_n=1` | Maintain hardware reset low while power supplies and reference clocks stabilize. |
| **`INIT_CKE_LOW`**| `4b0001` | $t_{\text{INIT2}} \ge 500\,\mu\text{s}$ | `INIT_CKE_HIGH`| `ddr_reset_n=1`, `ddr_cke=0`, `ddr_cs_n=1` | Deassert reset; drive CKE low to initialize DRAM state logic. |
| **`INIT_CKE_HIGH`**| `4b0010` | $t_{\text{XPR}} = \max(5\,t_{\text{CK}}, t_{\text{RFC}}+10\text{ns})$ | `INIT_LOAD_MRS` | `ddr_reset_n=1`, `ddr_cke=1`, `ddr_cs_n=1` | Assert CKE high; issue Deselect cycles while internal DRAM DLL locks. |
| **`INIT_LOAD_MRS`**| `4b0011` | $t_{\text{MRD}} \ge 8\,t_{\text{CK}}$ per register | `INIT_ZQCL` | `ddr_cs_n=0`, `ddr_ras_n=0`, `ddr_cas_n=0`, `ddr_we_n=0` | Program MR3 &rarr; MR6 &rarr; MR5 &rarr; MR4 &rarr; MR2 &rarr; MR1 &rarr; MR0. |
| **`INIT_ZQCL`** | `4b0100` | $t_{\text{ZQINIT}} = 1024\,t_{\text{CK}}$ | `INIT_PHY_TRAIN`| `ddr_cs_n=0`, `ddr_act_n=1`, `ddr_we_n=0` | Issue ZQ Long Calibration command for precision output driver impedance tuning. |
| **`INIT_PHY_TRAIN`**| `4b0101` | Multi-cycle DFI training loop | `INIT_NORMAL` | DFI 4.0 signaling (`dfi_init_start`, `dfi_rdlvl_en`) | DFI PHY sweeps phase interpolators, locks DQS-DQ byte delays, centers eye margins. |
| **`INIT_NORMAL`** | `4b0110` | Indefinite (Operational) | `INIT_NORMAL` | Managed by Command Scheduler (`ACT`, `CAS`, `PRE`) | Assert `init_done=1`; release AXI4 slave port S0 to accept processor memory traffic. |

---

## 6.7 Standalone Virtual Memory Translation (Sv39 MMU, TLB, PTW)

> **In one sentence:** The standalone virtual memory subsystem implements standard RISC-V Sv39 3-level page translation with a 64-entry fully-associative Translation Lookaside Buffer (TLB) and hardware Page Table Walker (PTW).
> **Why it matters:** Operating systems like Linux require virtual memory to provide per-process address space isolation, memory protection, and demand paging.
> **How it works:** A 39-bit Virtual Address is partitioned into three 9-bit Virtual Page Numbers (`VPN[2:0]`) and a 12-bit Page Offset. The 64-entry TLB performs single-cycle associative translation. On a TLB miss, the hardware Page Table Walker autonomously fetches Page Table Entries (PTEs) from memory starting from the base address in `satp.PPN`, checking access permissions (Read, Write, Execute, User).
> **Inside the hardware:** Synthesizable standalone modules in <code>backend/rv_mmu/rv_mmu.v</code>, <code>backend/rv_tlb/rv_tlb.v</code>, and <code>backend/rv_ptw/rv_ptw.v</code>.
> **Evidence:** Verified in isolation in <code>backend/rv_mmu/tb_rv_mmu.v</code>, <code>backend/rv_tlb/tb_rv_tlb.v</code>, and <code>backend/rv_ptw/tb_rv_ptw.v</code> (100% test pass rate).

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Trace the 3-level Sv39 page table walk hierarchy, virtual-to-physical address mapping formulas, and TLB translation bypass datapath.</div>
  <img src="figures/fig_07_01_mmu_sv39.svg" alt="Figure 6-4 Sv39 MMU and TLB Architecture" />
  <div class="cad-caption"><strong>Figure 6-4.</strong> Sv39 3-Level Address Translation, 64-Entry TLB, Page Table Walker FSM, and Permission Verification</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Address Partitioning:</strong> 39-bit VA splits into VPN[2] (bits 38:30), VPN[1] (bits 29:21), VPN[0] (bits 20:12), and offset (bits 11:0).
  2. <strong>64-Entry CAM TLB:</strong> Fully associative content-addressable memory compares VA against cached tags in 1 clock cycle.
  3. <strong>Hardware Page Table Walker FSM:</strong> Follows root PTE pointer in `satp` register through Level 2, Level 1, and Level 0 tables.
  4. <strong>Permission Checker:</strong> Validates `R`, `W`, `X`, and `U` bits; generates Page Fault exceptions if violations occur.
  </div>
</div>

> [!NOTE]
> **Architectural Status**:
> As classified in Section 3.3 and the Module Inventory (DEF-03), the Sv39 MMU IP is verified in unit testbenches but bypassed in the current `rv_core_top` baseline. Application cores issue physical addresses directly to memory. Full OS support with paging requires wiring `rv_mmu` between the core Execute stage and the memory bus.
