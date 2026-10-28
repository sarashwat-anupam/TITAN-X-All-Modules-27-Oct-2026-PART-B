# Part VII: Pipelining and Hazard Management

## 7.1 Classical 5-Stage In-Order Pipeline Organization

The **SMVDU TITAN-X Application Cores** implement a classical in-order 5-stage RISC pipeline engineered for deterministic cycle timing, minimal silicon area, and high frequency scaling:

```
Cycle 1        Cycle 2        Cycle 3        Cycle 4        Cycle 5        Cycle 6
  |              |              |              |              |              |
[ IF ] -------> [ ID ] -------> [ EX ] -------> [ MEM ] -----> [ WB ] (Retire)
Instr Fetch    Instruction    Arithmetic     Data Memory     Architectural
& PC Gen       Decode & GPR   Execution &    Read / Write    Writeback &
               Operand Read   ALU / Branch   (AXI D-Cache)   Commit
```

```mermaid
flowchart LR
    subgraph S1["Stage 1: Fetch (IF)"]
        IF["rv_fetch<br/>PC Generation<br/>AXI-Lite IMEM"]
    end
    subgraph S2["Stage 2: Decode (ID)"]
        ID["rv_decode<br/>Instruction Unpack<br/>Imm Sign-Extension"]
        RF["rv_regfile<br/>2R/1W GPR Array"]
    end
    subgraph S3["Stage 3: Execute (EX)"]
        EX["rv_execute<br/>64-bit ALU & Shifter<br/>Radix-4 Multiplier"]
        FPU["rv_fpu<br/>IEEE 754 Engine"]
    end
    subgraph S4["Stage 4: Memory (MEM)"]
        MEM["rv_mem<br/>Byte-lane Strobe<br/>AXI-Lite DMEM"]
    end
    subgraph S5["Stage 5: Writeback (WB)"]
        WB["rv_writeback<br/>Retirement Mux<br/>Exception Arbitrate"]
    end

    IF -->|pc_out, instr_out| ID
    ID <-->|rd_addr, rd_data| RF
    ID -->|operands, alu_op| EX
    EX -->|fpu_start| FPU
    FPU -->|fpu_result| EX
    EX -->|alu_result, rs2_out| MEM
    MEM -->|mem_rdata, alu_pass| WB
    WB -->|wb_data, wb_rd, wb_we| RF

    MEM -.->|fwd_mem_data (MEM-to-EX)| EX
    WB -.->|fwd_wb_data (WB-to-EX)| EX
    EX -.->|branch_taken, branch_target| IF
```

---

## 7.2 Data Hazard Detection & Triple-Bypass Forwarding Network

Data hazards occur when an instruction depends on the result of an earlier instruction that has not yet committed to the register file (Read-After-Write, RAW). TITAN-X eliminates pipeline bubbles for back-to-back arithmetic instructions through a dual-channel triple-bypass forwarding network:

### 1. Forwarding Multiplexer Logic
At the inputs of the ALU (`op_a` and `op_b`), forwarding multiplexers compare the source register addresses (`rs1_addr`, `rs2_addr`) against active destination registers in later stages:

```verilog
// EX-to-EX Forwarding (from MEM stage: 1 cycle latency)
wire fwd_a_mem = fwd_mem_valid && (fwd_mem_rd != 5'd0) && (fwd_mem_rd == rs1_addr);
wire fwd_b_mem = fwd_mem_valid && (fwd_mem_rd != 5'd0) && (fwd_mem_rd == rs2_addr);

// WB-to-EX Forwarding (from WB stage: 2 cycles latency)
wire fwd_a_wb  = fwd_wb_valid  && (fwd_wb_rd  != 5'd0) && (fwd_wb_rd  == rs1_addr);
wire fwd_b_wb  = fwd_wb_valid  && (fwd_wb_rd  != 5'd0) && (fwd_wb_rd  == rs2_addr);

assign alu_in_a = fwd_a_mem ? fwd_mem_data : (fwd_a_wb ? fwd_wb_data : rs1_data);
assign alu_in_b = fwd_b_mem ? fwd_mem_data : (fwd_b_wb ? fwd_wb_data : rs2_data);
```

### 2. Forwarding Bypass Capabilities
- **EX-to-EX Bypass**: Result of an ALU operation in `rv_execute` is forwarded directly from the MEM stage pipeline register back to the ALU inputs in the very next cycle, eliminating data hazard stalls for arithmetic chains (e.g., `add x1, x2, x3` followed immediately by `sub x4, x1, x5`).
- **WB-to-EX Bypass**: Result committing in the Writeback stage is forwarded to the Execute stage without requiring an extra cycle to read the register file array.
- **Internal Register File Bypass**: Handled inside [`rv_regfile.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_regfile/rv_regfile.v#L35-L42), forwarding write data to read ports during simultaneous read/write cycles.

---

## 7.3 Load-Use Interlocks & Multiplier/Divider Stalls

### 1. Load-Use Data Hazard Interlock
When an instruction attempts to consume data loaded from memory by the immediately preceding instruction (e.g., `ld x1, 0(x2)` followed by `add x3, x1, x4`), data is not available at the start of the consumer's execution cycle because memory access spans the MEM stage.
- **Interlock Detection**: Detected when `mem_read=1` in EX/MEM stage and `rd == rs1_addr || rd == rs2_addr`.
- **Hardware Resolution**: The core controller asserts `mem_stall`, freezing the PC in `rv_fetch` and holding the Decode stage registers for 1 cycle. A pipeline bubble (NOP) is inserted into the Execute stage. Once memory data returns from the cache, it is forwarded via `fwd_mem_data` directly into the consumer's ALU inputs.

### 2. Multi-Cycle Multiplier and Restoring Divider Stalls
- **Multiplier (Radix-4)**: Computes 64-bit products in 3 cycles. Dependent consumer instructions stall for 2 cycles if scheduled immediately after a multiply.
- **Divider**: Requires 64 cycles to resolve 64-bit quotient/remainder. During this sequence, `mul_div_stall` asserts:
  ```verilog
  assign stall = mul_div_stall || mem_stall || halt_req;
  ```
  `rv_fetch` and `rv_decode` are frozen until division completes and results are registered.

---

## 7.4 Branch Prediction Mispredict Penalty & Pipeline Flush Sequencing

### 1. Branch Prediction Subsystem (`rv_bpu`)
To minimize control hazard penalties, [`rv_bpu.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/frontend/rv_bpu/rv_bpu.v) implements a dynamic tournament branch predictor:
- **Gshare Branch History Table (BHT)**: Uses an 8-bit Global History Register (GHR) XORed with `PC[9:2]` to index 256 2-bit saturating up/down counters (Strongly Not Taken, Weakly Not Taken, Weakly Taken, Strongly Taken).
- **Return Address Stack (RAS)**: 16-entry circular hardware stack accelerating subroutine returns (`ret` / `jalr x0, 0(x1)`).

### 2. Mispredict Flush & Redirect Sequencing
When a conditional branch is evaluated in the Execute stage:
1. The branch comparator computes actual outcome against predicted direction.
2. If predicted correctly: Execution continues without interruption ($	ext{penalty} = 0 	ext{ cycles}$).
3. If mispredicted:
   - `branch_taken` asserts, and `branch_target` carries the true target PC back to `rv_fetch`.
   - `flush_raw = branch_taken || exception` asserts.
   - High-drive buffer cells ([`BUFX4`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/common/BUFX4/buf_macros.v)) broadcast `flush_de_1` and `flush_de_4` to clear speculative instructions in the Fetch and Decode pipeline stages.
   - Total Branch Misprediction Penalty = **2 Clock Cycles**.
