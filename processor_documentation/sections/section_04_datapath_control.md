# Part IV: Datapath and Control-Path Architecture

## 4.1 64-bit Integer ALU & Arithmetic Datapath

The execution datapath in [`rv_execute.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_execute/rv_execute.v) is centered around a 64-bit high-speed arithmetic and logic unit (ALU). Operands are dynamically selected via forwarding bypass logic, and results are computed in single-cycle combinational paths for standard arithmetic, logical, and comparison instructions.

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

### 1. 64-bit and 32-bit (Word) Operation Support
The ALU natively executes both 64-bit base integer instructions and 32-bit Word operations (`*W` opcodes defined in RV64I):
- For standard 64-bit operations, the full 64-bit result of the adder or shifter is passed directly to the memory and writeback stages.
- For 32-bit word operations (`ADDW`, `SUBW`, `SLLW`, `SRLW`, `SRAW`), the lower 32 bits of the computation are sign-extended across bits `[63:32]`:
  $$	ext{Result}_{W} = \{\{32\{	ext{Result}[31]\}\}, 	ext{Result}[31:0]\}$$

---

## 4.2 Barrel Shifter & Multi-Cycle Multiply/Divide Logic

### 1. 64-bit Logarithmic Barrel Shifter
Logical and arithmetic shift operations (`SLL`, `SRL`, `SRA`) are processed in a single cycle using a 6-stage logarithmic multiplexer network. For 64-bit shifts, the shift amount is determined by `op_b[5:0]` (0 to 63 positions). For word shifts (`*W`), the shift amount is clamped to `op_b[4:0]` (0 to 31 positions), with arithmetic shifts preserving bit 31 as the sign bit.

### 2. Multiplier Architecture (Radix-4, 3 Cycles)
Multiplication operations (`MUL`, `MULH`, `MULHU`, `MULHSU`, `MULW`) are executed in a dedicated 3-stage pipelined multiplier:
- **Cycle 1 (Partial Products)**: Booth radix-4 recoding generates partial products from 64-bit multiplicand and multiplier.
- **Cycle 2 (Carry-Save Accumulation)**: High-speed Wallace tree carry-save adders reduce partial products to sum and carry vectors.
- **Cycle 3 (Final Addition & Formats)**: 128-bit carry-propagate adder generates the final 128-bit product `prod[127:0]`:
  - `MUL`: Returns lower 64 bits `prod_ss[63:0]`.
  - `MULH`: Returns signed upper 64 bits `prod_ss[127:64]`.
  - `MULHU`: Returns unsigned upper 64 bits `prod_uu[127:64]`.
  - `MULHSU`: Returns signed/unsigned upper 64 bits `prod_su[127:64]`.

### 3. Restoring Divider Architecture (64 Cycles)
Division and remainder operations (`DIV`, `DIVU`, `REM`, `REMU`, `DIVW`, `REMW`) use an iterative restoring subtractor:
- **Handshake & Stalls**: When a division instruction enters the EX stage, the divider asserts `mul_div_stall`, freezing PC generation and instruction decoding.
- **Iteration**: The engine shifts the 128-bit accumulator left by 1 bit per cycle, subtracts the divisor, and restores the remainder if the subtraction is negative.
- **Corner Case Invariants**:
  - Division by zero ($x / 0$): Returns $-1$ (`64hFFFF_FFFF_FFFF_FFFF`); remainder ($x \pmod 0$) returns $x$.
  - Signed overflow ($	ext{INT\_MIN} / -1$): Returns $	ext{INT\_MIN}$ without raising an architectural exception, in strict compliance with the RISC-V privileged specification.

---

## 4.3 Double-Precision IEEE 754 Floating-Point Datapath

Floating-point execution is offloaded to [`rv_fpu.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_fpu/rv_fpu.v), providing hardware acceleration for IEEE 754-2008 single (32-bit F) and double-precision (64-bit D) arithmetic.

