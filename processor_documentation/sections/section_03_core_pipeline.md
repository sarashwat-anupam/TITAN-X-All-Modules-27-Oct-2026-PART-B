# Part III: CPU Core Architecture & Pipeline Execution

## 3.1 5-Stage In-Order Pipeline Organization (`rv_core_top`)

The primary computational engine of the SMVDU TITAN-X SoC is the 64-bit application core implemented in [`backend/rv_core_top/rv_core_top.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_core_top/rv_core_top.v). The core implements an in-order, single-issue, five-stage classic RISC pipeline:

```mermaid
flowchart LR
    subgraph Stage1["1. Fetch (IF)"]
        Fetch["rv_fetch<br/>PC Generation<br/>AXI4-Lite Master"]
    end
    subgraph Stage2["2. Decode (ID)"]
        Decode["rv_decode<br/>Instruction Parse<br/>rv_regfile (32x64)"]
    end
    subgraph Stage3["3. Execute (EX)"]
        Execute["rv_execute<br/>64-bit ALU<br/>Radix-4 Multiplier<br/>64-cycle Divider"]
    end
    subgraph Stage4["4. Memory (MEM)"]
        Memory["rv_mem<br/>Load/Store Align<br/>AXI4-Lite Master"]
    end
    subgraph Stage5["5. Writeback (WB)"]
        Writeback["rv_writeback<br/>GPR Commit<br/>Forwarding Gen"]
    end

    Fetch -->|fe_pc, fe_instr| Decode
    Decode -->|de_rs1, de_rs2, imm| Execute
    Execute -->|ex_alures, ex_rs2| Memory
    Memory -->|mem_result, mem_rd| Writeback
    Writeback -->|wb_data, wb_rd, wb_we| Decode

    Execute -.->|fwd_ex_data (Dist 1)| Execute
    Memory -.->|fwd_mem_data (Dist 2)| Execute
    Writeback -.->|fwd_wb_data (Dist 3)| Execute

    Execute -->|branch_taken, branch_target| Fetch
```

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

```mermaid
flowchart TB
    subgraph Regfile["rv_regfile (32 x 64-bit Architectural Registers)"]
        direction TB
        subgraph WritePort["Synchronous Write Port"]
            WB_IN["wb_we, wb_rd[4:0], wb_data[63:0]<br/>(Active at posedge clk)"]
            X0_CHECK{"wb_rd == 5'd0?"}
            ARRAY["32 x 64-bit Register Array<br/>(regs[1] .. regs[31])"]
            ZERO["x0 Tied Statically to 64'h0"]
        end

        subgraph ReadPorts["Dual Asynchronous Read Ports with Internal Bypass"]
            direction LR
            subgraph Port1["Read Port 1 (RS1)"]
                RS1_ADDR["rs1_addr[4:0]"]
                BYP1{"rs1_addr == wb_rd<br/>&& wb_we && wb_rd != 0?"}
                RS1_OUT["rs1_data[63:0]<br/>(Bypasses wb_data in same cycle)"]
            end
            subgraph Port2["Read Port 2 (RS2)"]
                RS2_ADDR["rs2_addr[4:0]"]
                BYP2{"rs2_addr == wb_rd<br/>&& wb_we && wb_rd != 0?"}
                RS2_OUT["rs2_data[63:0]<br/>(Bypasses wb_data in same cycle)"]
            end
        end
    end

    WB_IN --> X0_CHECK
    X0_CHECK -- "No (rd != 0)" --> ARRAY
    X0_CHECK -- "Yes (rd == 0)" --> ZERO

    ARRAY --> BYP1
    ARRAY --> BYP2
    WB_IN -.->|Internal Write-Through Bypass| BYP1
    WB_IN -.->|Internal Write-Through Bypass| BYP2
    RS1_ADDR --> BYP1
    RS2_ADDR --> BYP2
    BYP1 --> RS1_OUT
    BYP2 --> RS2_OUT
```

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

```mermaid
flowchart TB
    subgraph ALU_Datapath["64-bit Integer Execution Datapath"]
        OpA_Mux["Operand A Selection Mux<br/>(Reg RS1, PC, Forward MEM, Forward WB)"]
        OpB_Mux["Operand B Selection Mux<br/>(Reg RS2, Immediate, Forward MEM, Forward WB)"]
        
        AdderSub["64-bit Adder / Subtractor<br/>(ADD, SUB, ADDW, SUBW)"]
        Shifter["64-bit Barrel Shifter<br/>(SLL, SRL, SRA, SLLW, SRLW, SRAW)"]
        Logic["Bitwise Logic Block<br/>(AND, OR, XOR)"]
        Comparator["Set-Less-Than Comparator<br/>(SLT, SLTU)"]
        BranchComp["Branch Resolution Logic<br/>(BEQ, BNE, BLT, BGE, BLTU, BGEU)"]
        
        OutMux["ALU Result Output Mux<br/>(Controls 64-bit / 32-bit Sign Ext)"]
    end

    OpA_Mux --> AdderSub
    OpB_Mux --> AdderSub
    OpA_Mux --> Shifter
    OpB_Mux --> Shifter
    OpA_Mux --> Logic
    OpB_Mux --> Logic
    OpA_Mux --> Comparator
    OpB_Mux --> Comparator
    OpA_Mux --> BranchComp
    OpB_Mux --> BranchComp

    AdderSub --> OutMux
    Shifter --> OutMux
    Logic --> OutMux
    Comparator --> OutMux
    OutMux --> alu_result
    BranchComp --> branch_taken
```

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

```mermaid
flowchart TB
    subgraph M_Extension["M-Extension Multicycle Arithmetic Subsystem"]
        direction TB
        subgraph FSM_CTRL["Decoupled Multicycle Controller (mx_state)"]
            direction LR
            IDLE["MX_IDLE<br/>(Awaiting MUL / DIV Op)"]
            MUL_RUN["MX_MUL<br/>(3 Pipelined Cycles)"]
            DIV_RUN["MX_DIV<br/>(64 Serial Cycles)"]
            DONE["MX_DONE<br/>(Asserts stall_req Deassertion)"]
        end

        subgraph Multiplier["Radix-4 Booth Multiplier (rv_multiplier.v)"]
            direction TB
            BOOTH["Radix-4 Booth Recoder<br/>(Encodes 32 Groups of {-2, -1, 0, +1, +2})"]
            PP_TREE["Partial Product Accumulation Tree<br/>(32 64-bit Sign-Extended Sums)"]
            MUL_RES["Product Register [127:0]<br/>(MUL: [63:0], MULH/SU/U: [127:64])"]
        end

        subgraph Divider["64-Cycle Restoring Divider (rv_divider.v)"]
            direction TB
            PRE_CHECK{"Divisor == 0 OR<br/>Overflow (-2^63 / -1)?"}
            QUICK_EXIT["Early-Exit Bypass<br/>(1-Cycle Result Commit)"]
            RESTORE_LOOP["Bit-Serial Restoring Iteration Loop<br/>(64 Cycles: Left Shift, Subtract, Restore)"]
            DIV_RES["Quotient & Remainder Registers<br/>(DIV: Quotient, REM: Remainder)"]
        end
    end

    IDLE -- "is_mul" --> MUL_RUN
    IDLE -- "is_div" --> DIV_RUN
    MUL_RUN --> BOOTH --> PP_TREE --> MUL_RES --> DONE
    DIV_RUN --> PRE_CHECK
    PRE_CHECK -- "Yes" --> QUICK_EXIT --> DONE
    PRE_CHECK -- "No" --> RESTORE_LOOP --> DIV_RES --> DONE
    DONE --> IDLE
```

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

```mermaid
flowchart TB
    subgraph ForwardingNetwork["Pipeline RAW Dependency Bypass & Interlock Topology"]
        direction TB
        subgraph Stages["Pipeline Execution Sequence"]
            direction LR
            ID_STAGE["Decode Stage (ID)<br/>rs1_addr, rs2_addr<br/>Load-Use Hazard Detect"]
            EX_STAGE["Execute Stage (EX)<br/>Operand Mux A & B<br/>ALU / Multiplier / Divider"]
            MEM_STAGE["Memory Stage (MEM)<br/>mem_rd, mem_result<br/>AXI4 Data Bus Master"]
            WB_STAGE["Writeback Stage (WB)<br/>wb_rd, wb_data<br/>Register File Commit"]
        end

        subgraph HazardLogic["Hazard Detection & Forwarding Comparators"]
            direction LR
            D1["Distance 1 (EX-to-EX)<br/>ex_rd == id_rs1/rs2<br/>ex_regwrite = 1"]
            D2["Distance 2 (MEM-to-EX)<br/>mem_rd == id_rs1/rs2<br/>mem_regwrite = 1"]
            D3["Distance 3 (WB-to-EX)<br/>wb_rd == id_rs1/rs2<br/>wb_regwrite = 1"]
            LU_STALL["Load-Use Hazard<br/>ex_is_load && (ex_rd == id_rs1/rs2)<br/><b>Inject 1-Cycle Stall Bubble</b>"]
        end
    end

    ID_STAGE -->|Operands| EX_STAGE
    EX_STAGE -->|ALU Result| MEM_STAGE
    MEM_STAGE -->|Mem Data| WB_STAGE

    EX_STAGE -.->|fwd_ex_data (Dist 1)| D1
    MEM_STAGE -.->|fwd_mem_data (Dist 2)| D2
    WB_STAGE -.->|fwd_wb_data (Dist 3)| D3

    D1 ==>|Bypass Op A/B| EX_STAGE
    D2 ==>|Bypass Op A/B| EX_STAGE
    D3 ==>|Bypass Op A/B| EX_STAGE

    LU_STALL ==>|Freeze PC & IF/ID, Flush ID/EX| ID_STAGE
```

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
