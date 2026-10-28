# Part IX: Memory, Interconnect, Cache, and Coherency

## 9.1 L1 Harvard Cache Subsystem

The **SMVDU TITAN-X Application Cores** implement a split L1 Harvard memory hierarchy with dedicated 32KB Instruction and 32KB Data Caches per core:

```
+-----------------------------------------------------------------------------------------------+
|                                      L1 CACHE ATTRIBUTES                                      |
+--------------------------+---------------------------------+----------------------------------+
| Feature / Parameter      | L1 Instruction Cache (`rv_icache`)| L1 Data Cache (`rv_dcache`)    |
+--------------------------+---------------------------------+----------------------------------+
| Capacity                 | 32 Kilobytes                    | 32 Kilobytes                     |
| Associativity            | 4-Way Set-Associative           | 4-Way Set-Associative            |
| Cache Line Size          | 64 Bytes (8x 64-bit words)      | 64 Bytes (8x 64-bit words)       |
| Total Sets               | 128 Sets                        | 128 Sets                         |
| Addressing Indexing      | Virtually Indexed, Physically Tagged (VIPT) | Physically Indexed, Physically Tagged (PIPT) |
| Write Policy             | Read-Only                       | Write-Back with Write-Allocate   |
| Replacement Policy       | Pseudo-LRU (Tree PLRU)          | Pseudo-LRU (Tree PLRU)           |
| Reliability / ECC        | SECDED (Single Error Correct, Double Error Detect) Parity / Hamming|
| Interconnect Interface   | AXI4-Lite 64-bit Read Burst     | AXI4 64-bit Read / Write Burst   |
+--------------------------+---------------------------------+----------------------------------+
```

### 1. SECDED Error Correction Code (ECC)
Both L1 caches protect tag arrays and data arrays with Single-Error Correction, Double-Error Detection (SECDED) Hamming codes. Single-bit soft errors are corrected transparently in 1 cycle, asserting an architectural telemetry warning to the security monitor core without interrupting execution. Double-bit errors trigger a non-maskable hardware exception.

---

## 9.2 Shared Unified 2MB L2 Cache Architecture

The second-level memory hierarchy is anchored by the shared 2MB unified L2 cache ([`l2_cache_top.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/memory/l2_cache_top/l2_cache_top.v)):

```mermaid
flowchart TD
    subgraph L2_Subsystem["2MB Shared L2 Unified Cache"]
        Ctrl["L2 Controller FSM<br/>l2_cache_ctrl.v"]
        Tags["Tag Array & Status Bits<br/>l2_tag_array.v"]
        DataArray["4-Bank Interleaved SRAM<br/>l2_data_array.v (2MB)"]
        SnoopDir["MESI Snoop Filter Directory<br/>l2_snoop_filter.v"]
    end

    XBAR_S3["AXI4 Crossbar Slave 3<br/>0x0000_0000"] --> Ctrl
    Ctrl <--> Tags
    Ctrl <--> DataArray
    Ctrl <--> SnoopDir
    Ctrl -->|DDR4 Miss Refill Burst| DDR_Port["AXI4 Master to DDR4"]
    SnoopDir -.->|Coherency Probe / Invalidate| CoreL1["L1 Caches (Cores 0..3)"]
```

### 1. Sub-Module Breakdown
- **[`l2_tag_array.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/memory/l2_tag_array/l2_tag_array.v)**: Stores 4 ways of physical tags, line status (Valid, Dirty), and LRU ranking across 8,192 sets.
- **[`l2_data_array.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/memory/l2_data_array/l2_data_array.v)**: 4-bank interleaved high-density foundry SRAM macro array. Multi-bank interleaving enables concurrent read service while another bank is filling from DDR4.
- **Hit Latency**: 6 clock cycles from crossbar address handshake to read data return.
- **Miss Penalty**: Transmits 64-byte burst read to DDR4 controller; latency determined by DDR4 scheduling (typically 35 - 50 ns).

---

## 9.3 Directory-Based Hardware Snoop Filter & MESI Protocol

Multi-core cache coherence across the four application cores is maintained through the hardware snoop filter ([`l2_snoop_filter.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/memory/l2_snoop_filter/l2_snoop_filter.v)).

