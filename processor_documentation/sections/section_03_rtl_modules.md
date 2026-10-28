# Part III: RTL Design and Major Module Explanations

## 3.1 Standardized 9-Part Documentation Architecture

To ensure consistency, technical rigor, and zero ambiguity, every major module in the SMVDU TITAN-X SoC is documented using a standardized 9-part architectural template:
1. **Module Overview & Role**: Functional role within the processor and system context.
2. **Interface Specification**: Comprehensive ANSI Verilog port listing with types, widths, directions, active levels, and electrical descriptions.
3. **Microarchitectural Block Diagram**: Mermaid visual representation of sub-components and datapath flow.
4. **Theory of Operation & Timing**: Operational mechanisms, pipeline progression, and cycle timing.
5. **Internal Architecture & Sub-blocks**: Detailed breakdown of functional elements (ALUs, shifters, queues, CAMs).
6. **Finite-State Machine (FSM) Specifications**: Explicit state names, encodings, transitions, and bubble diagrams.
7. **Corner Cases, Bottlenecks & Timing Hazards**: In-depth analysis of structural hazards, stall conditions, and edge cases.
8. **Configuration Registers & Bitfields**: Memory-mapped or architectural register layouts.
9. **Verification Evidence & Test Traceability**: Links to directed testbenches, formal Z3 proofs, and UVM components.

---

## 3.2 CPU Instruction Fetch Unit (`rv_fetch`)

### 1. Module Overview & Role
[`rv_fetch.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/frontend/rv_fetch/rv_fetch.v) implements Stage 1 (IF) of the in-order 5-stage RV64 core pipeline. It maintains the 64-bit Program Counter (PC), generates sequential instruction addresses, arbitrates branch/trap redirects from the execute and CSR units, and manages single-beat AXI4-Lite transaction handshakes (`AR` and `R` channels) with the L1 instruction cache or BootROM.

### 2. Interface Specification
| Port Name | Direction | Width | Clock / Reset | Active Level | Functional Description |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `clk` | Input | 1 | - | PosEdge | Primary core pipeline clock |
| `rst_n` | Input | 1 | Async | Active-Low | Global asynchronous system reset |
| `stall` | Input | 1 | `clk` | Active-High | Pipeline hazard interlock stall (freezes PC) |
| `flush` | Input | 1 | `clk` | Active-High | Pipeline flush signal (clears in-flight fetch) |
| `branch_taken` | Input | 1 | `clk` | Active-High | Redirect strobe from Execute stage (branches/traps) |
| `branch_target`| Input | 64 | `clk` | Data | 64-bit target PC for branches, jumps, or interrupts |
| `imem_addr` | Output | 64 | `clk` | Data | Memory fetch address (`ARADDR`), aligned to 4 bytes |
| `imem_arvalid`| Output | 1 | `clk` | Active-High | AXI4-Lite read address valid strobe |
| `imem_arready`| Input | 1 | `clk` | Active-High | AXI4-Lite read address ready acknowledge |
| `imem_rdata` | Input | 32 | `clk` | Data | 32-bit fetched RISC-V instruction word |
| `imem_rvalid` | Input | 1 | `clk` | Active-High | AXI4-Lite read data valid handshake |
| `imem_rready` | Output | 1 | `clk` | Active-High | AXI4-Lite read data ready (tied to `1` when ready) |
| `imem_rresp` | Input | 2 | `clk` | Status | AXI bus response (`00`: OKAY, `11`: DECERR) |
| `pc_out` | Output | 64 | `clk` | Data | 64-bit PC accompanying the instruction to Decode |
| `instr_out` | Output | 32 | `clk` | Data | Registered 32-bit instruction word to Decode |
| `valid_out` | Output | 1 | `clk` | Active-High | Valid indicator to Decode stage pipeline registers |

### 3. Microarchitectural Block Diagram
```mermaid
flowchart LR
    subgraph IF_Stage["rv_fetch Pipeline Stage"]
        PCMux["PC Next Mux<br/>(PC+4 vs Target)"]
        PCReg["PC Register<br/>(64-bit)"]
        FSM["Fetch Control FSM<br/>F_REQ / F_WAIT"]
        Align["Address Aligner<br/>PC[1:0] = 00"]
    end
    
    branch_target --> PCMux
    branch_taken --> PCMux
    stall --> PCReg
    PCMux --> PCReg
    PCReg --> Align
    Align --> imem_addr
    FSM --> imem_arvalid
    imem_arready --> FSM
    imem_rvalid --> FSM
    imem_rdata --> instr_out
    PCReg --> pc_out
    FSM --> valid_out
```

### 4. Theory of Operation & Timing
On reset (`rst_n=0`), PC initializes to `RESET_PC` (`0x1000_0000` for BootROM or `0x8000_0000` for DDR4). During normal execution without stalls:
1. `imem_arvalid` asserts, placing `PC` on `imem_addr`.
2. Upon `imem_arready=1`, the transaction enters `F_WAIT`.
3. When `imem_rvalid=1`, `imem_rdata` is sampled into `instr_out`, `pc_out` captures `PC`, and `valid_out` asserts.
4. Concurrently, $PC \leftarrow PC + 4$ unless `branch_taken=1`, which takes strict priority: $PC \leftarrow branch\_target$.

### 5. Finite-State Machine Specification
`rv_fetch` implements a 2-state AXI-Lite fetch controller:
- **`F_REQ` (State 0)**: Asserts `imem_arvalid`. If `imem_arready=1`, transitions to `F_WAIT`. If both `arready` and `rvalid` assert simultaneously (0-wait state memory), captures data and remains in `F_REQ`.
- **`F_WAIT` (State 1)**: Deasserts `imem_arvalid` and waits for `imem_rvalid=1`. Upon data arrival, transitions back to `F_REQ`. If a `flush` arrives while in `F_WAIT`, the returning word is discarded.

### 6. Verification Evidence
- Directed Testbench: [`frontend/rv_fetch/tb_rv_fetch.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/frontend/rv_fetch/tb_rv_fetch.v) (100% Pass).
- Formal Z3 Proof: [`verification/formal/proofs/rv_fetch_formal.smt2`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/verification/formal/proofs/rv_fetch_formal.smt2) (20 Cycles Bounded Model Check proved PC 4-byte alignment and redirect priority).