```mermaid
flowchart LR
    subgraph FPU_Architecture["IEEE 754 Floating-Point Unit (rv_fpu)"]
        FReg["32x 64-bit FP Register File<br/>(f0 - f31)"]
        FMA["Fused Multiply-Add Engine<br/>(FMADD, FMSUB, NMADD)"]
        FDivSqrt["Iterative FP Div / Sqrt Engine<br/>(Goldschmidt / Newton-Raphson)"]
        FCVT["Integer-FP Conversion<br/>(FCVT.D.W, FCVT.L.D, etc.)"]
        FClass["Classifier & Comparator<br/>(FEQ, FLT, FLE, FCLASS)"]
        FCSR["FP Control & Status Register<br/>(FFLAGS, FRM)"]
    end

    FReg --> FMA
    FReg --> FDivSqrt
    FReg --> FCVT
    FReg --> FClass
    FCSR -.->|Rounding Mode| FMA
    FMA --> fpu_result
    FDivSqrt --> fpu_result
    FCVT --> fpu_result
    FClass --> fpu_result
```

### Supported FP Instructions & Rounding Modes
- **Rounding Modes Supported**: Round to Nearest (RNE, `000`), Round towards Zero (RTZ, `001`), Round Down (RDN, `010`), Round Up (RUP, `011`), and Round to Nearest Tie-Max (RMM, `100`).
- **Fused Multiply-Add (FMA)**: Computes $(A 	imes B) \pm C$ with a single rounding step, avoiding intermediate loss of precision.

---

## 4.4 Instruction Decode Multiplexer Select Truth Tables

The control unit in `rv_decode` generates datapath multiplexer select signals based on instruction format and opcode fields:

| Instruction Class | Example Opcode | ALU Opcode (`alu_op`) | Operand A Select | Operand B Select | RegWrite | MemRead | MemWrite | Branch / Jump |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **R-Type ALU** | `ADD`, `SUB`, `XOR` | `ALU_ADD` / `SUB`... | `RS1_DATA` | `RS2_DATA` | 1 | 0 | 0 | None |
| **I-Type ALU** | `ADDI`, `ANDI`, `SLLI`| `ALU_ADD` / `AND`... | `RS1_DATA` | `IMM_SIGN_EXT`| 1 | 0 | 0 | None |
| **R-Type Word**| `ADDW`, `SUBW` | `ALU_ADD` / `SUB` | `RS1_DATA` | `RS2_DATA` | 1 | 0 | 0 | None |
| **I-Type Word**| `ADDIW`, `SLLIW` | `ALU_ADD` / `SLL` | `RS1_DATA` | `IMM_SIGN_EXT`| 1 | 0 | 0 | None |
| **Load** | `LD`, `LW`, `LB` | `ALU_ADD` (Address) | `RS1_DATA` | `IMM_SIGN_EXT`| 1 (from MEM)| 1 | 0 | None |
| **Store** | `SD`, `SW`, `SB` | `ALU_ADD` (Address) | `RS1_DATA` | `IMM_SIGN_EXT`| 0 | 0 | 1 | None |
| **Branch** | `BEQ`, `BNE`, `BLT` | `ALU_SUB` (Compare) | `RS1_DATA` | `RS2_DATA` | 0 | 0 | 0 | Conditional |
| **Jump (JAL)** | `JAL` | `ALU_ADD` ($PC+4$) | `PC` | `CONST_4` | 1 ($PC+4$) | 0 | 0 | Uncond (PC+Imm)|
| **Jump (JALR)**| `JALR` | `ALU_ADD` ($PC+4$) | `PC` | `CONST_4` | 1 ($PC+4$) | 0 | 0 | Uncond (RS1+Imm)|
| **LUI** | `LUI` | `ALU_COPY_B` | Zero | `IMM_U_TYPE` | 1 | 0 | 0 | None |
| **AUIPC** | `AUIPC` | `ALU_ADD` | `PC` | `IMM_U_TYPE` | 1 | 0 | 0 | None |
| **CSR Ops** | `CSRRW`, `CSRRS` | `ALU_COPY_B` | `RS1_DATA` | `CSR_DATA` | 1 | 0 | 0 | None |
