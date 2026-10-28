# Part VI: Finite-State Machines and Control Sequencing

## 6.1 Comprehensive FSM Inventory & State Encodings

The SMVDU TITAN-X SoC relies on deterministic, glitch-hardened synchronous finite-state machines to control bus handshakes, cache line allocations, DDR4 command scheduling, peripheral protocols, and security authentication.

```
+---------------------------------------------------------------------------------------------------------+
|                                        TITAN-X RTL FSM INVENTORY                                        |
+---------------------+-------------------+------------+---------------+----------------------------------+
| Module Name         | FSM Name          | State Bits | Encoding Type | Primary Operational Function     |
+---------------------+-------------------+------------+---------------+----------------------------------+
| `rv_fetch`          | Fetch Controller  | 1-bit      | Binary (0..1) | AXI-Lite AR/R transaction flow   |
| `rv_dcache`         | D-Cache Miss/Fill | 3-bit      | Binary (0..5) | Line allocation & write-back     |
| `l2_cache_ctrl`     | L2 Cache Engine   | 3-bit      | Binary (0..6) | 4-way tag lookup & DDR4 refill   |
| `l2_snoop_filter`   | Coherency Filter  | 2-bit      | Binary (0..3) | MESI directory broadcast & snoop |
| `ddr_scheduler`     | Bank Scheduler    | 3-bit      | Binary (0..7) | Precharge, Activate, CAS timing  |
| `apb_bridge`        | Bus Protocol Xlat | 2-bit      | Binary (0..2) | AXI4-Lite to APB4 phase sequence |
| `uart_16550`        | TX/RX Engine      | 3-bit      | Binary (0..4) | Start bit, 8 data bits, stop bit |
| `spi_master`        | Serial SPI Driver | 3-bit      | Binary (0..5) | CS assertion, SCLK toggle, shift |
| `i2c_master`        | Two-Wire Driver   | 4-bit      | Binary (0..9) | Start, address, ACK, data, stop  |
| `secure_boot`       | Root-of-Trust Auth| 3-bit      | Binary (0..4) | Firmware hash check & CPU release|
| `vdma`              | Video Frame Stream| 3-bit      | Binary (0..4) | Triple framebuffer swap & burst  |
+---------------------+-------------------+------------+---------------+----------------------------------+
```

---

## 6.2 Instruction Fetch & Cache Refill State Sequences