---

## 3.3 CPU Instruction Decode Unit (`rv_decode`)

### 1. Module Overview & Role
[`rv_decode.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/frontend/rv_decode/rv_decode.v) implements Stage 2 (ID) of the pipeline. It unpacks 32-bit RISC-V instruction fields, reads source operands `rs1_data` and `rs2_data` from the architectural register file, performs immediate sign-extension (I, S, B, U, J types), and generates execution control words.

### 2. Interface Specification
| Port Name | Direction | Width | Functional Role |
| :--- | :---: | :---: | :--- |
| `clk`, `rst_n` | Input | 1 | System clock and active-low asynchronous reset |
| `stall`, `flush` | Input | 1 | Pipeline hazard interlock and redirect clear |
| `pc_in`, `instr_in` | Input | 64, 32 | Program counter and instruction word from Fetch stage |
| `valid_in` | Input | 1 | Instruction valid from Fetch stage |
| `wb_rd`, `wb_data`, `wb_we` | Input | 5, 64, 1 | Architectural writeback feedback bus from WB stage |
| `pc_out` | Output | 64 | Propagated program counter to Execute stage |
| `rs1_data`, `rs2_data` | Output | 64 | Decoded source register values (or internal WB bypass) |
| `imm` | Output | 64 | Fully sign-extended 64-bit immediate operand |
| `rd`, `rs1_addr`, `rs2_addr`| Output | 5 | Architectural register index pointers |
| `funct3`, `funct7`, `opcode`| Output | 3, 7, 7 | Raw instruction opcode and function qualifier bits |
| `alu_op` | Output | 5 | 5-bit encoded ALU operation identifier |
| `mem_read`, `mem_write` | Output | 1 | Memory stage data access enables |
| `reg_write` | Output | 1 | GPR writeback enable for retirement stage |
| `branch`, `jal`, `jalr` | Output | 1 | Control-flow instruction type indicators |
| `is_csr`, `csr_op` | Output | 1, 2 | Privileged Zicsr instruction strobe and operation type |
| `is_ecall`, `is_ebreak`, `is_mret` | Output | 1 | Privileged trap generation and return strobes |
| `valid_out` | Output | 1 | Valid stage indicator to Execute stage |

### 3. Immediate Decoding Logic
`rv_decode` extracts immediates according to standard RISC-V encoding:
- **I-Type**: `imm = {{52{instr[31]}}, instr[31:20]}`
- **S-Type**: `imm = {{52{instr[31]}}, instr[31:25], instr[11:7]}`
- **B-Type**: `imm = {{51{instr[31]}}, instr[31], instr[7], instr[30:25], instr[11:8], 1b0}`
- **U-Type**: `imm = {{32{instr[31]}}, instr[31:12], 12h000}`
- **J-Type**: `imm = {{43{instr[31]}}, instr[31], instr[19:12], instr[20], instr[30:21], 1b0}`

### 4. Verification Evidence
- Directed Testbench: [`frontend/rv_decode/tb_rv_decode.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/frontend/rv_decode/tb_rv_decode.v) (100% Pass across all RV64GC opcode formats).

---

## 3.4 CPU Execution Unit (`rv_execute`)

