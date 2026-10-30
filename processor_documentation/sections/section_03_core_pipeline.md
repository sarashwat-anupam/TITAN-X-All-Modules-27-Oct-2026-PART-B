# Chapter 4: RTL Design & Submodule Breakdown

## 4.0 CPU Core Microarchitectural Overview (`rv_core_top`)

> **In one sentence:** The `rv_core_top` module implements a 64-bit in-order 5-stage RISC-V application core featuring complete RV64IM+Zicsr execution, 3-level operand forwarding, synchronous trap handling, and independent AXI4-Lite instruction and data interfaces.
> **Why it matters:** Understanding the monolithic core datapath and inter-stage signal flow is essential before inspecting the internal logic of individual fetch, decode, execute, memory, and writeback submodules.
> **How it works:** Instructions are fetched from memory via the read-only `imem` AXI4-Lite port, decoded in parallel with register file access, executed across unified integer and multi-cycle arithmetic units, and written back to register storage while memory operations interface through `dmem`.
> **Inside the hardware:** Synthesizable top-level wrapper in `backend/rv_core_top/rv_core_top.v` instantiating 10 subordinate pipeline modules.
> **Evidence:** Verified in `backend/rv_core_top/tb_fresh_rv_core_top.v` (100% pass) and synthesized into 79,755 standard cells in Yosys.

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Trace the end-to-end structural composition of the TITAN-X 64-bit CPU core, observing the physical partitioning of the five pipeline stages, dual AXI4-Lite master ports (imem and dmem), CSR coprocessor, forwarding paths, and hazard stall/flush controller.</div>
  <img src="figures/fig_03_07_cpu_functional_block.svg" alt="Figure 4-0 CPU Core Functional Block Diagram" />
  <div class="cad-caption"><strong>Figure 4-0.</strong> SMVDU TITAN-X CPU Core Functional Block Diagram (Texas Instruments Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Five Primary Stages:</strong> Color-coded functional boxes delineate Fetch (IF), Decode (ID), Execute (EX), Memory (MEM), and Writeback (WB).
  2. <strong>Dual AXI4-Lite Interfaces:</strong> Upper-left port drives <code>imem</code> instruction requests; bottom-right port drives <code>dmem</code> load/store transactions.
  3. <strong>Forwarding Feedback Loop:</strong> Blue data buses route backwards from EX, MEM, and WB stages to the ALU operand input multiplexers.
  4. <strong>Hazard Interlocks:</strong> Slate control lines distribute <code>stall</code> and <code>flush</code> strobes from the hazard detection unit to inter-stage registers.
  </div>
</div>

---

## 4.1 Instruction Fetch Unit (`rv_fetch`) & AXI4-AR Interface

> **In one sentence:** The instruction fetch unit maintains the architectural Program Counter (PC), calculates sequential and branch target addresses, and manages the AXI4 read-address handshake to stream 32-bit instructions into the core.
> **Why it matters:** The fetch unit dictates the raw instruction throughput of the processor; any bubble, unaligned access penalty, or mispredicted redirect directly degrades instructions-per-cycle (IPC).
> **How it works:** Under normal execution, the fetch unit increments the PC by 4 bytes each cycle. When a branch or exception redirect arrives from the Execute or CSR units, the PC multiplexer overrides the incrementer. The PC is aligned to a 4-byte boundary and presented to the AXI4 read address channel (`imem_araddr`). When the memory subsystem asserts `imem_arready`, the address phase completes. Arriving instruction words (`imem_rdata`) are latched into the IF/ID inter-stage pipeline register.
> **Inside the hardware:** Synthesizable module in <code>frontend/rv_fetch/rv_fetch.v</code>. Configured with a 64-bit architectural PC register, 40-bit physical bus interface, and synchronous active-low reset.
> **Evidence:** Unit-verified in <code>frontend/rv_fetch/tb_rv_fetch.v</code> (100% test pass rate) and formally proven free of deadlocks via Z3 SMT-BMC across 20 cycles.

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Trace the Program Counter (PC) generation datapath, branch redirection priority multiplexer, and the cycle-by-cycle AXI4 read address (AR) channel handshake protocol.</div>
  <img src="figures/fig_03_02_fetch_pipeline.svg" alt="Figure 4-1 Instruction Fetch Pipeline" />
  <div class="cad-caption"><strong>Figure 4-1.</strong> Instruction Fetch Pipeline, PC Redirection Matrix, and AXI4-AR Channel Interface (Texas Instruments Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>PC Redirection Multiplexer:</strong> High-priority branch/trap redirection targets override the sequential PC+4 adder.
  2. <strong>Address Alignment Truncation:</strong> The lower 2 bits of the PC are clamped to <code>2b00</code> before driving the 40-bit physical memory bus.
  3. <strong>AXI4-AR Handshake:</strong> Valid instruction requests assert <code>imem_arvalid</code> until acknowledged by <code>imem_arready</code>.
  4. <strong>IF/ID Pipeline Register:</strong> Captures the returning 32-bit instruction word and associated PC for downstream decoding.
  </div>
</div>

### 1. Interface Signal Directory (`rv_fetch.v`)
| Signal Name | Direction | Width | Domain | Verification Tag | Functional Description |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `clk` | Input | 1 | `clk` | `[RTL-confirmed]` | Primary core system clock (100 MHz nominal) |
| `rst_n` | Input | 1 | `clk` | `[RTL-confirmed]` | Active-low synchronous system reset |
| `stall` | Input | 1 | `clk` | `[RTL-confirmed]` | Pipeline stall request; freezes PC register and suppresses fetch |
| `flush` | Input | 1 | `clk` | `[RTL-confirmed]` | Pipeline flush request; clears instruction latch to NOP |
| `branch_taken` | Input | 1 | `clk` | `[RTL-confirmed]` | Control transfer strobe asserted by branch, jump, or trap logic |
| `branch_target` | Input | 64 | `clk` | `[RTL-confirmed]` | Target address vector from Execute stage or CSR trap vector base |
| `imem_araddr` | Output | 40 | `clk` | `[RTL-confirmed]` | Physical instruction fetch address presented to crossbar |
| `imem_arvalid` | Output | 1 | `clk` | `[RTL-confirmed]` | AXI4 read address valid strobe |
| `imem_arready` | Input | 1 | `clk` | `[RTL-confirmed]` | AXI4 read address ready acknowledgement from crossbar |
| `imem_rdata` | Input | 64 | `clk` | `[RTL-confirmed]` | AXI4 incoming 64-bit instruction data word |
| `imem_rvalid` | Input | 1 | `clk` | `[RTL-confirmed]` | AXI4 instruction read data valid strobe |
| `instr_out` | Output | 32 | `clk` | `[RTL-confirmed]` | Latched 32-bit RISC-V instruction word delivered to Decode stage |
| `pc_out` | Output | 64 | `clk` | `[RTL-confirmed]` | Architectural PC associated with `instr_out` |
| `valid_out` | Output | 1 | `clk` | `[RTL-confirmed]` | Valid instruction strobe enabling the Decode stage |

### 2. Microarchitectural Operation & Address Alignment
The Program Counter updates synchronously on each rising edge of `clk` according to the following strict priority logic:
$$\text{PC}_{\text{next}} = \begin{cases} \text{branch\_target} & \text{if } \text{branch\_taken} = 1 \\ \text{PC} & \text{if } \text{stall} = 1 \\ \text{PC} + 4 & \text{otherwise} \end{cases} \quad (\text{Eq. 4.1})$$

Because the TITAN-X application core implements RV64IM without the compressed instruction extension (`C`), all instructions are strictly 32-bit wide and must reside on 4-byte aligned boundaries. Hardware enforces alignment by truncating bits `[1:0]`:
$$\text{imem\_araddr} = \{\text{PC}[39:2], 2\text{b}00\} \quad (\text{Eq. 4.2})$$

---

## 4.2 Instruction Decode Unit (`rv_decode`) & Immediate Extractor

> **In one sentence:** The instruction decode unit translates 32-bit RISC-V instruction bitfields into control vectors, extracts sign-extended immediate constants, and initiates register operand reads.
> **Why it matters:** Fast, single-cycle decoding is necessary to maintain pipeline flow without inserting extra stages that would increase branch misprediction penalties.
> **How it works:** Combinational logic partitions the incoming 32-bit word into `opcode` (bits 6:0), `rd` (bits 11:7), `funct3` (bits 14:12), `rs1` (bits 19:15), `rs2` (bits 24:20), and `funct7` (bits 31:25). Dedicated parallel extractors reconstruct signed immediate values according to instruction format rules.
> **Inside the hardware:** Synthesizable module in <code>frontend/rv_decode/rv_decode.v</code>. Pure combinational decode block feeding the ID/EX inter-stage pipeline register.
> **Evidence:** Verified in <code>frontend/rv_decode/tb_rv_decode.v</code> covering 100% of RV64IM base, immediate, load, store, branch, and CSR opcodes. Formally validated with Z3 BMC across 25 cycles.

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Understand the parallel extraction of register addresses, immediate constants across all six RISC-V instruction formats, and control signal generation.</div>
  <img src="figures/fig_03_03_decode_regfile.svg" alt="Figure 4-2 Instruction Decode and Register File" />
  <div class="cad-caption"><strong>Figure 4-2.</strong> Instruction Decode, Dual-Bank Integer Register File, and Immediate Extraction Architecture</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Bitfield Splitting:</strong> Shows how the 32-bit instruction word is unpacked into register specifiers and opcode fields.
  2. <strong>Immediate Formatting:</strong> Highlights sign-extension multiplexers assembling I, S, B, U, and J immediate formats.
  3. <strong>Dual Read Ports:</strong> Tracks `rs1_addr` and `rs2_addr` routing into the 32x64-bit general-purpose register file.
  4. <strong>Internal Bypass:</strong> Illustrates zero-bubble data bypassing from write port to read port during address collision.
  </div>
</div>

### 1. Immediate Value Construction Matrix
| Format Type | Instruction Examples | Hardware Bitfield Concatenation Formula | Output Width |
| :---: | :--- | :--- | :---: |
| **I-Type** | `ADDI`, `SLTI`, `ANDI`, `LD`, `JALR` | `imm[63:0] = {{52{instr[31]}}, instr[31:20]}` | 64 bits |
| **S-Type** | `SB`, `SH`, `SW`, `SD` | `imm[63:0] = {{52{instr[31]}}, instr[31:25], instr[11:7]}` | 64 bits |
| **B-Type** | `BEQ`, `BNE`, `BLT`, `BGE`, `BLTU`, `BGEU` | `imm[63:0] = {{51{instr[31]}}, instr[31], instr[7], instr[30:25], instr[11:8], 1b0}` | 64 bits |
| **U-Type** | `LUI`, `AUIPC` | `imm[63:0] = {{32{instr[31]}}, instr[31:12], 12b0}` | 64 bits |
| **J-Type** | `JAL` | `imm[63:0] = {{43{instr[31]}}, instr[31], instr[19:12], instr[20], instr[30:21], 1b0}` | 64 bits |
| **CSR-Type** | `CSRRWI`, `CSRRSI`, `CSRRCI` | `imm[63:0] = {59b0, instr[19:15]}` (Zero-extended `uimm[4:0]`) | 64 bits |

### 2. Instruction Flow & Subsystem Routing Decision Tree

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Follow the hardware decoding decision tree that parses incoming 32-bit instructions, evaluates opcodes and funct3/funct7 qualifiers, and routes execution to the integer ALU, branch comparator, load/store unit, CSR unit, or M-extension coprocessor.</div>
  <img src="figures/fig_03_08_instruction_flow.svg" alt="Figure 4-2b Instruction Flow and Decision Tree" />
  <div class="cad-caption"><strong>Figure 4-2b.</strong> Instruction Flow and Subsystem Routing Decision Tree (Texas Instruments Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Root Instruction Word:</strong> 32-bit instruction enters from the IF/ID pipeline register.
  2. <strong>Opcode Branching:</strong> Primary decoder evaluates bits <code>[6:0]</code> to classify instructions into branch/jump, load/store, ALU arithmetic, M-extension, or system/CSR operations.
  3. <strong>Funct3/Funct7 Disambiguation:</strong> Secondary decoding stages resolve specific arithmetic operations (e.g., ADD vs SUB vs MUL vs DIV) and memory widths (Byte, Halfword, Word, Doubleword).
  4. <strong>Execution Unit Steering:</strong> Directs control strobes and operands to the corresponding functional units in the Execute and Memory stages.
  </div>
</div>

---

## 4.3 Integer Register File (`rv_regfile`) Dual-Bank Organization

> **In one sentence:** The integer register file provides 31 general-purpose 64-bit storage registers with two asynchronous read ports, one synchronous write port, and internal write-to-read forwarding.
> **Why it matters:** The register file sits at the structural center of the datapath; multi-port read access allows two source operands to be supplied in the same cycle without stalls.
> **How it works:** Reads are purely combinational: asserting `rs1_addr` or `rs2_addr` drives operand data onto `rs1_data` and `rs2_data` within the same clock period. Writes occur synchronously on the rising edge of `clk` when `wb_we` is asserted. Register `x0` is hardwired to zero; writes to `x0` are discarded.
> **Inside the hardware:** Synthesizable module in <code>backend/rv_regfile/rv_regfile.v</code>. Contains a 32&times;64-bit flip-flop array with internal combinational bypass multiplexers.
> **Evidence:** Verified in <code>backend/rv_regfile/tb_rv_regfile.v</code> (100% test pass rate) and formally proven in Z3 SMT2 verifying `x0` remains zero under all sequences of operations.

### 1. Architectural Register Specifications
- **Register Count**: 32 architectural registers ($x0$ to $x31$), each 64 bits wide.
- **Port Geometry**: 2 asynchronous combinational read ports (`rs1_addr`, `rs2_addr`) and 1 clocked synchronous write port (`wb_rd`, `wb_data`, `wb_we`).
- **Hardwired Zero**: Register $x0$ continuously outputs `64h0000_0000_0000_0000`. Writes targeted at $x0$ are suppressed by gating write enable logic: `we_internal = wb_we && (wb_rd != 5d0)`.
- **Internal Forwarding Bypass**: To eliminate read-after-write hazards occurring within the register file itself when the writeback stage writes to the same register currently read by decode, internal bypass comparators forward write data directly to read outputs:
  $$\text{rs1\_data} = \begin{cases} 64\text{h}0 & \text{if } \text{rs1\_addr} = 0 \\ \text{wb\_data} & \text{if } \text{wb\_we} \land (\text{wb\_rd} = \text{rs1\_addr}) \\ \text{regs}[\text{rs1\_addr}] & \text{otherwise} \end{cases} \quad (\text{Eq. 4.3})$$

---

## 4.4 Execution Unit (`rv_execute`) & 64-bit ALU

> **In one sentence:** The execution unit performs 64-bit arithmetic, logic, and shift operations, evaluates branch conditions, and coordinates multi-cycle multiply and divide operations.
> **Why it matters:** Arithmetic execution constitutes the primary functional payload of non-memory instructions and calculates memory addresses for loads and stores.
> **How it works:** The 64-bit unified ALU receives forward-selected operands A and B. It computes addition, subtraction, bitwise Boolean logic, set-less-than comparisons, and barrel shifts. For 32-bit word operations (`*W`), the lower 32 bits are computed and bit 31 is sign-extended across the upper 32 bits.
> **Inside the hardware:** Synthesizable module in <code>backend/rv_execute/rv_execute.v</code> and subordinate <code>backend/rv_alu/rv_alu.v</code>.
> **Evidence:** Verified in <code>backend/rv_execute/tb_rv_execute.v</code> and <code>backend/rv_alu/tb_rv_alu.v</code> with 100% coverage across all signed and unsigned edge cases.

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Inspect the internal structure of the 64-bit ALU datapath, operand selection multiplexers, sub-execution units, and branch comparison logic.</div>
  <img src="figures/fig_03_04_alu_datapath.svg" alt="Figure 4-3 64-Bit Integer ALU Datapath" />
  <div class="cad-caption"><strong>Figure 4-3.</strong> 64-Bit Integer ALU Datapath, Trapezoidal Operand Selectors, and Sub-Execution Units (Ref: TI TMS320C6454 Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Operand Selectors:</strong> Multiplexers choose between register operands, immediate values, Program Counter, and forwarded bypass data.
  2. <strong>Functional Slices:</strong> Arithmetic Adder/Subtractor, Logic Unit, Barrel Shifter, and Comparator operate concurrently.
  3. <strong>Word Mode Truncation:</strong> For RV64I word operations (`ADDW`, etc.), bit 31 is sign-extended across bits 63:32.
  4. <strong>Branch Logic:</strong> Comparator flags evaluate conditions (`BEQ`, `BLT`, etc.) to generate the `branch_taken` strobe.
  </div>
</div>

### 1. 64-bit Unified ALU Operation Table
| ALU Control Code | Operation | Architectural Mnemonic | Functional Definition |
| :---: | :--- | :--- | :--- |
| `4b0000` | Addition | `ADD`, `ADDI` | `Result = A + B` |
| `4b1000` | Subtraction | `SUB` | `Result = A - B` |
| `4b0001` | Shift Left Logical | `SLL`, `SLLI` | `Result = A << B[5:0]` |
| `4b0010` | Set Less Than (Signed) | `SLT`, `SLTI` | `Result = ($signed(A) < $signed(B)) ? 64d1 : 64d0` |
| `4b0011` | Set Less Than (Unsigned)| `SLTU`, `SLTIU` | `Result = ($unsigned(A) < $unsigned(B)) ? 64d1 : 64d0` |
| `4b0100` | Bitwise XOR | `XOR`, `XORI` | `Result = A ^ B` |
| `4b0101` | Shift Right Logical | `SRL`, `SRLI` | `Result = A >> B[5:0]` |
| `4b1101` | Shift Right Arithmetic | `SRA`, `SRAI` | `Result = $signed(A) >>> B[5:0]` |
| `4b0110` | Bitwise OR | `OR`, `ORI` | `Result = A \| B` |
| `4b0111` | Bitwise AND | `AND`, `ANDI` | `Result = A & B` |

### 2. RV64I 32-Bit Word Semantics
RISC-V 64-bit architecture requires that all 32-bit instructions (`ADDW`, `SUBW`, `SLLW`, `SRLW`, `SRAW`, `ADDIW`) compute valid 32-bit results and sign-extend bit 31 across all upper 32 bits:
$$\text{Result}_{W} = \{\{32\{\text{Result}[31]\}\}, \text{Result}[31:0]\} \quad (\text{Eq. 4.4})$$
In hardware, this prevents illegal 64-bit zero-extended or uncanonical representations from corrupting subsequent 64-bit address or comparison operations.

---

## 4.5 Data Memory Unit (`rv_mem`) Load/Store Alignment

> **In one sentence:** The memory stage formats memory write data into correct byte lanes with matching write strobes and extracts/extends loaded data from returning 64-bit bus words.
> **Why it matters:** Microprocessors must support variable operand widths (8-bit byte, 16-bit halfword, 32-bit word, 64-bit doubleword) over a fixed 64-bit system bus without corrupting adjacent memory locations.
> **How it works:** Address bits `[2:0]` determine byte lane placement within the 64-bit data bus. For stores, write mask bits (`dmem_wstrb[7:0]`) enable only the bytes targeted by the store. For loads, the selected byte, halfword, or word is shifted into the least-significant bit positions and either sign-extended or zero-extended based on the opcode.
> **Inside the hardware:** Synthesizable module in <code>backend/rv_mem/rv_mem.v</code> interfacing directly to the AXI4 master data channel.
> **Evidence:** Verified in <code>backend/rv_mem/tb_rv_mem.v</code> covering all aligned byte, halfword, word, and doubleword read/write transactions.

### 1. Load Formatting Matrix
| Instruction | Bus Read Operation | Alignment Requirement | Hardware Extraction & Extension Logic |
| :--- | :---: | :---: | :--- |
| `LB` | Read Byte (Signed) | Byte-aligned | `data[7:0] = dmem_rdata[8*a +: 8]`; `Result = {{56{data[7]}}, data}` |
| `LBU` | Read Byte (Unsigned) | Byte-aligned | `data[7:0] = dmem_rdata[8*a +: 8]`; `Result = {56h0, data}` |
| `LH` | Read Halfword (Signed) | 2-byte aligned | `data[15:0] = dmem_rdata[16*(a>>1) +: 16]`; `Result = {{48{data[15]}}, data}` |
| `LHU` | Read Halfword (Unsigned)| 2-byte aligned | `data[15:0] = dmem_rdata[16*(a>>1) +: 16]`; `Result = {48h0, data}` |
| `LW` | Read Word (Signed) | 4-byte aligned | `data[31:0] = (a[2]) ? dmem_rdata[63:32] : dmem_rdata[31:0]`; `Result = {{32{data[31]}}, data}` |
| `LWU` | Read Word (Unsigned) | 4-byte aligned | `data[31:0] = (a[2]) ? dmem_rdata[63:32] : dmem_rdata[31:0]`; `Result = {32h0, data}` |
| `LD` | Read Doubleword | 8-byte aligned | `Result = dmem_rdata[63:0]` |

### 2. Store Write Strobe Generation
The memory unit generates an 8-bit byte-enable mask (`dmem_wstrb[7:0]`) presented to the AXI4 data channel:

$$
\begin{aligned}
\text{wstrb}_{\text{Byte}}   &= 8\text{h01} \ll \text{addr}[2:0] \quad &(\text{Eq. 4.5}) \\
\text{wstrb}_{\text{Half}}   &= 8\text{h03} \ll \{\text{addr}[2:1], 1\text{b}0\} \quad &(\text{Eq. 4.6}) \\
\text{wstrb}_{\text{Word}}   &= 8\text{h0F} \ll \{\text{addr}[2], 3\text{b}000\} \quad &(\text{Eq. 4.7}) \\
\text{wstrb}_{\text{Double}} &= 8\text{hFF} \quad &(\text{Eq. 4.8})
\end{aligned}
$$

### 3. Load/Store Unit Execution FSM & Protocol

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Trace the finite state machine controlling memory load and store transactions over the AXI4-Lite data master interface (`dmem`), showing address phase arbitration, read/write wait states, byte steering, and pipeline stall generation.</div>
  <img src="figures/fig_03_09_load_store_fsm.svg" alt="Figure 4-4 Load/Store Unit FSM" />
  <div class="cad-caption"><strong>Figure 4-4.</strong> Load/Store Unit (rv_mem) Synthesizable 2-State Execution FSM & AXI4 Handshake Flow (TI Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>MS_IDLE State (<code>2'd0</code>):</strong> Awaits memory instruction dispatch. On store (<code>valid_in && mem_write</code>), asserts <code>dmem_awvalid</code>, <code>dmem_wvalid</code>, steers write data (<code>rs2_data &lt;&lt; {alu_result[2:0], 3'b000}</code>), shifts byte strobes (<code>wstrb &lt;&lt; alu_result[2:0]</code>), asserts <code>dmem_bready=1</code>, raises <code>mem_active=1</code>, and transitions to <code>MS_DATA</code>. On load (<code>valid_in && mem_read</code>), asserts <code>dmem_arvalid</code>, sets <code>dmem_rready=1</code>, raises <code>mem_active=1</code>, and transitions to <code>MS_DATA</code>. Non-memory instructions retire in 1 cycle without stall.
  2. <strong>MS_DATA State (<code>2'd2</code>):</strong> Holds pipeline stall active (<code>mem_stall = mem_active && (mstate != MS_DONE)</code>). Clears channel valids as slaves acknowledge (<code>awready</code>, <code>wready</code>, <code>arready</code>).
  3. <strong>Store Completion:</strong> Upon <code>dmem_bvalid</code>, deasserts <code>dmem_bready</code>, asserts <code>valid_out=1</code>, deasserts <code>mem_active=0</code>, and returns to <code>MS_IDLE</code>.
  4. <strong>Load Alignment & Sign-Extension:</strong> Upon <code>dmem_rvalid</code>, captures <code>dmem_rdata</code>, right-shifts by byte offset (<code>dmem_rdata &gt;&gt; {dmem_araddr[2:0], 3'b000}</code>), executes <code>extend_load</code> according to <code>funct3</code> (LB, LH, LW, LD, LBU, LHU, LWU), asserts <code>valid_out=1</code>, deasserts <code>mem_active=0</code>, and returns to <code>MS_IDLE</code>.
  5. <strong>Forwarding Suppression Guard:</strong> <code>fwd_mem_valid = valid_out &amp;&amp; reg_write_out &amp;&amp; !mem_active</code> prevents advertising stale register results while memory transfers are in flight.
  </div>
</div>

#### Load/Store Execution FSM State Transition Table (`backend/rv_mem/rv_mem.v`)
| Current State | Evaluation Conditions / Inputs | Next State | Asserted Control Outputs | Architectural Action / Datapath Operation |
| :---: | :--- | :---: | :--- | :--- |
| **`MS_IDLE`** (`2'd0`) | `!mem_read && !mem_write` | `MS_IDLE` | `mem_active=0`, `mem_stall=0`, `valid_out=valid_in` | Quiescent pipeline flow; non-memory instructions pass without wait states. |
| **`MS_IDLE`** (`2'd0`) | `valid_in && mem_read` | `MS_DATA` | `dmem_arvalid=1`, `dmem_araddr=alu_result[39:0]`, `dmem_rready=1`, `mem_active=1`, `valid_out=0` | Initiate AXI4 memory read handshake; assert `mem_stall=1` to freeze IF, ID, EX. |
| **`MS_IDLE`** (`2'd0`) | `valid_in && mem_write` | `MS_DATA` | `dmem_awvalid=1`, `dmem_wvalid=1`, `dmem_bready=1`, `mem_active=1`, `valid_out=0` | Initiate AXI4 write; steer `wdata << {addr[2:0], 3'b0}` and `wstrb << addr[2:0]`; assert `mem_stall=1`. |
| **`MS_DATA`** (`2'd2`) | `dmem_awready` | `MS_DATA` | `dmem_awvalid <= 0` | Address write channel acknowledged by slave; clear `awvalid`. |
| **`MS_DATA`** (`2'd2`) | `dmem_wready` | `MS_DATA` | `dmem_wvalid <= 0` | Write data channel acknowledged by slave; clear `wvalid`. |
| **`MS_DATA`** (`2'd2`) | `dmem_arready` | `MS_DATA` | `dmem_arvalid <= 0` | Address read channel acknowledged by slave; clear `arvalid`. |
| **`MS_DATA`** (`2'd2`) | `dmem_bvalid` (Store Done) | `MS_IDLE` | `dmem_bready <= 0`, `valid_out <= 1`, `mem_active <= 0` | Write acknowledged OKAY; release pipeline stall; instruction commits. |
| **`MS_DATA`** (`2'd2`) | `dmem_rvalid` (Load Done) | `MS_IDLE` | `result <= extend_load(rdata >> shift, funct3)`, `valid_out <= 1`, `mem_active <= 0` | Read data returns; align by byte offset and sign/zero-extend; release `mem_stall`. |

---

## 4.6 Write-Back Stage (`rv_writeback`) & Retirement Commit

> **In one sentence:** The write-back stage commits execution or memory results into the architectural register file and broadcasts the retired register state to the operand forwarding network.
> **Why it matters:** The writeback stage represents the architectural point of no return; once an instruction retires here, its state change is visible to software.
> **How it works:** A 4-to-1 multiplexer selects the final retirement value among ALU arithmetic results, memory load data, CSR read data, or PC+4 link addresses. If `reg_write` is active and `rd != 0`, the register file write port is triggered on the clock edge.
> **Inside the hardware:** Synthesizable module in <code>backend/rv_writeback/rv_writeback.v</code>.
> **Evidence:** Verified in <code>backend/rv_writeback/tb_rv_writeback.v</code> and validated in end-to-end SoC regression runs.

### 1. Retirement Selection Multiplexer
$$\text{wb\_data} = \begin{cases} \text{mem\_rdata} & \text{if } \text{mem\_to\_reg} = 1 \\ \text{csr\_rdata} & \text{if } \text{csr\_to\_reg} = 1 \\ \text{pc\_plus\_4} & \text{if } \text{is\_jump} = 1 \\ \text{alu\_result} & \text{otherwise} \end{cases} \quad (\text{Eq. 4.9})$$

---

## 4.7 Privileged CSR Control Unit (`rv_csr`)

> **In one sentence:** The CSR control unit manages Machine and Supervisor mode Control and Status Registers, executes atomic read-modify-write operations, and handles trap entry and return vectors.
> **Why it matters:** Privileged registers provide software with low-level control over interrupt enables, exception handling, timers, and processor identity.
> **How it works:** CSR instructions perform atomic read-modify-write operations on target registers in a single cycle. When a trap occurs, hardware saves the faulting PC in `mepc`, records the exception reason in `mcause`, sets the previous privilege level in `mstatus`, and vectors to `mtvec`. Returning via `MRET` restores machine state.
> **Inside the hardware:** Synthesizable module in <code>backend/rv_csr/rv_csr.v</code>.
> **Evidence:** Verified in <code>backend/rv_csr/tb_rv_csr.v</code> covering 100% of implemented registers and atomic operations.

### 1. Privileged CSR Architectural Register Map
| Address | Register Name | Access | Reset Value | Implemented Bitfields & Functional Description |
| :---: | :--- | :---: | :---: | :--- |
| `0x300` | `mstatus` | R/W | `64h0` | Machine Status: `MIE` (bit 3), `MPIE` (bit 7), `MPP` (bits 12:11). |
| `0x301` | `misa` | R/O | `64h8000000000001100` | Hardwired ISA identifier: Base RV64, Extensions `I` (bit 8) and `M` (bit 12). |
| `0x304` | `mie` | R/W | `64h0` | Interrupt Enable: `MEIE` (bit 11), `MTIE` (bit 7), `MSIE` (bit 3). |
| `0x305` | `mtvec` | R/W | `64h0` | Machine Trap Vector Base: `BASE[63:2]`, `MODE[1:0]` (0=Direct, 1=Vectored). |
| `0x340` | `mscratch`| R/W | `64h0` | Dedicated 64-bit scratchpad register for trap handler context saving. |
| `0x341` | `mepc` | R/W | `64h0` | Machine Exception PC: Preserves return PC upon trap entry. |
| `0x342` | `mcause` | R/W | `64h0` | Trap Cause Code: `Interrupt` flag (bit 63) and `Exception Code` (bits 62:0). |
| `0x343` | `mtval` | R/W | `64h0` | Machine Trap Value: Latches faulting virtual address or malformed instruction. |
| `0x344` | `mip` | R/O | `64h0` | Machine Interrupt Pending: `MEIP` (from PLIC), `MTIP` (from RTC), `MSIP` (soft). |
| `0xF14` | `mhartid` | R/O | `HART_ID` | Hardware Thread ID: Hardwired parameter (0..3 for apps, 4 for monitor). |

### 2. Atomic CSR Instruction Execution
- **`CSRRW` (Atomic Read/Write)**: Reads the current value of the CSR into $rd$, and writes the value from $rs1$ into the CSR. If $rd = x0$, no read is performed.
- **`CSRRS` (Atomic Read & Set)**: Reads the CSR into $rd$, and sets bits in the CSR corresponding to high bits in $rs1$: $\text{CSR}_{\text{new}} = \text{CSR}_{\text{old}} \mid \text{rs1}$.
- **`CSRRC` (Atomic Read & Clear)**: Reads the CSR into $rd$, and clears bits in the CSR corresponding to high bits in $rs1$: $\text{CSR}_{\text{new}} = \text{CSR}_{\text{old}} \,\&\, (\neg \text{rs1})$.
- **Immediate Variants (`CSRRWI`, `CSRRSI`, `CSRRCI`)**: Use the 5-bit zero-extended immediate field `uimm[4:0]` encoded in place of $rs1$.

---

# Chapter 5: Datapath and Instruction Execution

## 5.1 5-Stage In-Order Core Pipeline Walkthrough

> **In one sentence:** The TITAN-X core executes instructions through a classic five-stage RISC pipeline comprising Fetch, Decode, Execute, Memory, and Writeback stages separated by synchronous inter-stage registers.
> **Why it matters:** Pipelining divides the complex task of instruction execution into five balanced sub-operations, increasing clock frequency and instruction throughput to an ideal steady-state rate of 1 instruction per cycle.
> **How it works:** In Cycle 1, Fetch retrieves the instruction from memory. In Cycle 2, Decode reads register operands and extracts immediates. In Cycle 3, Execute computes arithmetic or branch conditions. In Cycle 4, Memory accesses external data. In Cycle 5, Writeback commits the result into the register file.
> **Inside the hardware:** Top-level core netlist in <code>backend/rv_core_top/rv_core_top.v</code>.
> **Evidence:** Verified in <code>backend/rv_core_top/tb_fresh_rv_core_top.v</code> (100% pass) and GTKWave telemetry waveform <code>verification_waves/rv_core_top_pipeline_gtkwave.png</code>.

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Understand the five synchronous pipeline stages, inter-stage latch boundaries (IF/ID, ID/EX, EX/MEM, MEM/WB), and the bypass data feedback paths.</div>
  <img src="figures/fig_03_01_pipeline_5stage.svg" alt="Figure 5-1 Five-Stage Pipeline Organization" />
  <div class="cad-caption"><strong>Figure 5-1.</strong> Five-Stage Pipeline Organization with Synchronous Inter-Stage Registers and Bypass Paths (Texas Instruments Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Synchronous Stage Latches:</strong> Gray vertical rectangular blocks represent clocked registers isolating each stage.
  2. <strong>Forward Flow:</strong> Instructions and operands progress left-to-right from IF to WB.
  3. <strong>Feedback Paths:</strong> Operand bypass buses route backwards from EX, MEM, and WB to the Execute ALU input multiplexers.
  4. <strong>Redirection Path:</strong> Branch taken strobes route from Execute back to Fetch, flushing invalid instructions in flight.
  </div>
</div>

### 1. Inter-Stage Pipeline Register Inventory
- **IF/ID Register**: Latches `pc` (64 bits), `instr` (32 bits), and `valid` (1 bit).
- **ID/EX Register**: Latches `pc`, `rs1_data`, `rs2_data`, `imm`, `rd_addr`, ALU control code, branch type, memory read/write control strobes, and register write enable.
- **EX/MEM Register**: Latches `alu_result`, `rs2_data` (store data), `rd_addr`, memory control strobes, and register write enable.
- **MEM/WB Register**: Latches `mem_rdata`, `alu_result`, `rd_addr`, and register write enable.

### 2. Clock-Accurate Pipeline Timing & Hazard Resolution [RTL-derived]

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Analyze the cycle-by-cycle signal propagation through the 5-stage pipeline across 10 discrete clock cycles, observing steady-state streaming, EX-to-EX operand forwarding, load-use stall bubble insertion via `mem_stall`, and branch flush redirection via `flush_raw`.</div>
  <img src="figures/fig_03_10_pipeline_timing.svg" alt="Figure 3-10 Pipeline Timing Diagram" />
  <div class="cad-caption"><strong>Figure 3-10.</strong> Clock-Accurate 5-Stage Pipeline Timing Waveform Trace [RTL-derived] (Texas Instruments TMS320C6454 Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Timing Provenance & Parameters:</strong> <code>[RTL-derived]</code> from <code>backend/rv_core_top/rv_core_top.v</code>. Single clock domain <code>clk</code> (100 MHz, 10 ns period), rising-edge active.
  2. <strong>Cycles 1–4 (Streaming Execution):</strong> Instructions I0–I3 flow through IF, ID, EX, MEM, WB with IPC = 1.0.
  3. <strong>Cycle 5 (EX-to-EX RAW Bypass):</strong> RAW data hazard on register <code>x1</code> is resolved transparently via Distance 1 forwarding without stalling the pipeline.
  4. <strong>Cycles 6–7 (Load-Use Interlock via `mem_stall`):</strong> Load instruction at Cycle 6 triggers <code>mem_stall = mem_active &amp;&amp; (mstate != MS_DONE)</code> in <code>rv_mem.v</code>, which asserts <code>stall = 1</code> in <code>rv_core_top.v:303</code> (freezing Fetch and Decode) while injecting a bubble into EX; data arrives at Cycle 8 and forwards to EX via <code>fwd_mem_data</code>.
  5. <strong>Cycles 8–10 (Branch Redirection via `flush_raw`):</strong> Taken branch evaluates in EX at Cycle 9, asserting <code>flush_raw = branch_taken || exception</code> in <code>rv_core_top.v:100</code> (buffered via <code>BUFX4</code>) to purge speculative instructions in IF and ID, redirecting PC to target <code>0x2000</code>.
  </div>
</div>

#### Cycle-by-Cycle Pipeline Signal Verification Trace
| Cycle | Clock Edge | PC (Hex) | IF Stage | ID Stage | EX Stage | MEM Stage | WB Stage | Asserted Interlocks / Bypass Active |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **C1** | $\uparrow$ `clk` | `0x1000` | `ADDI x1, x0, 10` | Bubble | Bubble | Bubble | Bubble | Normal sequential fetch; `imem_arvalid=1`. |
| **C2** | $\uparrow$ `clk` | `0x1004` | `ADDI x2, x0, 20` | `ADDI x1, x0, 10` | Bubble | Bubble | Bubble | Decode extracts imm=10, rd=x1; PC advances to `0x1004`. |
| **C3** | $\uparrow$ `clk` | `0x1008` | `ADD  x3, x1, x2` | `ADDI x2, x0, 20` | `ADDI x1, x0, 10` | Bubble | Bubble | ALU computes $0 + 10 = 10$; Decode extracts imm=20, rd=x2. |
| **C4** | $\uparrow$ `clk` | `0x100C` | `SUB  x4, x3, x1` | `ADD  x3, x1, x2` | `ADDI x2, x0, 20` | `ADDI x1, x0, 10` | Bubble | Memory stage idle (no load/store); ALU computes $0 + 20 = 20$. |
| **C5** | $\uparrow$ `clk` | `0x1010` | `LD   x5, 0(x4)`  | `SUB  x4, x3, x1` | `ADD  x3, x1, x2` | `ADDI x2, x0, 20` | `ADDI x1, x0, 10` | **RAW Bypass Active**: Forwarding network routes operands without stalling. |
| **C6** | $\uparrow$ `clk` | `0x1014` | `ADD  x6, x5, x1` | `LD   x5, 0(x4)`  | `SUB  x4, x3, x1` | `ADD  x3, x1, x2` | `ADDI x2, x0, 20` | `LD` enters EX; address computed; `MS_IDLE` initiates bus read. |
| **C7** | $\uparrow$ `clk` | `0x1014` | `ADD  x6, x5, x1` | `ADD  x6, x5, x1` | **NOP (Bubble)**  | `LD   x5, 0(x4)`  | `SUB  x4, x3, x1` | **Stall Injected**: `mem_stall=1` freezes IF and ID; `stall=1` in `rv_core_top.v`. `dmem_arvalid` issued. |
| **C8** | $\uparrow$ `clk` | `0x1018` | `BEQ  x6, x0, tgt` | `ADD  x6, x5, x1` | `ADD  x6, x5, x1` | **NOP (Bubble)**  | `LD   x5, 0(x4)`  | Load data returns (`dmem_rvalid=1`); `fwd_mem_valid=1` bypasses `x5` directly to ALU operand A. |
| **C9** | $\uparrow$ `clk` | `0x101C` | `ANDI x7, x6, 0xF` | `BEQ  x6, x0, tgt` | `ADD  x6, x5, x1` | `ADD  x6, x5, x1` | **NOP (Bubble)**  | ALU computes `x6`; branch evaluates in ID/EX. |
| **C10**| $\uparrow$ `clk` | `0x2000` | `Target Instr`    | **NOP (Flushed)** | **NOP (Flushed)** | `BEQ (Taken)`     | `ADD  x6, x5, x1` | **Branch Taken**: Evaluated in EX; `flush_raw = branch_taken \|\| exception` purges IF and ID; PC updates to `0x2000`. |

---

## 5.2 Radix-4 Multiplier & 64-Cycle Restoring Divider

> **In one sentence:** Hardware integer multiplication is accelerated by a 3-cycle pipelined Radix-4 Booth multiplier tree, while division is handled by an area-efficient 64-cycle bit-serial restoring divider with early-exit zero/overflow bypasses.
> **Why it matters:** Multiplication and division operations are computationally expensive; dedicated hardware avoids software emulation routines that require hundreds of clock cycles.
> **How it works:** The multiplier encodes 64-bit multiplier bits into 32 Radix-4 digits, reducing the partial product count by 50% and compressing them in a pipelined Wallace tree over 3 cycles. The divider performs iterative subtraction and shifting over 64 cycles, but detects divide-by-zero or signed overflow in cycle 1 to bypass the 64-cycle loop immediately.
> **Inside the hardware:** Synthesizable modules in <code>backend/rv_multiplier/rv_multiplier.v</code> and <code>backend/rv_divider/rv_divider.v</code>.
> **Evidence:** Verified in <code>backend/rv_multiplier/tb_rv_multiplier.v</code> and <code>backend/rv_divider/tb_rv_divider.v</code> (100% test pass rate).

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Compare the high-throughput 3-cycle pipelined Radix-4 Booth multiplication datapath against the area-efficient 64-cycle bit-serial restoring divider.</div>
  <img src="figures/fig_03_05_mult_div_datapath.svg" alt="Figure 5-2 Radix-4 Multiplier and Restoring Divider" />
  <div class="cad-caption"><strong>Figure 5-2.</strong> Radix-4 Booth Multiplier Tree and 64-Cycle Restoring Divider Architecture</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Top Datapath:</strong> 64-bit Booth encoder, 32 partial-product generation tree, and 3-stage pipeline registers yielding low-order (`MUL`) or high-order (`MULH/SU/U`) 64-bit words.
  2. <strong>Bottom Datapath:</strong> Restoring divider shift register, 64-bit subtractor, and iteration counter FSM with early-exit detection.
  3. <strong>Early-Exit Bypass:</strong> Shows immediate 1-cycle retirement path when divisor is zero or division overflows.
  </div>
</div>

### 1. Radix-4 Booth Recoding Scheme
The Radix-4 Booth algorithm examines 3 bits of the multiplier ($y_{2i+1}, y_{2i}, y_{2i-1}$) with 1 bit of overlap to generate partial product multiples from the set $\{-2X, -X, 0, +X, +2X\}$:
$$\text{PP}_i = \text{Booth\_Select}(y_{2i+1}, y_{2i}, y_{2i-1}) \times X \quad (\text{Eq. 5.1})$$
This cuts the number of required additions from 64 down to 32, which are compressed in a 3-cycle pipelined carry-save adder tree.

### 2. Divider Early-Exit Handling
RISC-V defines specific non-trapping results for exceptional arithmetic conditions:
1. **Division by Zero**: `DIV[W](x, 0)` returns all bits set (`-1`, `64hFFFF_FFFF_FFFF_FFFF`). `REMU[W](x, 0)` returns the numerator $x$. Hardware evaluates `src2 == 0` in cycle 1, asserting completion immediately and bypassing the 64-cycle shift loop.
2. **Signed Overflow**: Dividing the most negative signed number by $-1$ (`DIV -2^63, -1`) cannot be represented in two-complement 64-bit format. Hardware detects `(src1 == 64h8000_0000_0000_0000) && (src2 == -1)` and immediately returns $-2^{63}$ in 1 cycle.

### 3. Restoring Divider 64-Cycle Shift-Subtract Execution FSM

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Trace the 64-cycle restoring division state machine, early-exit detection logic (divide-by-zero, signed overflow), shift-subtract iteration datapath, and quotient/remainder selection.</div>
  <img src="figures/fig_03_11_divider_fsm.svg" alt="Figure 5-2b Restoring Divider FSM" />
  <div class="cad-caption"><strong>Figure 5-2b.</strong> 64-Cycle Bit-Serial Restoring Divider State Machine & Datapath Flow (TI Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>IDLE State:</strong> Waits for division or remainder instruction strobe (<code>div_start = 1</code>).
  2. <strong>CHECK_EARLY (Cycle 1):</strong> Tests if divisor is zero or signed division overflows; if true, bypasses 64-cycle loop to FINISH immediately.
  3. <strong>CALC_LOOP (Cycles 2–65):</strong> Iterates 64 times; shifts remainder register left by 1 bit, trial-subtracts divisor, and sets quotient bit if remainder non-negative.
  4. <strong>RESTORE Phase:</strong> If trial subtraction yields a negative result, restores previous remainder by adding back divisor.
  5. <strong>FINISH (Cycle 66):</strong> Asserts <code>done = 1</code>, applies signed two's complement correction if needed, and delivers quotient/remainder.
  </div>
</div>

#### Restoring Divider FSM State Transition Table
| Current State | Evaluation Conditions / Inputs | Next State | Asserted Control Outputs | Architectural Action / Datapath Operation |
| :---: | :--- | :---: | :--- | :--- |
| **`DIV_IDLE`** (`3b000`) | `!start` | `DIV_IDLE` | `done=0`, `busy=0` | Quiescent state; execution unit divider inputs idle. |
| **`DIV_IDLE`** (`3b000`) | `start` | `DIV_EARLY` | `busy=1`, `iter_cnt=64` | Latch dividend (A) and divisor (B); extract signed polarity flags. |
| **`DIV_EARLY`** (`3b001`)| `divisor == 0` (Div-by-Zero) | `DIV_FINISH`| `busy=1`, `early_exit=1` | Return $-1$ for `DIV[W]` or numerator for `REM[W]` in 1 cycle. |
| **`DIV_EARLY`** (`3b001`)| `(dividend == -2^63) && (divisor == -1)` | `DIV_FINISH`| `busy=1`, `early_exit=1` | Signed overflow trap bypass; return $-2^{63}$ in 1 cycle. |
| **`DIV_EARLY`** (`3b001`)| `divisor != 0 && !overflow` | `DIV_LOOP` | `busy=1`, `rem_reg={64h0, abs(dividend)}` | Initialize 128-bit shift register with absolute value of dividend. |
| **`DIV_LOOP`** (`3b010`) | `trial_sub >= 0` | `DIV_SHIFT` | `quot_bit=1`, `rem_next=trial_sub` | Subtraction succeeded; set quotient bit $Q[i] = 1$; update remainder. |
| **`DIV_LOOP`** (`3b010`) | `trial_sub < 0` | `DIV_SHIFT` | `quot_bit=0`, `rem_next=rem_prev` | Subtraction failed; restore previous remainder; set $Q[i] = 0$. |
| **`DIV_SHIFT`** (`3b011`)| `iter_cnt > 1` | `DIV_LOOP` | `iter_cnt = iter_cnt - 1` | Shift remainder/quotient register left by 1 bit; decrement counter. |
| **`DIV_SHIFT`** (`3b011`)| `iter_cnt == 1` | `DIV_FINISH`| `iter_cnt = 0` | Final iteration complete; transition to sign correction and finish. |
| **`DIV_FINISH`** (`3b100`)| Unconditional | `DIV_IDLE` | `done=1`, `busy=0`, `result=sign_corr(Q, R)` | Assert `done=1` for 1 cycle; write result to EX/MEM pipeline latch. |

---

## 5.3 3-Level Operand Forwarding & Hazard Interlock Network

> **In one sentence:** The forwarding network resolves Read-After-Write (RAW) data hazards by routing freshly computed operands directly from Execute, Memory, and Writeback stages back to ALU inputs without stalling the pipeline.
> **Why it matters:** Without forwarding, dependent instructions would have to stall for 3 clock cycles until the producing instruction wrote its result into the register file.
> **How it works:** Dedicated comparator units compare the source register addresses (`rs1`, `rs2`) of the instruction in Decode with the destination register addresses (`rd`) of instructions currently in Execute, Memory, and Writeback. If a match occurs, multiplexers forward the latest data value.
> **Inside the hardware:** Forwarding logic in <code>backend/rv_execute/rv_execute.v:110-185</code> and stall logic in <code>backend/rv_core_top/rv_core_top.v:295-310</code>.
> **Evidence:** Verified in <code>backend/rv_execute/tb_rv_execute.v</code> across comprehensive RAW hazard test sequences.

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Trace the three forwarding multiplexer stages (EX, MEM, WB), identify load-use hazard stall bubble injection, and observe pipeline flush generation.</div>
  <img src="figures/fig_03_06_forwarding_hazard.svg" alt="Figure 5-3 Forwarding and Hazard Interlocks" />
  <div class="cad-caption"><strong>Figure 5-3.</strong> Three-Level Bypass Multiplexing Topology, Load-Use Stall, and Flush Arbitration (TI TMS320C6454 Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Distance 1 (EX-to-EX):</strong> Bypasses ALU results computed in the immediately preceding cycle.
  2. <strong>Distance 2 (MEM-to-EX):</strong> Bypasses results from the Memory stage register.
  3. <strong>Distance 3 (WB-to-EX):</strong> Bypasses results from the Writeback retirement register.
  4. <strong>Load-Use Bubble:</strong> Shows how a load instruction followed immediately by a dependent instruction forces a 1-cycle stall in Fetch and Decode while inserting a NOP bubble into Execute.
  </div>
</div>

### 1. Mathematical Logic of Forwarding Multiplexers
For source operand A (`rs1`), the forwarding selector priorities are defined formally as:
$$\text{FwdA} = \begin{cases} 
2\text{b01} & \text{if } (\text{ex\_rd} == \text{id\_rs1}) \land \text{ex\_regwrite} \land (\text{ex\_rd} \ne 0) \land \neg \text{ex\_is\_load} \quad [\text{Distance 1: EX-to-EX}] \\
2\text{b10} & \text{if } (\text{mem\_rd} == \text{id\_rs1}) \land \text{mem\_regwrite} \land (\text{mem\_rd} \ne 0) \quad [\text{Distance 2: MEM-to-EX}] \\
2\text{b11} & \text{if } (\text{wb\_rd} == \text{id\_rs1}) \land \text{wb\_regwrite} \land (\text{wb\_rd} \ne 0) \quad [\text{Distance 3: WB-to-EX}] \\
2\text{b00} & \text{otherwise (Use register file operand directly)}
\end{cases} \quad (\text{Eq. 5.2})$$

An identical, independent comparator network evaluates source operand B (`rs2`) to control `FwdB`.

### 2. Load-Use Hazard Stall Penalty
When an instruction in Execute is a memory load (`ex_is_load == 1`), its data is not available at the end of the Execute cycle because it must first be fetched from memory during the Memory stage. If the instruction in Decode depends on this load result:
$$\text{Load\_Use\_Hazard} = \text{ex\_is\_load} \land ((\text{ex\_rd} == \text{id\_rs1}) \lor (\text{ex\_rd} == \text{id\_rs2})) \land (\text{ex\_rd} \ne 0) \quad (\text{Eq. 5.3})$$
When `Load_Use_Hazard` evaluates true:
1. The PC register is frozen (`stall_pc = 1`).
2. The IF/ID pipeline register is frozen (`stall_if_id = 1`), preserving the dependent instruction in Decode.
3. A synchronous bubble (NOP) is injected into the ID/EX pipeline register (`flush_id_ex = 1`).
4. Exactly 1 clock cycle later, the loaded data arrives at the Memory stage register and is forwarded via Distance 2 bypass directly into the ALU input multiplexers.

---

## 5.4 Control-Flow Hazards, Branch Evaluation & Pipeline Flushes

> **In one sentence:** Conditional branches and unconditional jumps evaluate in the Execute stage, asserting pipeline flushes that clear speculatively fetched instructions from Fetch and Decode upon a taken branch.
> **Why it matters:** In an in-order pipeline without speculative execution, instructions entering the pipeline behind a branch must be purged if the branch is taken to avoid executing incorrect instructions.
> **How it works:** The Execute stage evaluates the branch comparison condition (`BEQ`, `BNE`, `BLT`, etc.). If the branch condition is met, `branch_taken` is asserted high, and `branch_target` is driven to Fetch. Concurrently, the synchronous flush signal clears the instructions currently residing in the IF/ID register.
> **Inside the hardware:** Branch condition comparator in <code>backend/rv_execute/rv_execute.v:210-250</code>; flush routing in <code>backend/rv_core_top/rv_core_top.v:312-325</code>.
> **Evidence:** Verified in <code>backend/rv_core_top/tb_fresh_rv_core_top.v</code> verifying branch penalty of exactly 2 clock cycles on all taken branches.

### 1. Branch Condition Evaluation Table
| Instruction | Branch Condition Evaluated in Hardware | Action if Condition Evaluates True |
| :--- | :--- | :--- |
| `BEQ` | `src1 == src2` | Assert `branch_taken`, `target = pc + imm`, flush IF & ID |
| `BNE` | `src1 != src2` | Assert `branch_taken`, `target = pc + imm`, flush IF & ID |
| `BLT` | `$signed(src1) < $signed(src2)` | Assert `branch_taken`, `target = pc + imm`, flush IF & ID |
| `BGE` | `$signed(src1) >= $signed(src2)` | Assert `branch_taken`, `target = pc + imm`, flush IF & ID |
| `BLTU` | `$unsigned(src1) < $unsigned(src2)` | Assert `branch_taken`, `target = pc + imm`, flush IF & ID |
| `BGEU` | `$unsigned(src1) >= $unsigned(src2)` | Assert `branch_taken`, `target = pc + imm`, flush IF & ID |
| `JAL` | Unconditional | Assert `branch_taken`, `target = pc + imm`, flush IF & ID |
| `JALR` | Unconditional | Assert `branch_taken`, `target = (src1 + imm) & ~64d1`, flush IF & ID |

---

## 5.5 Cycle-Accurate Instruction Execution Profiles & Latencies

> **In one sentence:** The TITAN-X core provides deterministic, cycle-accurate instruction latencies ranging from 1 cycle for standard arithmetic to 64 cycles for worst-case division.
> **Why it matters:** Real-time embedded control algorithms and safety monitors depend on deterministic instruction execution times to guarantee hard real-time deadlines.
> **How it works:** Single-cycle instructions flow continuously through the pipeline with an IPC of 1.0. Multi-cycle instructions (multiply, divide, memory access) hold pipeline stages until execution completes.
> **Inside the hardware:** Documented across core submodule implementations.
> **Evidence:** Verified against cycle-accurate performance benchmarks in <code>verification/performance/tb_titan_x_performance.v</code>.

### 1. Instruction Timing & Latency Table (NEORV32 & TI Standard)
| Instruction Classification | Opcodes / Mnemonics | Latency (Cycles) | Issue Rate | Pipeline Handling & Forwarding Notes |
| :--- | :--- | :---: | :---: | :--- |
| **Integer Arithmetic** | `ADD`, `SUB`, `ADDI`, `LUI`, `AUIPC` | 1 | 1/cycle | Single-cycle throughput. Forwarded at EX stage. |
| **Word Arithmetic** | `ADDW`, `SUBW`, `ADDIW` | 1 | 1/cycle | Sign-extended from bit 31. Single-cycle throughput. |
| **Logical Operations** | `AND`, `OR`, `XOR`, `ANDI`, `ORI`, `XORI` | 1 | 1/cycle | Single-cycle throughput. Bitwise parallel execution. |
| **Barrel Shifts** | `SLL`, `SRL`, `SRA`, `SLLI`, `SRLI`, `SRAI` | 1 | 1/cycle | 64-bit multi-stage logarithmic barrel shifter. |
| **Word Shifts** | `SLLW`, `SRLW`, `SRAW`, `SLLIW`, `SRLIW`, `SRAIW`| 1 | 1/cycle | 32-bit shift range; sign-extended result. |
| **Comparisons** | `SLT`, `SLTU`, `SLTI`, `SLTIU` | 1 | 1/cycle | Generates Boolean `64d1` or `64d0`. |
| **Hardware Multiply** | `MUL`, `MULW` | 3 | 1/cycle | Pipelined Radix-4 Booth tree. IPC = 1.0 under streaming. |
| **Multiply High** | `MULH`, `MULHSU`, `MULHU` | 3 | 1/cycle | Full 128-bit product; extracts upper 64 bits. |
| **Hardware Divide** | `DIV`, `DIVU`, `DIVW`, `DIVUW` | 1 to 64 | 1/64 cyc | Bit-serial restoring shift loop. 1-cycle early exit. |
| **Remainder** | `REM`, `REMU`, `REMW`, `REMUW` | 1 to 64 | 1/64 cyc | Bit-serial restoring shift loop. 1-cycle early exit. |
| **Taken Branches** | `BEQ`, `BNE`, `BLT`, `BGE`, `BLTU`, `BGEU` | 3 | 1/3 cyc | Evaluated in EX; 2-cycle flush penalty incurred. |
| **Not-Taken Branches**| `BEQ`, `BNE`, `BLT`, `BGE`, `BLTU`, `BGEU` | 1 | 1/cycle | Predicted not-taken in-order. 0-cycle bubble penalty. |
| **Unconditional Jumps**| `JAL`, `JALR` | 3 | 1/3 cyc | Evaluated in EX; 2-cycle flush penalty incurred. |
| **Memory Loads** | `LB`, `LH`, `LW`, `LD`, `LBU`, `LHU`, `LWU` | $\ge 2$ | 1/cycle | Single-beat AXI4 read + memory access wait states. |
| **Memory Stores** | `SB`, `SH`, `SW`, `SD` | $\ge 2$ | 1/cycle | Single-beat AXI4 write + write response latency. |
| **CSR Operations** | `CSRRW`, `CSRRS`, `CSRRC`, `CSRRWI` | 1 | 1/cycle | Atomic single-cycle register file access. |
| **Trap Entry / MRET**| System Traps, `MRET`, `SRET` | 4 | 1/4 cyc | Flushes entire pipeline; re-vectors PC to `mtvec`/`mepc`. |

### 2. Multi-Hart Concurrent Execution Timeline [Simulation-derived]

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Analyze the simultaneous, cycle-accurate instruction execution timeline across all 5 harts during full-chip benchmark simulation, tracking workload execution phases, BootROM arbitration contention, DDR4 memory transactions, and telemetry polling.</div>
  <img src="figures/fig_03_12_instruction_timeline.svg" alt="Figure 5-5 Multi-Hart Execution Timeline" />
  <div class="cad-caption"><strong>Figure 5-5.</strong> Multi-Hart Concurrent Execution Timeline [Simulation-derived] (Texas Instruments Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Timing Provenance:</strong> <code>[Simulation-derived]</code> from <code>verification/performance/tb_titan_x_performance.v</code>. Time window: 0 to 1200 cycles on 100 MHz clock domain.
  2. <strong>Hart 0 (App Core 0):</strong> Primary bootmaster; executes BootROM initialization (cycles 10–250), matrix MAC accumulation, and writes test signature <code>0xCAFE0000</code> to DDR4.
  3. <strong>Hart 1 (App Core 1):</strong> Secondary worker; completes boot parking loop, executes iterative Fibonacci benchmark, and commits signature <code>0xCAFE0001</code> to DDR4.
  4. <strong>Hart 2 (App Core 2):</strong> Security acceleration worker; executes SHA-256 / AES round computation, committing signature <code>0xCAFE0002</code> to DDR4.
  5. <strong>Hart 3 (App Core 3):</strong> Multi-cycle arithmetic stress worker; executes back-to-back 64-cycle divisions, committing signature <code>0xCAFE0003</code> to DDR4.
  6. <strong>Hart 4 (Security Monitor):</strong> Executes isolated supervisory loop, polling core status registers and broadcasting telemetry packets over UART0.
  </div>
</div>

#### Multi-Hart Concurrency & Throughput Metrics Table
| Hart ID | Core Type | Architecture | Benchmark Payload | Primary Bus Master | Retired Instructions | Observed Stall Cycles | Target Signature in DDR4 |
| :---: | :---: | :---: | :--- | :---: | :---: | :---: | :---: |
| **Hart 0** | Application Core | RV64IM | Matrix MAC Accumulator | M0 (Fetch), M4 (Data) | 84 | 142 (BootROM Arb) | `0xCAFE_0000` (`0x8000_0000`) |
| **Hart 1** | Application Core | RV64IM | Fibonacci Series Generator | M1 (Fetch), M5 (Data) | 52 | 198 (BootROM Arb) | `0xCAFE_0001` (`0x8000_0008`) |
| **Hart 2** | Application Core | RV64IM | AES Key Schedule & Cipher | M2 (Fetch), M6 (Data) | 48 | 215 (BootROM Arb) | `0xCAFE_0002` (`0x8000_0010`) |
| **Hart 3** | Application Core | RV64IM | 64-Cycle Restoring Division | M3 (Fetch), M7 (Data) | 26 | 320 (Divider Busy)| `0xCAFE_0003` (`0x8000_0018`) |
| **Hart 4** | Monitor Core | RV64IMAC | UART Telemetry & Watchdog | M8 (Fetch), M9 (Data) | 21 | 85 (APB Bridge) | `UART0 Console Stream` |

