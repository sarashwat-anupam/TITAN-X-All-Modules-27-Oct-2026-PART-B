# SMVDU TITAN-X Technical Handbook — Complete 40-Diagram Classification & Provenance Register

**Audit Date:** October 30, 2026  
**Auditor:** Roo Code Engineering Team (Architect & Ask Personas)  
**Taxonomy Standard:** 6-Class Diagram Taxonomy & 3-Tier Timing Provenance (Simulation-derived, RTL-derived, Conceptual)  

---

## 1. Diagram Taxonomy Classes

1. **Class 1: Structural Architecture**: Physical and logical partitioning of subsystems, bus matrices, clock/reset distribution, pinouts, and memory aperture decoders.
2. **Class 2: Functional Block Diagram**: High-level block decomposition of functional modules showing register interfaces, sub-blocks, and external bus ports.
3. **Class 3: Datapath / Signal-Flow Diagram**: Cycle-by-cycle operational datapaths showing operand multiplexing, ALU/shifter execution, forwarding networks, and pipeline stage registers.
4. **Class 4: FSM / State-Transition Diagram**: Finite state machine state transition graphs with formal states, conditions, transitions, and Moore/Mealy output actions.
5. **Class 5: Timing / Waveform Diagram**: Clock-aligned signal traces depicting protocol handshakes, bus transactions, pipeline occupancy, stalls, and hazard flushes.
6. **Class 6: Verification / Testbench / Evidence Diagram**: Design verification hierarchies, UVM testbench architectures, SMT formal proof flows, and simulation telemetry benchmarks.

---

## 2. Complete 40-Diagram Classification & Validation Register