### 1. D-Cache Controller FSM (`rv_dcache`)
The L1 Data Cache ([`rv_dcache.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_dcache/rv_dcache.v)) manages 32KB of data across 4 ways, transitioning through the following states:
```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> TAG_CHECK : Core Load/Store Request
    TAG_CHECK --> IDLE : Cache Hit (Read Data / Write Line)
    TAG_CHECK --> WRITE_BACK : Cache Miss & Way is Dirty
    TAG_CHECK --> REFILL_REQ : Cache Miss & Way is Clean
    WRITE_BACK --> REFILL_REQ : Eviction Write Complete
    REFILL_REQ --> REFILL_WAIT : AXI AR Handshake Complete
    REFILL_WAIT --> UPDATE_TAG : 64-byte Line Refill Received
    UPDATE_TAG --> IDLE : Tag Updated & Line Validated
```

- **`IDLE` (000)**: Awaits core memory access request.
- **`TAG_CHECK` (001)**: Parallel comparison of 4 way tags against `addr[39:11]`. If hit, services access in 1 cycle.
- **`WRITE_BACK` (010)**: Writes dirty 64-byte victim line to L2 cache via AXI4 write burst.
- **`REFILL_REQ` (011)**: Issues 64-byte burst read address (`ARADDR`) to L2 crossbar.
- **`REFILL_WAIT` (100)**: Captures 8 successive 64-bit data beats from L2.
- **`UPDATE_TAG` (101)**: Writes new line into data array, writes tag, sets valid bit, and clears dirty bit.

---

## 6.3 L2 Coherency & Snooping FSMs

### 1. L2 Cache Controller FSM (`l2_cache_ctrl`)
Extracted directly from [`memory/l2_cache_ctrl/l2_cache_ctrl.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/memory/l2_cache_ctrl/l2_cache_ctrl.v#L50-L120):
```mermaid
stateDiagram-v2
    [*] --> ST_IDLE : Reset
    ST_IDLE --> ST_TAG_LU : Crossbar Req (s_arvalid || s_awvalid)
    ST_TAG_LU --> ST_HIT : Tag Match & Valid == 1
    ST_TAG_LU --> ST_MISS_FETCH : Tag Mismatch (Cache Miss)
    ST_HIT --> ST_RESP : Read Hit (Extract Data)
    ST_HIT --> ST_WRTHR : Write Hit (Update SRAM Array)
    ST_MISS_FETCH --> ST_FILL : DDR4 Read Data Arrives
    ST_FILL --> ST_RESP : Line Allocated
    ST_WRTHR --> ST_RESP : Write-through to DDR Complete
    ST_RESP --> ST_IDLE : AXI Handshake (RVALID/BVALID Acked)
```

| State Constant | Encoding | Functional Activity |
| :--- | :---: | :--- |
| **`ST_IDLE`** | `3'd0` | Low-power idle state; waits for incoming master transaction strobe. |
| **`ST_TAG_LU`** | `3'd1` | Tag Lookup: Probes 4-way tag directory in single clock cycle. |
| **`ST_HIT`** | `3'd2` | Hit resolution: Directs read data or prepares write byte-enables. |
| **`ST_MISS_FETCH`**| `3'd3` | Miss handling: Issues burst read command to DDR4 scheduler. |
| **`ST_FILL`** | `3'd4` | Refill: Writes returning DDR4 burst into targeted cache set way. |
| **`ST_WRTHR`** | `3'd5` | Write propagation: Enforces writeback/writethrough coherency rules. |
| **`ST_RESP`** | `3'd6` | Response: Asserts `s_rvalid` or `s_bvalid` to crossbar master. |

---

## 6.4 DDR4 SDRAM Command Scheduler 8-Bank State Engines

The DDR4 scheduler ([`ddr_scheduler.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/memory/ddr_scheduler/ddr_scheduler.v#L80-L170)) manages up to 32 logical bank slots across 4 bank groups, tracking the state of each bank using an 8-state hardware sequencer:

```mermaid
stateDiagram-v2
    [*] --> SC_IDLE
    SC_IDLE --> SC_ACT : Request to Closed Bank
    SC_IDLE --> SC_PRE : Request to Open Bank with Row Conflict
    SC_PRE --> SC_TRPW : Assert PRECHARGE Command
    SC_TRPW --> SC_ACT : tRP Timer Expired (Bank Idle)
    SC_ACT --> SC_TRCDW : Assert ACTIVATE Command (Open Row)
    SC_TRCDW --> SC_CAS : tRCD Timer Expired (Row Active)
    SC_CAS --> SC_CASW : Issue READ / WRITE Command
    SC_CASW --> SC_RDWT : tCAS / tCCD Timer Expired
    SC_RDWT --> SC_IDLE : DFI Read Data Valid Handshake Completed
```

### JEDEC Timing Parameters Enforced by Scheduler:
- **$t_{RP}$ (Row Precharge Time)**: Minimum cycles required between Precharge and subsequent Activate.
- **$t_{RCD}$ (RAS-to-CAS Delay)**: Minimum delay from Row Activate to Column Read/Write strobe.
- **$t_{RAS}$ (Row Active Time)**: Minimum time a row must remain open before it can be precharged.
- **$t_{RFC}$ (Refresh Cycle Time)**: All banks held idle while periodic auto-refresh executes.

---

## 6.5 Peripheral & Bridge FSM State Transitions

### 1. AXI4-Lite to APB4 Bridge (`apb_bridge`)
The bridge ([`apb_bridge.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/interconnect/apb_bridge/apb_bridge.v#L35-L65)) translates burst-less AXI transactions to synchronous 2-phase APB transfers:
- **`IDLE` (2'b00)**: Crossbar slave interface ready. Asserts `s_awready` and `s_arready`. Upon valid address, latches `paddr`, `pwdata`, `pwrite`, and transitions to `SETUP`.
- **`SETUP` (2'b01)**: Asserts peripheral select `psel=1` while holding `penable=0`. Configures address bus.
- **`ACCESS` (2'b10)**: Asserts `penable=1`. Waits for peripheral `pready=1`. Upon ready acknowledgment, latches read data `prdata`, completes AXI `bvalid` or `rvalid`, and returns to `IDLE`.
