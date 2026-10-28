# Part V: Memory Hierarchy & Interconnect Subsystems

## 5.1 AXI4 Crossbar Architecture, Arbitration & DECERR Handling

```
+-------------------------------------------------------------------------------------------------------+
| Module: interconnect/axi4_crossbar/axi4_crossbar.v | Subsystem: Central System Switch Fabric          |
| Geometry: 15 Masters x 9 Slaves Non-Blocking       | Address / Data: 40-bit Address, 64-bit Data      |
| Tracking FIFOs: wr_wq, rd_tgt, b_own, r_own        | Verification: tb_axi4_crossbar.v, Z3 SMT-BMC     |
+-------------------------------------------------------------------------------------------------------+
```

The core communications backbone of the TITAN-X SoC is the 15-Master $\times$ 9-Slave non-blocking AXI4 switch fabric implemented in [`interconnect/axi4_crossbar/axi4_crossbar.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/interconnect/axi4_crossbar/axi4_crossbar.v):


<div class="cad-figure">
  <img src="figures/fig_05_01_axi4_crossbar.svg" alt="Figure 5-1: Crossbar Matrix Architecture, 5-Channel Routing Matrix, and Slave Arbitration Topology" />
  <div class="cad-caption"><strong>Figure 5-1.</strong> Crossbar Matrix Architecture, 5-Channel Routing Matrix, and Slave Arbitration Topology</div>
</div>
</div>

### 1. Queue-Based Routing Protocol
The crossbar switch coordinates independent read and write channels using internal FIFO-based tracking queues:
- **Write Tracking (`wr_wq[m]`)**: Pushed during the Address Write (`AW`) handshake. Tracks the target slave ID for each outstanding transaction. Write data (`W`) beats route to the slave at the head of the queue until popped by the `WLAST` handshake.
- **Read Tracking (`rd_tgt/cnt`)**: Tracks outstanding read requests per master, popped when the owned `RLAST` beat is accepted.
- **Response Ownership (`b_own[s]`, `r_own[s]`)**: Tracks which master is awaiting write completion (`B`) or read data (`R`), ensuring deterministic return paths without bus contention.

### 2. Hardware DECERR Responders (Slaves 3 to 8)
In [`top/titan_x_top/titan_x_top.v:177-216`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/top/titan_x_top/titan_x_top.v#L177-L216), unmapped crossbar slave ports (Slaves 3 through 8) are wired to non-blocking hardware error responders:
```verilog
for (s = 3; s < 9; s = s + 1) begin : gen_unused_axis
    assign axs_bresp[s*2 +: 2]   = 2'b11; // DECERR
    assign axs_rdata[s*64 +: 64] = 64'hDEAD_DEAD_DEAD_DEAD;
    assign axs_rresp[s*2 +: 2]   = 2'b11; // DECERR
    assign axs_rlast[s]          = 1'b1;
end
```
Any transaction directed to unallocated addresses completes safely in 1 cycle, asserting the standard AXI decode error status (`2'b11`) and returning poison data `0xDEAD_DEAD_DEAD_DEAD` without hanging the crossbar or stalling other masters.

---

## 5.2 AXI-to-AHB & APB Peripheral Bridge Subsystem

```
+-------------------------------------------------------------------------------------------------------+
| Module: interconnect/axi4_to_ahb/axi4_to_ahb.v     | Subsystem: Interconnect Protocol Bridge          |
| Input: 64-bit AXI4 Slave (Crossbar S1)             | Output: 32-bit AHB-Lite Master to APB Decoder    |
| Clock: clk (100 MHz Synchronous)                   | Verification: tb_axi4_to_ahb.v (100% Pass)       |
+-------------------------------------------------------------------------------------------------------+
```

All on-chip low-speed and communications peripheral registers reside in the Slave 1 memory window (`0x4000_0000`), managed by a two-stage protocol translation bridge:
1. **AXI4-to-AHB Conversion (`axi4_to_ahb.v`)**: Translates 64-bit wide AXI4 transactions into sequential 32-bit pipelined AHB transfers. Buffers burst lengths (`awlen`/`arlen`), generating sequential AHB addresses with single-cycle wait states.
2. **APB Decoder & Bus Muxing**: The top-level AHB-to-APB glue logic maps AHB control strobes directly into standard APB phase signals: `psel = htrans[1]`, `penable = htrans[1]`, `pwrite = hwrite`. Sub-decoders decode `paddr[31:12]` into 17 peripheral select lines.

---

## 5.3 DDR4 Memory Controller (`ddr_ctrl_top`) & Bank Scheduler

```
+-------------------------------------------------------------------------------------------------------+
| Module: memory/ddr_ctrl_top/ddr_ctrl_top.v         | Subsystem: DDR4 SDRAM Memory Controller          |
| Architecture: Bank-Aware Scheduler & DFI 4.0 PHY   | Bandwidth: DDR4-2400 (64-bit Bus, 19.2 GB/s Peak)|
| Scheduler: ddr_scheduler.v (32 Queue Entries)      | Verification: tb_ddr_ctrl_top.v (100% Pass)      |
+-------------------------------------------------------------------------------------------------------+
```


<div class="cad-figure">
  <img src="figures/fig_05_02_ddr4_controller.svg" alt="Figure 5-2: 32-Entry Command Scheduler, Bank-Conflict Predictor, and DFI 4.0 Physical Interface" />
  <div class="cad-caption"><strong>Figure 5-2.</strong> 32-Entry Command Scheduler, Bank-Conflict Predictor, and DFI 4.0 Physical Interface</div>
</div>
</div>

### 1. Controller Architecture & Sub-Modules
- **AXI4 Slave Frontend**: Accepts read and write requests from Crossbar Slave 0 at base address `0x8000_0000`.
- **Command Scheduler (`memory/ddr_scheduler/ddr_scheduler.v`)**: Implements bank-conflict-aware scheduling:
  - Tracks open row states across 4 bank groups and 16 banks.
  - Prioritizes row hits (page-hit read/write) over page-miss activations to minimize row-cycle penalties ($t_{\text{RC}}$).
  - Automatically interleaves auto-refresh commands ($t_{\text{RFC}}$) to maintain DRAM capacitor charge integrity.
- **Physical Interface (`memory/ddr_phy_if/ddr_phy_if.v`)**: Generates differential clock pairs `ddr_ck_p`/`ddr_ck_n` and controls bidirectional strobe (`ddr_dqs`) and data lines (`ddr_dq[63:0]`).

---

## 5.4 Standalone Cache Architecture Disclosure (`rv_icache`, `rv_dcache`, `l2_cache_top`)

```
+-------------------------------------------------------------------------------------------------------+
| Module: common/l2_cache/l2_cache_top.v             | Subsystem: Standalone Shared L2 Unified Cache    |
| Capacity: 2MB 4-Bank Interleaved SRAM              | Protocol: MESI Snoop Filter Coherency Directory  |
| Top-Level Status: Pins Floating in titan_x_top.v   | Verification: Formal Z3 SMT-BMC (20 Cyc Passed)  |
+-------------------------------------------------------------------------------------------------------+
```


<div class="cad-figure">
  <img src="figures/fig_05_03_l2_cache.svg" alt="Figure 5-3: 512KB 4-Way Set-Associative L2 Cache, MESI Coherence Engine, and Line Buffers" />
  <div class="cad-caption"><strong>Figure 5-3.</strong> 512KB 4-Way Set-Associative L2 Cache, MESI Coherence Engine, and Line Buffers</div>
</div>
</div>

> [!IMPORTANT]
> **Engineering Transparency on Cache Integration**:
> While `rv_icache.v` (32KB), `rv_dcache.v` (32KB), and `l2_cache_top.v` (2MB) exist in the repository as fully synthesizable, unit-verified IP blocks, **they are not connected into the monolithic SoC top-level baseline** (`titan_x_top.v`). In `titan_x_top.v:342-344`, `l2_cache_top` is instantiated with only `.clk` and `.rst_n` connected, and crossbar Slave 3 routes to a DECERR responder. The application cores issue memory transactions directly over uncached AXI4 buses. Full architectural integration guidelines are provided in Part VII.