| Figure ID | Chapter | Diagram Title | Filename | Primary Class | Provenance | Current Internal Title | Required Internal Title Synchronization | Validation Status |
| :---: | :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Figure 1-1** | 2 | Physical Address Map & Aperture Boundaries | `fig_01_01_address_map.svg` | Class 1 | RTL-derived | `Figure 1-1` | `Figure 1-1` (Match) | **VERIFIED** |
| **Figure 2-1** | 3 | Monolithic SoC Top-Level Architecture | `fig_02_01_top_level_soc.svg` | Class 1 | RTL-derived | `Figure 2-1` | `Figure 2-1` (Match) | **REQUIRES_CORRECTION** (Delineate direct crossbar-to-DDR4 vs L2 standalone) |
| **Figure 2-2** | 3 | Multi-Core Processing Cluster & Interconnect | `fig_02_02_core_cluster.svg` | Class 1 | RTL-derived | `Figure 2-2` | `Figure 2-2` (Match) | **REQUIRES_CORRECTION** (Show direct crossbar coupling; L1/L2 standalone) |
| **Figure 2-3** | 3 | Verilog Module Instantiation Hierarchy | `fig_02_03_rtl_hierarchy.svg` | Class 1 | RTL-derived | `Figure 2-3` | `Figure 2-3` (Match) | **VERIFIED** |
| **Figure 2-4** | 3 | Clock & Reset Domain Distribution Tree | `fig_02_04_reset_domains.svg` | Class 1 | RTL-derived | `Figure 2-4` | `Figure 2-4` (Match) | **VERIFIED** |
| **Figure 4-0** | 4 | CPU Core Functional Block Diagram | `fig_03_07_cpu_functional_block.svg` | Class 2 | RTL-derived | `Figure 3-7` | Synchronize to **`Figure 4-0`** | **REQUIRES_CORRECTION** (Demarcate active 5-stage spine vs standalone Caches/MMU/FPU) |
| **Figure 4-1** | 4 | Instruction Fetch Pipeline & AR Channel | `fig_03_02_fetch_pipeline.svg` | Class 3 | RTL-derived | `Figure 3-2` | Synchronize to **`Figure 4-1`** | **VERIFIED** |
| **Figure 4-2** | 4 | Instruction Decode & Register File Datapath | `fig_03_03_decode_regfile.svg` | Class 3 | RTL-derived | `Figure 3-3` | Synchronize to **`Figure 4-2`** | **VERIFIED** |
| **Figure 4-2b**| 4 | Instruction Decoding & Control Word Flow | `fig_03_08_instruction_flow.svg` | Class 3 | RTL-derived | `Figure 3-8` | Synchronize to **`Figure 4-2b`** | **VERIFIED** |
| **Figure 4-3** | 4 | Integer ALU Execution Datapath | `fig_03_04_alu_datapath.svg` | Class 3 | RTL-derived | `Figure 3-4` | Synchronize to **`Figure 4-3`** | **VERIFIED** |
| **Figure 4-4** | 4 | Load/Store Unit Execution State Machine | `fig_03_09_load_store_fsm.svg` | Class 4 | RTL-derived | `Figure 3-9` | Synchronize to **`Figure 4-4`** | **VERIFIED** |
| **Figure 5-1** | 5 | Five-Stage In-Order Pipeline Organization | `fig_03_01_pipeline_5stage.svg` | Class 3 | RTL-derived | `Figure 3-1` | Synchronize to **`Figure 5-1`** | **VERIFIED** |
| **Figure 5-1b**| 5 | Five-Stage Pipeline Stall/Flush Timing | `fig_03_10_pipeline_timing.svg` | Class 5 | RTL-derived | `Figure 3-10`| Synchronize to **`Figure 5-1b`** | **VERIFIED** |
| **Figure 5-2** | 5 | Radix-4 Multiplier & 64-Cycle Divider | `fig_03_05_mult_div_datapath.svg` | Class 3 | RTL-derived | `Figure 3-5` | Synchronize to **`Figure 5-2`** | **VERIFIED** |
| **Figure 5-2b**| 5 | 64-Cycle Restoring Divider State Machine | `fig_03_11_divider_fsm.svg` | Class 4 | RTL-derived | `Figure 3-11`| Synchronize to **`Figure 5-2b`** | **VERIFIED** |
| **Figure 5-3** | 5 | Three-Level Forwarding & Hazard Interlock | `fig_03_06_forwarding_hazard.svg` | Class 3 | RTL-derived | `Figure 3-6` | Synchronize to **`Figure 5-3`** | **VERIFIED** |
| **Figure 5-5** | 5 | Multi-Hart Concurrent Execution Timeline | `fig_03_12_instruction_timeline.svg`| Class 5 | Simulation-derived | `Figure 3-12`| Synchronize to **`Figure 5-5`** | **VERIFIED** (`tb_titan_x_performance.v`) |
| **Figure 6-1** | 6 | 15M x 9S Non-Blocking AXI4 Crossbar Matrix | `fig_05_01_axi4_crossbar.svg` | Class 1 | RTL-derived | `Figure 5-1` | Synchronize to **`Figure 6-1`** | **VERIFIED** |
| **Figure 6-1b**| 6 | AXI4 5-Channel Handshake & Burst Timing | `fig_05_04_axi_handshake_timing.svg` | Class 5 | RTL-derived | `Figure 5-4` | Synchronize to **`Figure 6-1b`** | **VERIFIED** |
| **Figure 6-1c**| 6 | Interconnect Bipartite Dependency Graph | `fig_05_06_dependency_graph.svg` | Class 1 | RTL-derived | `Figure 5-6` | Synchronize to **`Figure 6-1c`** | **VERIFIED** |
| **Figure 6-2** | 6 | Shared 512KB L2 Cache Architecture | `fig_05_03_l2_cache.svg` | Class 2 | RTL-derived | `Figure 5-3` | Synchronize to **`Figure 6-2`** | **REQUIRES_CORRECTION** (Qualify as Standalone IP; bypassed at top) |
| **Figure 6-2b**| 6 | MESI Cache Coherence Protocol FSM | `fig_05_07_mesi_fsm.svg` | Class 4 | RTL-derived | `Figure 5-7` | Synchronize to **`Figure 6-2b`** | **VERIFIED** |
| **Figure 6-3** | 6 | DDR4 Controller & DFI 4.0 Interface | `fig_05_02_ddr4_controller.svg` | Class 2 | RTL-derived | `Figure 5-2` | Synchronize to **`Figure 6-3`** | **VERIFIED** |
| **Figure 6-3b**| 6 | DDR4 JEDEC Init & Calibration Sequence | `fig_05_05_ddr_init_sequence.svg` | Class 4 | RTL-derived | `Figure 5-5` | Synchronize to **`Figure 6-3b`** | **VERIFIED** |
| **Figure 6-4** | 6 | Sv39 Virtual Memory MMU / TLB / PTW | `fig_07_01_mmu_sv39.svg` | Class 2 | RTL-derived | `Figure 7-1` | Synchronize to **`Figure 6-4`** | **REQUIRES_CORRECTION** (Qualify as Standalone IP; bypassed at top) |
| **Figure 7-1** | 7 | Power-On Reset Synchronization | `fig_04_03_cold_boot_reset.svg` | Class 1 | RTL-derived | `Figure 4-3` | Synchronize to **`Figure 7-1`** | **VERIFIED** |
| **Figure 7-1b**| 7 | Autonomous Hardware Boot Controller FSM | `fig_04_04_boot_fsm.svg` | Class 4 | RTL-derived | `Figure 4-4` | Synchronize to **`Figure 7-1b`** | **VERIFIED** |
| **Figure 7-2** | 7 | PLIC 186-Source Interrupt Gateway | `fig_04_01_plic_architecture.svg` | Class 2 | RTL-derived | `Figure 4-1` | Synchronize to **`Figure 7-2`** | **VERIFIED** |
| **Figure 7-3** | 7 | RTC 32.768 kHz to 100 MHz CDC Synchronizer | `fig_04_02_rtc_cdc.svg` | Class 2 | RTL-derived | `Figure 4-2` | Synchronize to **`Figure 7-3`** | **VERIFIED** |
| **Figure 7-3b**| 7 | RTC CDC 1-Bit Toggle Waveform & MTBF | `fig_04_05_rtc_cdc_timing.svg` | Class 5 | Simulation-derived | `Figure 4-5` | Synchronize to **`Figure 7-3b`** | **VERIFIED** (`tb_rtc.v`) |
| **Figure 8-1b**| 8 | Industrial 16550 UART Functional Diagram | `fig_06_03_uart_functional.svg` | Class 2 | RTL-derived | `Figure 6-3` | Synchronize to **`Figure 8-1b`** | **VERIFIED** |
| **Figure 8-1c**| 8 | Scatter-Gather DMA Controller FSM | `fig_06_04_dma_fsm.svg` | Class 4 | RTL-derived | `Figure 6-4` | Synchronize to **`Figure 8-1c`** | **VERIFIED** (Qualify with GEM DMA) |
| **Figure 8-1** | 8 | High-Definition Video Pipeline Architecture | `fig_06_02_video_pipeline.svg` | Class 2 | RTL-derived | `Figure 6-2` | Synchronize to **`Figure 8-1`** | **VERIFIED** |
| **Figure 8-2** | 8 | Hardware Security Enclave Architecture | `fig_06_01_security_enclave.svg` | Class 2 | RTL-derived | `Figure 6-1` | Synchronize to **`Figure 8-2`** | **VERIFIED** |
| **Figure 8-2b**| 8 | Hardware AES-256 14-Round Encryption FSM | `fig_06_05_aes_fsm.svg` | Class 4 | RTL-derived | `Figure 6-5` | Synchronize to **`Figure 8-2b`** | **VERIFIED** |
| **Figure 9-1** | 9 | Multi-Tiered Verification Lifecycle | `fig_08_01_dv_methodology.svg` | Class 6 | Conceptual | `Figure 8-1` | Synchronize to **`Figure 9-1`** | **VERIFIED** |
| **Figure 9-1b**| 9 | UVM Layered Testbench Architecture | `fig_08_03_uvm_arch.svg` | Class 6 | RTL-derived | `Figure 8-3` | Synchronize to **`Figure 9-1b`** | **VERIFIED** |
| **Figure 9-2** | 9 | Multi-Core Boot Timing & Benchmarks | `fig_08_02_boot_benchmark.svg` | Class 5 | Simulation-derived | `Figure 8-2` | Synchronize to **`Figure 9-2`** | **VERIFIED** (`tb_titan_x_performance.v`) |
| **Figure 9-2b**| 9 | Multi-Core Boot Waveform Telemetry | `fig_08_04_boot_waveform.svg` | Class 5 | Simulation-derived | `Figure 8-4` | Synchronize to **`Figure 9-2b`** | **VERIFIED** (GTKWave VCD dump) |
| **Figure 9-3** | 9 | Multi-Core Boot Waveform Telemetry Ref | `fig_08_02_boot_waveform.svg` | Class 5 | Simulation-derived | `Figure 8-2` | Synchronize to **`Figure 9-3`** | **VERIFIED** |

