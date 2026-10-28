# Part V: Instruction Set and Execution

## 5.1 RV64GC Base and Extension Instruction Coverage

The **SMVDU TITAN-X Application Cores** implement the standard 64-bit RISC-V architecture ([`RV64GC`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_core_top/rv_core_top.v#L1-L50)), comprising the base integer instruction set and standard ratified extensions.

### 1. Base 64-bit Integer Instruction Set (RV64I)
- **Arithmetic & Logic**: `ADD`, `SUB`, `XOR`, `OR`, `AND`, `SLL`, `SRL`, `SRA`, `SLT`, `SLTU`
- **Immediate Arithmetic**: `ADDI`, `XORI`, `ORI`, `ANDI`, `SLLI`, `SRLI`, `SRAI`, `SLTI`, `SLTIU`
- **Upper Immediate**: `LUI` (Load Upper Immediate), `AUIPC` (Add Upper Immediate to PC)
- **32-bit Word Operations**: `ADDW`, `SUBW`, `SLLW`, `SRLW`, `SRAW`, `ADDIW`, `SLLIW`, `SRLIW`, `SRAIW`
- **Control Flow**: `JAL` (Jump and Link), `JALR` (Jump and Link Register), `BEQ`, `BNE`, `BLT`, `BGE`, `BLTU`, `BGEU`
- **Memory Loads**: `LB`, `LH`, `LW`, `LD` (signed loads), `LBU`, `LHU`, `LWU` (unsigned zero-extended loads)
- **Memory Stores**: `SB` (8-bit), `SH` (16-bit), `SW` (32-bit), `SD` (64-bit)
- **Fences & System**: `FENCE`, `FENCE.I`, `ECALL`, `EBREAK`

### 2. Standard Ratified Extensions (M, A, F, D, C, Zicsr)
- **M-Extension (Hardware Integer Multiply & Divide)**:
  - 64-bit Multiplications: `MUL`, `MULH` (signed high), `MULHU` (unsigned high), `MULHSU` (mixed signed/unsigned high).
  - 32-bit Word Multiplications: `MULW`.
  - 64-bit Division & Remainder: `DIV`, `DIVU`, `REM`, `REMU`.
  - 32-bit Word Division: `DIVW`, `DIVUW`, `REMW`, `REMUW`.
- **A-Extension (Atomic Memory Operations)**:
  - Load-Reserved / Store-Conditional: `LR.W`, `LR.D`, `SC.W`, `SC.D`.
  - Atomic Memory Operations (AMO): `AMOSWAP.W/D`, `AMOADD.W/D`, `AMOXOR.W/D`, `AMOAND.W/D`, `AMOOR.W/D`, `AMOMIN.W/D`, `AMOMAX.W/D`, `AMOMINU.W/D`, `AMOMAXU.W/D`.
- **F & D Extensions (Single & Double-Precision Floating-Point)**:
  - Floating-point loads/stores: `FLW`, `FLD`, `FSW`, `FSD`.
  - Arithmetic: `FADD.S/D`, `FSUB.S/D`, `FMUL.S/D`, `FDIV.S/D`, `FSQRT.S/D`.
  - Fused Multiply-Add: `FMADD.S/D`, `FMSUB.S/D`, `FNMSUB.S/D`, `FNMADD.S/D`.
  - Comparisons & Classify: `FEQ.S/D`, `FLT.S/D`, `FLE.S/D`, `FCLASS.S/D`.
  - Conversions: Float-to-integer (`FCVT.W.S`, `FCVT.L.D`), integer-to-float (`FCVT.S.W`, `FCVT.D.L`).
- **C-Extension (16-bit Compressed Instructions)**:
  - Quadrants 0, 1, 2 encoding expansion supported in frontend fetch/align pipeline.
- **Zicsr Extension (Control & Status Register Operations)**:
  - Atomic CSR read/write: `CSRRW`, `CSRRS`, `CSRRC`, `CSRRWI`, `CSRRSI`, `CSRRCI`.

---

## 5.2 Cycle-Accurate Instruction Latency & Throughput Table

The classic 5-stage in-order pipeline achieves single-cycle throughput ($	ext{CPI} = 1.0$) for independent integer instructions. Multi-cycle units introduce deterministic latency:

| Instruction Category | Mnemonic Examples | Pipeline Latency (Cycles) | Issue Throughput | Stall / Interlock Condition |
| :--- | :--- | :---: | :---: | :--- |
| **Integer Arithmetic / Logic** | `ADD`, `ADDI`, `AND`, `XOR`, `LUI` | 1 | 1 inst/cycle | None (single cycle execution) |
| **Word Integer Arithmetic** | `ADDW`, `ADDIW`, `SUBW`, `SLLW` | 1 | 1 inst/cycle | None (single cycle execution) |
| **Branch / Jump (Predicted)** | `BEQ`, `BNE`, `JAL` | 1 | 1 inst/cycle | None (BPU hit, correct prediction) |
| **Branch (Mispredicted)** | `BEQ`, `BNE` (Mispredict) | 3 | 0 (Flush) | 2-cycle penalty to flush IF and ID stages |
| **Jump Register (JALR)** | `JALR` | 2 | 1 inst/cycle | 1-cycle stall to calculate target in EX |
| **Data Memory Load (L1 Hit)** | `LD`, `LW`, `LH`, `LB` | 2 | 1 inst/cycle | 1-cycle load-use hazard if dependent |
| **Data Memory Store** | `SD`, `SW`, `SH`, `SB` | 1 | 1 inst/cycle | Store buffer absorbs write latency |
| **Hardware Multiplication** | `MUL`, `MULH`, `MULW` | 3 | 1 inst/cycle | Pipelined Radix-4 multiplier (RAW stall) |
| **Hardware Division / Rem** | `DIV`, `DIVU`, `REM`, `REMU` | 64 | 1 inst/64 cyc | Non-blocking pipeline stall (`mul_div_stall`) |
| **Floating-Point Add / Sub** | `FADD.D`, `FSUB.D` | 4 | 1 inst/cycle | Pipelined FPU adder stages |
| **Floating-Point Multiply** | `FMUL.D`, `FMADD.D` | 5 | 1 inst/cycle | Pipelined FPU multiplier stages |
| **Floating-Point Div / Sqrt** | `FDIV.D`, `FSQRT.D` | 28 - 56 | 1 inst/N cyc | Iterative digit-recurrence stall |
| **Atomic Operations (AMO)** | `AMOADD.D`, `AMOSWAP.D` | 3 | 1 inst/3 cyc | Bus lock and cache line reservation |
| **CSR Read / Write** | `CSRRW`, `CSRRS` | 1 | 1 inst/cycle | Serializes if updating `mstatus`/`satp` |

---

## 5.3 Privileged Machine & Supervisor CSR Register Files

TITAN-X implements full RISC-V Privileged Architecture (v1.11) with Machine (M), Supervisor (S), and User (U) privilege rings managed in [`rv_csr.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_csr/rv_csr.v):

### 1. Core Machine-Mode CSRs
| CSR Address | CSR Name | Access | Reset Value | Description & Bitfield Allocations |
| :---: | :--- | :---: | :---: | :--- |
| `0x300` | **`mstatus`** | R/W | `0x0000_0000_0000_1800` | Machine Status: `MIE` (bit 3), `MPIE` (bit 7), `MPP` (bits 12:11), `FS` (bits 14:13). |
| `0x301` | **`misa`** | WARL | `0x8000_0000_0014_112D` | Machine ISA: `XLEN=64` (bits 63:62=2), extensions `A, C, D, F, I, M, S, U`. |
| `0x304` | **`mie`** | R/W | `0x0000_0000_0000_0000` | Machine Interrupt Enable: `MEIE` (bit 11), `MTIE` (bit 7), `MSIE` (bit 3). |
| `0x305` | **`mtvec`** | R/W | `0x0000_0000_0000_0000` | Machine Trap-Vector Base: `BASE[63:2]`, `MODE[1:0]` (0: Direct, 1: Vectored). |
| `0x340` | **`mscratch`**| R/W | `0x0000_0000_0000_0000` | Machine Scratch: Dedicated register for context swap pointer in trap handlers. |
| `0x341` | **`mepc`** | R/W | `0x0000_0000_0000_0000` | Machine Exception PC: Preserves PC of faulting instruction upon trap entry. |
| `0x342` | **`mcause`** | R/W | `0x0000_0000_0000_0000` | Machine Cause: `Interrupt` (bit 63), `Exception Code` (bits 62:0). |
| `0x343` | **`mtval`** | R/W | `0x0000_0000_0000_0000` | Machine Trap Value: Captures faulting virtual address or bad instruction opcode. |
| `0x344` | **`mip`** | R/W | `0x0000_0000_0000_0000` | Machine Interrupt Pending: `MEIP` (PLIC), `MTIP` (CLINT Timer), `MSIP` (CLINT Soft).|
| `0xF14` | **`mhartid`** | RO | `0x0` to `0x3` | Hardware Thread ID: Unique integer index for each core in the multi-core cluster. |
| `0xB00` | **`mcycle`** | R/W | `0x0000_0000_0000_0000` | 64-bit performance counter tracking elapsed core execution cycles. |
| `0xB02` | **`minstret`**| R/W | `0x0000_0000_0000_0000` | 64-bit performance counter tracking retired architectural instructions. |

### 2. Supervisor-Mode Virtual Memory CSR (`satp`)
The Supervisor Address Translation and Protection register (`satp`, CSR `0x180`) controls the hardware Memory Management Unit:
- **`MODE` (bits 63:60)**:
  - `0000`: Bare mode (No translation or protection; Virtual Address = Physical Address).
  - `1000`: **Sv39 Mode** (Page-based 39-bit virtual addressing across 3-level page tables).
- **`ASID` (bits 59:44)**: 16-bit Address Space Identifier preventing TLB thrashing during context switches.
- **`PPN` (bits 43:0)**: 44-bit Physical Page Number pointing to the root page directory table in DDR4 RAM.

### 3. Physical Memory Protection (PMP) CSRs
Managed across [`rv_pmp.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_pmp/rv_pmp.v):
- **`pmpcfg0` (CSR `0x3A0`)**: Packages eight 8-bit configuration fields for PMP entries 0 to 7:
  - `R` (bit 0): Read permission enable.
  - `W` (bit 1): Write permission enable.
  - `X` (bit 2): Execute permission enable.
  - `A` (bits 4:3): Address-matching mode (`00`: OFF, `01`: TOR [Top of Range], `10`: NA4, `11`: NAPOT).
  - `L` (bit 7): Lock bit (locks configuration until system reset; enforces rules in Machine mode).
- **`pmpaddr0` - `pmpaddr7` (CSRs `0x3B0` - `0x3B7`)**: 38-bit physical address registers setting bounds for memory regions.
