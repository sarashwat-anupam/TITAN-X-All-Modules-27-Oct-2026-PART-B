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