---

## 3. Timing Diagram Provenance & Verification Conditions

### 1. Simulation-Derived Figures (Actual VCD / Simulation Telemetry)
- **Figure 5-5 (`fig_03_12_instruction_timeline.svg`)**:
  - Testbench: `verification/performance/tb_titan_x_performance.v`.
  - Clock: 100 MHz system clock (`sys_clk_100m`).
  - Conditions: Cold power-on reset assertion for 10 cycles, BootROM execution from `0x1000_0000`, Hart 0 issuing burst reads to DDR4 (`0x8000_0000`), Harts 1..4 parked until release.
- **Figure 7-3b (`fig_04_05_rtc_cdc_timing.svg`)**:
  - Testbench: `peripherals/rtc/tb_rtc.v`.
  - Clocks: Asynchronous 32.768 kHz oscillator (`rtc_clk`) crossing into 100 MHz system clock (`clk`).
  - Conditions: 2-stage flip-flop synchronizer sampling 1-bit toggle; metastability filter delay = 2 clock cycles; pulse recovery pulse width = 10 ns (1 system clock period).
- **Figure 9-2 (`fig_08_02_boot_benchmark.svg`) & Figure 9-2b (`fig_08_04_boot_waveform.svg`)**:
  - Testbench: `verification/performance/tb_titan_x_performance.v` and `top/titan_x_top/tb_fresh_titan_x_top.v`.
  - Clocks: 100 MHz system clock, asynchronous DDR4 physical interface.
  - Telemetry: Cycle-accurate bus grant assertion, memory read latency = 18 cycles to DDR4 response, Hart 0 UART boot banner transmission.

### 2. RTL-Derived Figures (Reconstructed from Verified RTL Source)
- **Figure 5-1b (`fig_03_10_pipeline_timing.svg`)**:
  - Module: `backend/rv_core_top/rv_core_top.v:300-305`.
  - Handshake Rules:
    - Instruction Fetch: Valid asserted on `imem_arvalid`, completed on `imem_arready`.
    - Data Access: Single-beat load/store. Load latency = 2 cycles.
    - Forwarding: EX/MEM bypass active on cycle $N+1$; MEM/WB bypass active on cycle $N+2$.
    - Load-Use Hazard: 1-cycle stall asserted via `mem_stall`, freezing Fetch and Decode stages.
    - Branch Misprediction: 2-cycle flush penalty, asserting `flush_de_1` and `flush_de_4` to purge IF/ID and ID/EX registers.
- **Figure 6-1b (`fig_05_04_axi_handshake_timing.svg`)**:
  - Module: `interconnect/axi4_crossbar/axi4_crossbar.v`.
  - Protocol: AMBA AXI4.
  - Invariants: Address handshake (`AWVALID` & `AWREADY`, `ARVALID` & `ARREADY`) must precede or coincide with data channel handshakes; `BVALID` asserted only after `WLAST` & `WREADY`.