### 1. Module Overview & Role
[`rv_execute.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_execute/rv_execute.v) is the computational core of the processor (Stage 3, EX). It houses the 64-bit integer ALU, a barrel shifter, a 3-cycle Radix-4 hardware multiplier, a 64-cycle restoring divider, branch comparison logic, atomic memory operation (AMO) pre-processing, and a 3-way operand forwarding multiplexer network.

### 2. Operational Forwarding Matrix
To resolve Read-After-Write (RAW) data hazards without stalling, `rv_execute` integrates operand forwarding multiplexers on both `op_a` and `op_b` datapath inputs:
```
Forwarding Selection Rule:
if (fwd_mem_valid && fwd_mem_rd != 0 && fwd_mem_rd == rs_addr)
    operand = fwd_mem_data;        // EX-to-EX Bypass (1 cycle latency)
else if (fwd_wb_valid && fwd_wb_rd != 0 && fwd_wb_rd == rs_addr)
    operand = fwd_wb_data;         // WB-to-EX Bypass (2 cycle latency)
else
    operand = rs_data;             // Architectural Regfile Read
```

### 3. Multiplier & Divider Handshake
- **Radix-4 Multiplier**: Processes 64x64-bit multiplications (`MUL`, `MULH`, `MULHU`, `MULHSU`, `MULW`) across 3 pipelined clock cycles.
- **Restoring Divider**: Executes 64-bit division (`DIV`, `DIVU`, `REM`, `REMU`, `DIVW`, `REMW`) via iterative restoring subtraction over 64 cycles. While the divider is active, `mul_div_stall` asserts to hold the Fetch and Decode stages.

### 4. Verification Evidence
- Directed Testbench: [`backend/rv_execute/tb_rv_execute.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_execute/tb_rv_execute.v) (100% Pass).
- Integration Verification: [`backend/rv_core_top/tb_rv_core_mext.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_core_top/tb_rv_core_mext.v) (Multiplication and Division compliance pass).

---

## 3.5 Architectural Register File (`rv_regfile`)

### 1. Module Overview & Role
[`rv_regfile.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_regfile/rv_regfile.v) maintains the 32 general-purpose 64-bit integer registers (`x0` - `x31`). It provides two independent read ports (`rd_data1`, `rd_data2`) and one synchronous write port (`wr_data`).

### 2. Invariants & Structural Rules
1. **Zero Register Hardwire**: Register `x0` is physically hardwired to 0. Any write to address `5d0` is ignored.
2. **Transparent Internal Forwarding**: If the write stage commits to an address currently being read on Port 1 or Port 2 during the same cycle (`wr_en && wr_addr == rd_addr`), internal bypass logic forwards `wr_data` immediately to eliminate write-after-read hazards.

### 3. Formal Z3 Proof
- Proved in [`verification/formal/proofs/rv_regfile_formal.smt2`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/verification/formal/proofs/rv_regfile_formal.smt2) across 25 cycles: x0=0 invariant unconditionally holds, write isolation is mathematically guaranteed.

---

## 3.6 Non-Blocking AXI4 Crossbar (`axi4_crossbar`)

### 1. Module Overview & Role
[`axi4_crossbar.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/interconnect/axi4_crossbar/axi4_crossbar.v) provides a non-blocking 15-Master x 9-Slave interconnect matrix.

### 2. Internal Architecture & Arbitration
- **Arbitration Algorithm**: Round-Robin with dynamic Quality-of-Service (QoS) tier weighting.
- **Queue-Based Route Tracking**: Incoming read/write address transfers are enqueued in per-slave transaction FIFOs. When write data bursts arrive, beats are routed to the slave at the head of the queue until `WLAST` handshakes, ensuring zero interleaving of write data packets across masters.
- **DECERR Responder**: Unmapped address access requests are steered to an internal hardware DECERR engine which completes the AXI handshake and returns `RRESP/BRESP = 2b11` (DECERR), preventing fabric hang.

---

## 3.7 Shared L2 Unified Cache (`l2_cache_top`)

### 1. Module Overview & Role
[`l2_cache_top.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/memory/l2_cache_top/l2_cache_top.v) implements a 2MB 4-way set-associative write-back unified cache shared among all four RV64GC cores.

### 2. Sub-Modules & Coherency
- **[`l2_cache_ctrl.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/memory/l2_cache_ctrl/l2_cache_ctrl.v)**: Manages line allocation, tag comparison, hit/miss detection, and DDR4 writeback requests.
- **[`l2_snoop_filter.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/memory/l2_snoop_filter/l2_snoop_filter.v)**: Directory tracking core sharer bitmasks and driving MESI invalidation requests to L1 caches upon foreign writes. Formally verified under Z3 (`l2_snoop_filter_formal.smt2`).
- **[`l2_data_array.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/memory/l2_data_array/l2_data_array.v)**: 4-bank interleaved SRAM macro array storing 64-byte lines.

---

## 3.8 DDR4 SDRAM Controller (`ddr_ctrl_top`)

### 1. Module Overview & Role
[`ddr_ctrl_top.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/memory/ddr_ctrl_top/ddr_ctrl_top.v) translates high-level AXI4 64-byte burst read/write transactions into JEDEC-compliant DDR4 SDRAM command sequences (`ACT`, `PRE`, `RD`, `WR`).

### 2. Command Scheduling & Timing
- **[`ddr_scheduler.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/memory/ddr_scheduler/ddr_scheduler.v)**: Maintains independent bank state machines tracking open rows, enforcing strict JEDEC AC parameters (tRCD, tRP, tRAS, tRRD, tRFC).
- **[`ddr_phy_if.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/memory/ddr_phy_if/ddr_phy_if.v)**: Manages DFI 4.0 physical signal timing, DQS strobe generation, and DDR 64-bit bidirectional data routing.