### 1. Coherence State Encoding (MESI)
Each tracked cache line in the directory is tagged with one of four MESI states:
- **Modified (M)**: Line is present only in one core's L1 cache; dirty relative to L2.
- **Exclusive (E)**: Line is present only in one core's L1 cache; clean relative to L2.
- **Shared (S)**: Line is present in multiple cores' L1 caches; clean relative to L2.
- **Invalid (I)**: Line is not cached in any L1 cache.

### 2. Snoop Filter Invalidation Protocol
When Core A executes a store to a shared line:
1. Core A's L1 D-Cache broadcasts an Upgrade / Invalidate request to the L2 snoop filter.
2. The snoop filter inspects its 4-bit core sharer bitmask `sharer_mask[3:0]`.
3. It emits targeted invalidate strobes only to cores actively holding the line in their L1 caches (e.g., Cores B and C), avoiding wasteful bus snooping broadcasts to non-sharing cores.
4. Once acknowledged, Core A updates its local copy to **Modified** state.

---

## 9.4 High-Speed Multi-Bank DDR4 Controller & DFI 4.0 Interface

System main memory is managed by the high-throughput DDR4 memory controller ([`ddr_ctrl_top.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/memory/ddr_ctrl_top/ddr_ctrl_top.v)):

```mermaid
flowchart LR
    subgraph DDR4_Controller["DDR4 SDRAM Subsystem (ddr_ctrl_top)"]
        AXI_Slave["64-bit AXI4 Slave<br/>(Crossbar S0)"]
        CmdQueue["Command & Address Queue<br/>Read / Write Buffers"]
        Sched["Bank-Aware Scheduler<br/>ddr_scheduler.v (32 Slots)"]
        PHY_IF["DFI 4.0 PHY Interface<br/>ddr_phy_if.v"]
    end

    subgraph External_DDR4["External 64-bit DDR4 SDRAM (2400 MT/s)"]
        DDR_Pads["ddr_addr, ddr_ba, ddr_bg, ddr_ck_p/n, ddr_dq[63:0], ddr_dqs[7:0]"]
    end

    AXI_Slave --> CmdQueue
    CmdQueue --> Sched
    Sched --> PHY_IF
    PHY_IF <--> DDR_Pads
```

### 1. Bank-Conflict-Aware Scheduler
The command scheduler maintains 32 independent bank tracking state machines (4 Bank Groups x 8 Banks). It dynamically reorders transactions to:
- **Maximize Page Hits**: Prioritizes accesses to currently open rows within an active bank.
- **Interleave Bank Groups**: Alternates commands between Bank Group 0 and Bank Group 1 to avoid $t_{CCD\_L}$ long column-to-column delays.
- **Enforce Timing Invariants**: Strict hardware timers enforce $t_{RCD}$, $t_{RP}$, $t_{RAS}$, and $t_{RFC}$.

---

## 9.5 APB4 Peripheral Subsystem Decoding Matrix

Low-speed and industrial peripheral communications are consolidated onto an internal 32-bit APB4 peripheral crossbar. Transactions routed through the S1 Crossbar slave aperture (`0x4000_0000`) pass through the [`apb_bridge.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/interconnect/apb_bridge/apb_bridge.v) where they are converted into 2-phase APB transfers:

```
Crossbar Master -> [ AXI4 Crossbar S1 (0x4000_0000) ]
                        |
                        v
               [ apb_bridge.v ]
                        |
            +-----------+-----------+ ... (17 Peripheral Slices)
            |                       |
            v                       v
      [ u_uart0 ]             [ u_can0 ]
   (0x4000_0000)           (0x400B_0000)
```

The top-level decoder ([`titan_x_top.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/top/titan_x_top/titan_x_top.v#L388-L438)) drives peripheral select signals (`psel_uart0`, `psel_rtc`, `psel_gem`, etc.) and multiplexes return read data onto the 64-bit crossbar data bus `prdata_mux`.
