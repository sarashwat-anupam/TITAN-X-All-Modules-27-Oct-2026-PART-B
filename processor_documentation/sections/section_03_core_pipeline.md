# Part III: CPU Core Architecture & Pipeline Execution

## 3.1 5-Stage In-Order Pipeline Organization (`rv_core_top`)

The primary computational engine of the SMVDU TITAN-X SoC is the 64-bit application core implemented in [`backend/rv_core_top/rv_core_top.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_core_top/rv_core_top.v). The core implements an in-order, single-issue, five-stage classic RISC pipeline:


<div class="cad-figure">
  <img src="figures/fig_03_01_pipeline_5stage.svg" alt="Figure 3-1: Five-Stage Pipeline Organization with Synchronous Inter-Stage Registers and Bypass Paths" />
  <div class="cad-caption"><strong>Figure 3-1.</strong> Five-Stage Pipeline Organization with Synchronous Inter-Stage Registers and Bypass Paths</div>
</div>
</div>

### Module Header: rv_core_top.v
```
+-------------------------------------------------------------------------------------------------------+
| Module: rv_core_top.v                 | Subsystem: CPU Application Processing Cluster                 |
| Primary Clock: clk (100 MHz)          | Reset: rst_n (Active-Low Asynchronous)                        |
| Implemented ISA: RV64IM + Zicsr       | Target Pipeline: 5-Stage Classic In-Order                     |
| Memory Interface: Dual AXI4 Uncached  | Verification Status: [RTL-confirmed: Harts 0..3]              |
+-------------------------------------------------------------------------------------------------------+
```

---

## 3.2 Instruction Fetch Unit (`rv_fetch`) & AXI4-Lite Handshake

```
+-------------------------------------------------------------------------------------------------------+
| Module: backend/rv_fetch/rv_fetch.v   | Subsystem: Core Pipeline Stage 1 (Instruction Fetch)          |
| Clock: clk (100 MHz)                  | Reset: rst_n (Active-Low Synchronized)                        |
| Interface: AXI4 Single-Beat Read      | Verification: tb_rv_fetch.v, Z3 SMT-BMC (20 Cycles Passed)   |
+-------------------------------------------------------------------------------------------------------+
```

The instruction fetch unit generates sequential program counters, latches branch and exception redirections, and drives single-beat 32-bit instruction fetch requests over the AXI4 read channels:


<div class="cad-figure">
  <img src="figures/fig_03_02_fetch_pipeline.svg" alt="Figure 3-2: Instruction Fetch Pipeline, PC Redirection Matrix, and AXI4-AR Channel Interface" />
  <div class="cad-caption"><strong>Figure 3-2.</strong> Instruction Fetch Pipeline, PC Redirection Matrix, and AXI4-AR Channel Interface</div>
</div>
</div>

### 1. Interface Signal Table
| Signal Name | Direction | Width | Clock Domain | Description |
| :--- | :---: | :---: | :---: | :--- |
| `clk` | Input | 1 | `clk` | Primary core system clock |
| `rst_n` | Input | 1 | `clk` | Synchronous active-low reset |
| `stall` | Input | 1 | `clk` | Pipeline stall request (freezes PC register) |
| `branch_taken` | Input | 1 | `clk` | Branch/trap redirect strobe |
| `branch_target` | Input | 64 | `clk` | Target redirection vector from Execute/CSR |
| `imem_araddr` | Output | 40 | `clk` | Physical instruction fetch address |
| `imem_arvalid` | Output | 1 | `clk` | AXI4 read address valid strobe |
| `imem_arready` | Input | 1 | `clk` | AXI4 read address ready from interconnect |
| `imem_rdata` | Input | 64 | `clk` | AXI4 incoming instruction word |
| `imem_rvalid` | Input | 1 | `clk` | AXI4 instruction data valid |
| `instr_out` | Output | 32 | `clk` | Decoded 32-bit instruction word to Decode |
| `pc_out` | Output | 64 | `clk` | Associated instruction PC to Decode |
| `valid_out` | Output | 1 | `clk` | Valid instruction ready for Decode stage |

### 2. Theory of Operation & Address Alignment
The program counter advances according to:
$$\text{PC}_{\text{next}} = \begin{cases} \text{branch\_target} & \text{if } \text{branch\_taken} = 1 \\ \text{PC} & \text{if } \text{stall} = 1 \\ \text{PC} + 4 & \text{otherwise} \end{cases} \quad (\text{Eq. 3.1})$$

All instruction addresses issued to the bus are strictly aligned to 32-bit boundaries by clamping bits `[1:0]`:
$$\text{imem\_araddr} = \{\text{PC}[39:2], 2'b00\} \quad (\text{Eq. 3.2})$$

---

## 3.3 Instruction Decode Unit (`rv_decode`) & Register File (`rv_regfile`)

```
+-------------------------------------------------------------------------------------------------------+
| Module: backend/rv_decode/rv_decode.v | Subsystem: Core Pipeline Stage 2 (Decode & Operands)          |
| Registers: 32 x 64-bit GPRs (rv_regfile)| Bypass: Internal Write-to-Read Bypass Forwarding             |
| Decoded Formats: R, I, S, B, U, J     | Verification: tb_rv_decode.v, Z3 SMT-BMC (25 Cycles Passed)   |
+-------------------------------------------------------------------------------------------------------+
```


<div class="cad-figure">
  <img src="figures/fig_03_03_decode_regfile.svg" alt="Figure 3-3: Instruction Decode, Dual-Bank Integer Register File, and Immediate Extraction" />
  <div class="cad-caption"><strong>Figure 3-3.</strong> Instruction Decode, Dual-Bank Integer Register File, and Immediate Extraction</div>
</div>
</div>

### 1. Architectural Register File Specifications
- **Register Count**: 32 general-purpose registers ($x0$ to $x31$) of 64 bits each.
- **Port Geometry**: Dual asynchronous combinational read ports (`rs1_addr`, `rs2_addr`) and a single clocked synchronous write port (`wb_rd`, `wb_data`, `wb_we`).
- **Hardwired Zero**: Register $x0$ is hardwired to `64'h0`. Writes to $x0$ are silently ignored.
- **Internal Forwarding**: If write stage addresses the register currently read during the same clock cycle, write data bypasses immediately to the read outputs, guaranteeing zero stale-read bubbles.

### 2. Immediate Constant Generation
| Type | Instructions | Bitfield Assembly in Hardware |
| :---: | :--- | :--- |
| **I-Type** | Loads, `ADDI`, `SLTI`, `ANDI`, `JALR` | `imm[63:0] = {{52{instr[31]}}, instr[31:20]}` |
| **S-Type** | Stores (`SB`, `SH`, `SW`, `SD`) | `imm[63:0] = {{52{instr[31]}}, instr[31:25], instr[11:7]}` |
| **B-Type** | Branches (`BEQ`, `BNE`, `BLT`, etc.) | `imm[63:0] = {{51{instr[31]}}, instr[31], instr[7], instr[30:25], instr[11:8], 1'b0}` |
| **U-Type** | `LUI`, `AUIPC` | `imm[63:0] = {{32{instr[31]}}, instr[31:12], 12'b0}` |
| **J-Type** | `JAL` | `imm[63:0] = {{43{instr[31]}}, instr[31], instr[19:12], instr[20], instr[30:21], 1'b0}` |

---

## 3.4 Execution Unit (`rv_execute`), ALU & Arithmetic Datapath

```
+-------------------------------------------------------------------------------------------------------+
| Module: backend/rv_execute/rv_execute.v| Subsystem: Core Pipeline Stage 3 (Arithmetic & Branch)       |
| ALU: 64-bit Unified Adder & Shifter   | Acceleration: Radix-4 Booth Multiplier & Restoring Divider    |
| Forwarding: 3-Level Operand Bypass    | Verification: tb_rv_execute.v, tb_rv_alu.v (100% Pass)        |
+-------------------------------------------------------------------------------------------------------+
```


<div class="cad-figure">
  <img src="figures/fig_03_04_alu_datapath.svg" alt="Figure 3-4: 64-Bit Integer ALU Datapath, Trapezoidal Operand Selectors, and Sub-Execution Units (Ref: TI TMS320C6454 Fig 2-1)" />
  <div class="cad-caption"><strong>Figure 3-4.</strong> 64-Bit Integer ALU Datapath, Trapezoidal Operand Selectors, and Sub-Execution Units (Ref: TI TMS320C6454 Fig 2-1)</div>
</div>
</div>

### 1. 64-bit ALU Operations & Word Semantics
The ALU completes integer arithmetic, comparison, and shift operations in 1 combinational clock cycle. For RV64I word operations (`ADDW`, `SUBW`, `SLLW`, `SRLW`, `SRAW`), the result is sign-extended from bit 31:
$$\text{Result}_W = \{\{32\{\text{Result}[31]\}\}, \text{Result}[31:0]\} \quad (\text{Eq. 3.3})$$

### 2. Branch Condition Evaluation Table
| Instruction | Branch Condition in Hardware | Redirect Action |
| :--- | :--- | :--- |
| `BEQ` | `src1 == src2` | Assert `branch_taken`, `branch_target = pc + imm` |
| `BNE` | `src1 != src2` | Assert `branch_taken`, `branch_target = pc + imm` |
| `BLT` | `$signed(src1) < $signed(src2)` | Assert `branch_taken`, `branch_target = pc + imm` |
| `BGE` | `$signed(src1) >= $signed(src2)` | Assert `branch_taken`, `branch_target = pc + imm` |
| `BLTU` | `src1 < src2` (Unsigned) | Assert `branch_taken`, `branch_target = pc + imm` |
| `BGEU` | `src1 >= src2` (Unsigned) | Assert `branch_taken`, `branch_target = pc + imm` |

---

## 3.5 Radix-4 Multiplier & 64-Cycle Restoring Divider

```
+-------------------------------------------------------------------------------------------------------+
| Subsystem: M-Extension Arithmetic Accelerator (rv_multiplier.v & rv_divider.v)                        |
| Multiplier Latency: 3 Pipelined Cycles| Divider Latency: 1 to 64 Serial Cycles (Early-Exit Optimized) |
| Architecture: Radix-4 Booth / Wallace | Verification: tb_rv_multiplier.v, tb_rv_divider.v (100% Pass) |
+-------------------------------------------------------------------------------------------------------+
```


<div class="cad-figure">
  <img src="figures/fig_03_05_mult_div_datapath.svg" alt="Figure 3-5: Radix-4 Booth Multiplier Tree and 64-Cycle Restoring Divider Architecture" />
  <div class="cad-caption"><strong>Figure 3-5.</strong> Radix-4 Booth Multiplier Tree and 64-Cycle Restoring Divider Architecture</div>
</div>
</div>

### Instruction Timing & Cycle Latency Table (NEORV32 Pattern)
| Instruction Group | Specific Opcodes | Execution Cycles | IPC Impact & Pipeline Handling |
| :--- | :--- | :---: | :--- |
| **Integer ALU** | `ADD`, `SUB`, `AND`, `OR`, `XOR`, `SLT`, `SLTU` | 1 | Single-cycle throughput (IPC = 1.0) |
| **Word ALU** | `ADDIW`, `ADDW`, `SUBW`, `SLLW`, `SRLW`, `SRAW` | 1 | Single-cycle throughput (IPC = 1.0) |
| **Shifts** | `SLL`, `SRL`, `SRA`, `SLLI`, `SRLI`, `SRAI` | 1 | Combinational barrel shifter |
| **Multiply** | `MUL`, `MULW` (Lower 64/32 bits) | 3 | Pipelined Radix-4 Booth multiplier |
| **Multiply High** | `MULH`, `MULHSU`, `MULHU` (Upper 64 bits) | 3 | Full 128-bit product generation |
| **Divide (Normal)**| `DIV`, `DIVU`, `DIVW`, `DIVUW` | 64 | Bit-serial restoring shift loop |
| **Divide (Zero)** | `DIV(U) X, 0` -> Returns `-1` | 1 | Early-exit zero detection bypass |
| **Divide (Ovf)** | `DIV -2^63, -1` -> Returns `-2^63` | 1 | Early-exit signed overflow bypass |
| **Remainder** | `REM`, `REMU`, `REMW`, `REMUW` | 1 to 64 | Early-exit (1 cyc) / Full divide (64 cyc) |
| **AXI Load/Store**| `LB`, `LH`, `LW`, `LD`, `SB`, `SH`, `SW`, `SD` | $\ge 2$ | Single-beat AXI4 bus latency + wait states |

---

## 3.6 Memory Stage (`rv_mem`) & Architectural Writeback (`rv_writeback`)

```
+-------------------------------------------------------------------------------------------------------+
| Module: backend/rv_mem/rv_mem.v       | Subsystem: Core Pipeline Stage 4 (Data Memory Access)         |
| Load Alignments: Byte, Half, Word, Dword| Store Enables: 8-bit Byte Strobes (wstrb[7:0])              |
| Writeback: rv_writeback.v             | Verification: tb_rv_mem.v, tb_rv_writeback.v (100% Pass)      |
+-------------------------------------------------------------------------------------------------------+
```

### 1. Memory Stage (`rv_mem.v`)
- **Load Formatting**: Extracts data from the 64-bit bus word lane based on address bits `alu_result[2:0]`:
  - `LB` / `LBU`: Extracts byte, sign- or zero-extends to 64 bits.
  - `LH` / `LHU`: Extracts 16-bit halfword, sign- or zero-extends to 64 bits.
  - `LW` / `LWU`: Extracts 32-bit word, sign- or zero-extends to 64 bits.
  - `LD`: Transmits full 64-bit doubleword directly.
- **Store Formatting**: Generates 8-bit write strobes (`dmem_wstrb[7:0]`):
  $$\text{wstrb}_{\text{Byte}} = 8'\text{h01} \ll \text{addr}[2:0], \quad \text{wstrb}_{\text{Half}} = 8'\text{h03} \ll \text{addr}[2:0]$$
  $$\text{wstrb}_{\text{Word}} = 8'\text{h0F} \ll \text{addr}[2:0], \quad \text{wstrb}_{\text{Double}} = 8'\text{hFF}$$

### 2. Writeback Stage (`rv_writeback.v`)
- Commits results into `rv_regfile` on clock rising edge when `reg_write = 1` and `rd != 5'd0`.
- Broadcasts the Writeback commit bus to the forwarding networks.

---

## 3.7 Data Forwarding Networks & Hazard Interlock Resolution

```
+-------------------------------------------------------------------------------------------------------+
| Subsystem: Hazard Interlock & RAW Operand Bypass Networks (rv_execute.v)                              |
| Bypass Depths: Distance 1 (EX), Distance 2 (MEM), Distance 3 (WB)                                     |
| Load-Use Stall Penalty: 1 Pipeline Bubble                                                             |
+-------------------------------------------------------------------------------------------------------+
```


<div class="cad-figure">
  <img src="figures/fig_03_06_forwarding_hazard.svg" alt="Figure 3-6: Three-Level Bypass Multiplexing Topology, Load-Use Stall, and Flush Arbitration" />
  <div class="cad-caption"><strong>Figure 3-6.</strong> Three-Level Bypass Multiplexing Topology, Load-Use Stall, and Flush Arbitration</div>
</div>
</div>

### Mathematical Formulation of Forwarding Logic
1. **Distance 1 Forwarding (EX-to-EX)**:
   $$\text{FwdA}_{\text{EX}} = (\text{ex\_rd} == \text{id\_rs1}) \land \text{ex\_regwrite} \land (\text{ex\_rd} \ne 0) \land \neg \text{ex\_is\_load} \quad (\text{Eq. 3.4})$$
2. **Distance 2 Forwarding (MEM-to-EX)**:
   $$\text{FwdA}_{\text{MEM}} = (\text{mem\_rd} == \text{id\_rs1}) \land \text{mem\_regwrite} \land (\text{mem\_rd} \ne 0) \quad (\text{Eq. 3.5})$$
3. **Distance 3 Forwarding (WB-to-EX)**:
   $$\text{FwdA}_{\text{WB}} = (\text{wb\_rd} == \text{id\_rs1}) \land \text{wb\_regwrite} \land (\text{wb\_rd} \ne 0) \quad (\text{Eq. 3.6})$$

---

## 3.8 Privileged Control & Status Register Unit (`rv_csr`)

```
+-------------------------------------------------------------------------------------------------------+
| Module: backend/rv_csr/rv_csr.v       | Subsystem: RISC-V Privileged Architecture (M-Mode & S-Mode)   |
| MISA Register: 64'h8000000000001100   | Atomic Ops: CSRRW, CSRRS, CSRRC, CSRRWI, CSRRSI, CSRRCI       |
| Trap Redirection: mtvec Base Latch    | Verification: tb_rv_csr.v (100% Pass)                         |
+-------------------------------------------------------------------------------------------------------+
```

### Complete Privileged CSR Register Map
| Address | Register Name | Access | Reset Value | Implemented Bitfields & Functional Description |
| :---: | :--- | :---: | :---: | :--- |
| `0x300` | `mstatus` | R/W | `64'h0` | Machine Status: `MIE` (bit 3), `MPIE` (bit 7), `MPP` (bits 12:11). |
| `0x301` | `misa` | R/O | `64'h8000000000001100` | Hardwired ISA identifier: Base RV64, Extensions `I` (bit 8) and `M` (bit 12). |
| `0x304` | `mie` | R/W | `64'h0` | Interrupt Enable: `MEIE` (bit 11), `MTIE` (bit 7), `MSIE` (bit 3). |
| `0x305` | `mtvec` | R/W | `64'h0` | Machine Trap Vector Base: `BASE[63:2]`, `MODE[1:0]` (0=Direct, 1=Vectored). |
| `0x340` | `mscratch`| R/W | `64'h0` | 64-bit Scratchpad register dedicated for trap handler context saving. |
| `0x341` | `mepc` | R/W | `64'h0` | Machine Exception PC: Preserves return PC upon trap entry. |
| `0x342` | `mcause` | R/W | `64'h0` | Trap Cause Code: `Interrupt` flag (bit 63) and `Exception Code` (bits 62:0). |
| `0x343` | `mtval` | R/W | `64'h0` | Machine Trap Value: Latches faulting address or malformed instruction. |
| `0x344` | `mip` | R/O | `64'h0` | Machine Interrupt Pending: `MEIP` (from PLIC), `MTIP` (from RTC), `MSIP` (soft). |
| `0xF14` | `mhartid` | R/O | `HART_ID` | Hardware Thread ID: Hardwired to parameter `HART_ID` (0..4). |

### Atomic CSR Instructions
- `CSRRW` (Atomic Read/Write): Atomically reads current CSR value into $rd$ and writes new value from $rs1$.
- `CSRRS` (Atomic Read & Set): Atomically reads CSR into $rd$ and sets bits where $rs1 = 1$.
- `CSRRC` (Atomic Read & Clear): Atomically reads CSR into $rd$ and clears bits where $rs1 = 1$.
- Immediate Variants (`CSRRWI`, `CSRRSI`, `CSRRCI`): Utilize 5-bit zero-extended field `uimm[4:0]`.
