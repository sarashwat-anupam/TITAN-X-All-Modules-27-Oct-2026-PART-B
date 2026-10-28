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

### Pipeline Datapath Specifications
- **Instruction Set**: RV64IM + Zicsr [RTL-confirmed]. Decodes standard 32-bit RISC-V instructions.
- **Pipeline Depth**: 5 synchronous stages separated by clocked pipeline boundary registers.
- **Clock Domain**: Operates synchronously on `clk` and active-low reset `rst_n`.
- **Memory Decoupling**: Direct, uncached AXI4 single-beat bus interfaces for both instruction fetch and data memory.

---

## 3.2 Instruction Fetch Unit (`rv_fetch`) & AXI4-Lite Handshake

The instruction fetch unit ([`backend/rv_fetch/rv_fetch.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_fetch/rv_fetch.v)) generates sequential instruction addresses, captures branch/trap redirection targets, and issues read requests to the interconnect.

```
       branch_taken
            |
            v
     +--------------+
     |  PC Selector | <--- branch_target (from Execute / CSR)
     +--------------+
            |  next_pc
            v
     +--------------+
     | PC Register  | <--- stall (freezes PC on hazard / memory wait)
     +--------------+
            |  fe_pc
            +-------------------------> pc_out (to Decode)
            |
            v
     +--------------+
     | AXI Aligner  | (Forces [1:0] = 2'b00 for 32-bit word alignment)
     +--------------+
            |
            v  imem_araddr
       [AXI4-Lite AR Channel] -------> imem_arvalid / imem_arready
       [AXI4-Lite R Channel]  <------- imem_rvalid / imem_rdata[31:0]
            |
            v
       instr_out (to Decode)
```

### Fetch Protocol & Timing
1. **Address Phase (`AR`)**: `imem_arvalid` is asserted with `imem_araddr = pc[39:0]`. Parameters are fixed to single-beat transactions: `imem_arlen = 8'h0`, `imem_arsize = 3'd2` (4-byte transfer), and `imem_arburst = 2'b00` (FIXED).
2. **Data Phase (`R`)**: When `imem_rvalid` is returned by the interconnect (e.g. BootROM or DDR4), the 32-bit instruction is latched into `instr_out`, `valid_out` is asserted, and the PC advances to `pc + 4` unless `branch_taken` or `stall` is active.
3. **Pipeline Flush Handling**: Upon an exception or branch redirect (`branch_taken = 1`), in-flight fetch transactions are discarded, and the fetch unit restarts from `branch_target`.

---

## 3.3 Instruction Decode Unit (`rv_decode`) & Register File (`rv_regfile`)

The decode stage ([`backend/rv_decode/rv_decode.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_decode/rv_decode.v)) decomposes 32-bit instruction words into control signals, immediate values, and register file addresses:

### 1. General-Purpose Register File (`rv_regfile`)
- **Capacity**: 32 architectural registers of 64 bits each ($x0$ to $x31$).
- **Port Structure**: Dual asynchronous read ports (`rs1_addr`, `rs2_addr`), single synchronous write port (`wb_rd`, `wb_data`, `wb_we`).
- **Hardwired Zero**: Register $x0$ is hardwired to `64'h0000_0000_0000_0000`. Writes to $x0$ are silently ignored.
- **Internal Forwarding**: If the write stage writes to the same register currently addressed by a read port during the same clock cycle, write data is immediately bypassed to the read output, avoiding 1-cycle stale reads.

### 2. Immediate Generator & Opcode Decoding
The decoder reconstructs 64-bit sign-extended immediates across standard RISC-V instruction types:
- **I-Type**: `imm[63:0] = {{52{instr[31]}}, instr[31:20]}` (Loads, Immediate Arithmetic, JALR)
- **S-Type**: `imm[63:0] = {{52{instr[31]}}, instr[31:25], instr[11:7]}` (Stores)
- **B-Type**: `imm[63:0] = {{51{instr[31]}}, instr[31], instr[7], instr[30:25], instr[11:8], 1'b0}` (Conditional Branches)
- **U-Type**: `imm[63:0] = {{32{instr[31]}}, instr[31:12], 12'b0}` (LUI, AUIPC)
- **J-Type**: `imm[63:0] = {{43{instr[31]}}, instr[31], instr[19:12], instr[20], instr[30:21], 1'b0}` (JAL)

---

## 3.4 Execution Unit (`rv_execute`), ALU & Arithmetic Datapath

The execution stage ([`backend/rv_execute/rv_execute.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_execute/rv_execute.v)) evaluates arithmetic, logical, shift, and branch conditions:

### 1. 64-bit Integer ALU (`rv_alu`)
The ALU evaluates operations in a single combinational cycle:
- **Arithmetic**: ADD, SUB, SLT (signed set-less-than), SLTU (unsigned set-less-than).
- **Bitwise Logic**: AND, OR, XOR.
- **Logarithmic Barrel Shifter**: Logical Left (SLL), Logical Right (SRL), and Arithmetic Right (SRA) shifts across 0 to 63 bit positions.
- **RV64I Word Operations (`*W`)**: For instructions operating on 32-bit words (`ADDIW`, `ADDW`, `SUBW`, `SLLW`, `SRLW`, `SRAW`), the shifter isolates the lower 32 bits, clamps shift amounts to `src2[4:0]`, and sign-extends bit 31 across bits `[63:32]`:
  $$	ext{Result}_W = \{\{32\{	ext{Result}[31]\}\}, 	ext{Result}[31:0]\}$$

### 2. Branch Resolution
Branch condition comparison is evaluated combinational in the Execute stage:
- `BEQ`: `src1 == src2`
- `BNE`: `src1 != src2`
- `BLT`: `$signed(src1) < $signed(src2)`
- `BGE`: `$signed(src1) >= $signed(src2)`
- `BLTU`: `src1 < src2`
- `BGEU`: `src1 >= src2`
When a branch condition evaluates true, `branch_taken` pulses high, and `branch_target = pc_in + imm` is dispatched to `rv_fetch`, triggering a pipeline flush of younger instructions in Fetch and Decode.

---

## 3.5 Radix-4 Multiplier & 64-Cycle Restoring Divider

The M-extension arithmetic accelerator is integrated directly inside `rv_execute.v` to service integer multiplication and division:

```
                  +-----------------------------------+
                  |        Decode / Operands          |
                  +-----------------------------------+
                                    |
                    +---------------+---------------+
                    |                               |
                    v                               v
         +--------------------+          +--------------------+
         | Radix-4 Multiplier |          | Restoring Divider  |
         |  3-Cycle Pipelined |          |  64-Cycle Serial   |
         |  (rv_multiplier.v) |          |  (rv_divider.v)    |
         +--------------------+          +--------------------+
                    |                               |
                    +---------------+---------------+
                                    |
                                    v
                     mx_state Machine (IDLE/MUL/DIV)
                                    |
                    [mx_fin 1-Cycle Drain Pulse]
                                    |
                                    v
                            EX->MEM Registers
```

### 1. Pipelined Radix-4 Multiplier (`rv_multiplier.v`)
- **Latency**: 3 clock cycles.
- **Supported Operations**: `MUL` (lower 64 bits), `MULH` (signed $	imes$ signed high 64 bits), `MULHU` (unsigned $	imes$ unsigned high 64 bits), `MULHSU` (signed $	imes$ unsigned high 64 bits), and `MULW` (32-bit sign-extended product).
- **Theory of Operation**: Uses Radix-4 Booth recoding to produce 33 partial products, accumulated via a Wallace tree into redundant carry-save format, followed by a final 128-bit carry-propagate addition.

### 2. Bit-Serial Restoring Divider (`rv_divider.v`)
- **Latency**: Up to 64 clock cycles (1 cycle per quotient bit).
- **Supported Operations**: `DIV`, `DIVU`, `REM`, `REMU`, `DIVW`, `DIVUW`, `REMW`, `REMUW`.
- **Special Case Acceleration**: Early exit detection handles boundary cases in 1 clock cycle without entering the 64-cycle shift loop:
  - Division by zero ($X / 0$): Returns quotient `64'hFFFF_FFFF_FFFF_FFFF` and remainder $X$, conforming strictly to the RISC-V Privileged Architecture Specification.
  - Signed Overflow ($-2^{63} / -1$): Returns quotient $-2^{63}$ and remainder 0.

### 3. Deadlock-Free Multicycle Scheduling
In earlier revisions of the core, multicycle stalls created a circular dependency where `mul_div_stall` asserted the global pipeline stall, freezing decode in place and preventing the multiply engine from clearing its start strobe. The implemented baseline resolves this via decoupled control:
- `rv_core_top` generates `stall_ex = mem_stall || halt_req`, isolating the execution unit from its own stall signal.
- The engine captures operands into local registers `mx_a` and `mx_b` on the start edge.
- Upon completion, `mx_fin` pulses for exactly one drain cycle, allowing Decode to advance while preventing double-delivery into the EX/MEM pipeline registers.

---

## 3.6 Memory Stage (`rv_mem`) & Architectural Writeback (`rv_writeback`)

### 1. Memory Stage (`rv_mem.v`)
The memory unit manages load and store transactions directly with the AXI4 data bus:
- **Load Operations (`LB`, `LH`, `LW`, `LD`, `LBU`, `LHU`, `LWU`)**: Issues an AXI4 read address request (`dmem_arvalid`). Upon receiving `dmem_rvalid`, data is extracted from the 64-bit bus lane based on address bits `alu_result[2:0]`, sign- or zero-extended, and passed to Writeback.
- **Store Operations (`SB`, `SH`, `SW`, `SD`)**: Formats 64-bit write data and asserts byte write strobes (`dmem_wstrb[7:0]`) corresponding to target alignment:
  - `SB`: 1 active strobe bit (`8'h01 << addr[2:0]`)
  - `SH`: 2 active strobe bits (`8'h03 << addr[2:0]`)
  - `SW`: 4 active strobe bits (`8'h0F << addr[2:0]`)
  - `SD`: All 8 strobe bits active (`8'hFF`)
- **Memory Stall Generation**: While an AXI read or write transaction is pending on the bus, `mem_stall` asserts, holding the upstream Fetch, Decode, and Execute stages in lockstep.

### 2. Writeback Stage (`rv_writeback.v`)
The final stage arbitrates the destination register write port:
- Commits results into `rv_regfile` when `reg_write` is active and `rd != 5'd0`.
- Drives the WB-to-EX forwarding bus (`fwd_wb_data`, `fwd_wb_rd`, `fwd_wb_valid`) to eliminate pipeline hazards for instructions spaced 3 instructions apart.

---

## 3.7 Data Forwarding Networks & Hazard Interlock Resolution

To achieve high IPC on standard code sequences, TITAN-X implements comprehensive hardware bypass networks and automated hazard interlocks:

```
  Execute Stage (Consumer)
       ^
       |---- Distance 1 Bypass (from EX/MEM Register)  [Latency: 0 Cycles]
       |---- Distance 2 Bypass (from MEM/WB Register) [Latency: 0 Cycles]
       |---- Distance 3 Bypass (from WB Stage)        [Latency: 0 Cycles]
       |
  Register File Read (Distance >= 4)
```

### 1. RAW Operand Forwarding Hierarchy
In [`backend/rv_execute/rv_execute.v:90-103`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_execute/rv_execute.v#L90-L103), forwarding multiplexers select operands based on strict priority:
1. **EX-to-EX Forwarding (Distance 1)**: If the instruction currently in the EX/MEM pipeline register writes to $rd$, matches $rs1/rs2$, and is not a memory load (`!mem_read_out`), `fwd_ex_data` is used directly.
2. **MEM-to-EX Forwarding (Distance 2)**: If the instruction in the MEM/WB stage writes to $rd$ and matches $rs1/rs2$, `fwd_mem_data` is selected.
3. **WB-to-EX Forwarding (Distance 3)**: If the instruction committing in Writeback matches $rs1/rs2$, `fwd_wb_data` is selected.
4. **Register File Fallback**: If no hazards exist or $rs = x0$, data is drawn from `rs1_data` / `rs2_data`.

### 2. Load-Use Hazard Interlock
When an instruction in the Execute stage requires data from an immediately preceding load instruction:
- The load instruction cannot forward data during Execute because the data has not yet been fetched from memory (`alu_result` holds the memory address, not data).
- The pipeline detects `mem_read == 1` and asserts `mem_stall`, freezing the pipeline for 1 clock cycle.
- Once the read data arrives in the Memory stage, it is forwarded across the `fwd_mem_data` path into the ALU, incurring only a single stall bubble.

---

## 3.8 Privileged Control & Status Register Unit (`rv_csr`)

Machine-mode and Supervisor-mode privileges are governed by [`backend/rv_csr/rv_csr.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_csr/rv_csr.v):

### Implemented Architectural CSRs
| CSR Address | Register Name | Privilege | Implemented Bitfields & Functional Description |
| :---: | :--- | :---: | :--- |
| `0x300` | `mstatus` | M-Mode | Machine status: `MIE` (bit 3), `MPIE` (bit 7), `MPP` (bits 12:11). |
| `0x301` | `misa` | M-Mode | Hardwired to `64'h8000000000001100` (Base RV64, 'I' bit 8, 'M' bit 12). |
| `0x304` | `mie` | M-Mode | Interrupt enable: `MEIE` (external, bit 11), `MTIE` (timer, bit 7), `MSIE` (soft, bit 3). |
| `0x305` | `mtvec` | M-Mode | Machine trap vector base address (`BASE[63:2]`) and mode (`MODE[1:0]`). |
| `0x340` | `mscratch`| M-Mode | 64-bit dedicated scratchpad register for exception handler context saving. |
| `0x341` | `mepc` | M-Mode | Machine exception program counter: saves interrupted instruction PC on trap. |
| `0x342` | `mcause` | M-Mode | Trap cause code: Interrupt flag (bit 63) and exception code (`[62:0]`). |
| `0x343` | `mtval` | M-Mode | Bad address or faulting instruction representation. |
| `0x344` | `mip` | M-Mode | Machine interrupt pending: `MEIP` (from PLIC), `MTIP` (from RTC), `MSIP` (software). |
| `0xF14` | `mhartid` | M-Mode | Hardware thread ID: Hardwired to parameter `HART_ID` (0 to 4). |

### Atomic CSR Access Operations
The CSR unit supports standard atomic bitwise read-modify-write instructions:
- `CSRRW` (Read/Write): Old CSR value returned to $rd$; new value written from $rs1$.
- `CSRRS` (Read and Set Bits): Bits set in $rs1$ are logically ORed into the CSR.
- `CSRRC` (Read and Clear Bits): Bits set in $rs1$ are cleared (bitwise AND with $\sim rs1$) in the CSR.
- Immediate variants (`CSRRWI`, `CSRRSI`, `CSRRCI`) utilize the 5-bit zero-extended immediate `uimm[4:0]`.
