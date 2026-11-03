# SMVDU TITAN-X Authoritative System Datapath & Control Traces

This document provides cycle-by-cycle, signal-level traces for the 6 primary operational flows of the SMVDU TITAN-X Microprocessor / SoC. Every signal, port, register, bus transaction, and timing cycle is derived directly from the verified Verilog RTL source code and simulation logs.

---

## 1. Reset, Hardware Root-of-Trust & Autonomous Boot Flow

### 1.1 Architectural Overview
The TITAN-X platform enforces a cryptographic Hardware Root-of-Trust (RoT) sequence prior to releasing core resets. The system master reset (`rst_n`) initializes the power management and security controllers while holding the CPU cores in deep hardware reset via `core_rst_n`.

```
External Pad rst_n (Active-Low)
      │
      ▼
┌──────────────────────────────────────────────┐
│ secure_boot.v (Autonomous Hardware FSM)     │
│ 1. IDLE (Reset state)                        │
│ 2. HASH_IMAGE (SHA-256 over eNVM boot image) │
│ 3. READ_SIG (Retrieve ECDSA P-256 signature) │
│ 4. VERIFY (ECDSA Public-Key Signature Check) │
│ 5. SUCCESS -> Assert boot_pass = 1'b1        │
└──────────────────────┬───────────────────────┘
                       │ boot_pass
                       ▼
         core_rst_n = rst_n & boot_pass
                       │
         ┌─────────────┴─────────────┐
         ▼                           ▼
Harts 0..3 (rv_core_top)    Hart 4 (rv_monitor_core)
RESET_PC = 0x1000_0000      RESET_PC = 0x1000_0000
Fetches from Boot ROM       Initializes Security Telemetry
(axi_rom on AXI4 Slave 2)   Transmits Heartbeat 'T' to UART0
```

### 1.2 Cycle-Accurate Execution Trace

| Cycle | Event / Phase | Active Signals & RTL Locations | Microarchitectural Action |
| :---: | :--- | :--- | :--- |
| **C0** | Power-On Reset | `rst_n = 0`, `core_rst_n = 0` (`titan_x_top.v:56`) | All flip-flops reset. `secure_boot` state = `IDLE` (3'd0). |
| **C1** | Global Reset Release | `rst_n = 1`, `boot_pass = 0`, `core_rst_n = 0` | Global reset deasserted. Cores remain halted (`core_rst_n = 0`). `secure_boot` transitions `IDLE -> HASH_IMAGE` (`secure_boot.v:65`). |
| **C2..C1001** | SHA-256 Boot Hash | `envm_req = 1`, `envm_addr = word_count[16:0]`, `word_count++` (`secure_boot.v:55, 116`) | Secure boot engine streams 1000 words from embedded NVM (`envm_ctrl.v`). `sha_done` asserts upon completing SHA-256 hash calculation. |
| **C1002** | Signature Fetch | `state = READ_SIG` (3'd2) (`secure_boot.v:70`) | FSM reads 64-byte (R, S) ECDSA P-256 digital signature from eNVM header. |
| **C1003** | ECDSA Verification | `state = VERIFY` (3'd3) (`secure_boot.v:74`) | Hardware signature verification executes. `ecdsa_done = 1`, `ecdsa_valid = 1`. |
| **C1004** | Boot Authentication | `state = SUCCESS` (3'd4), `boot_pass = 1` (`secure_boot.v:86`) | Cryptographic validation passes. `boot_pass` asserts high permanently. |
| **C1005** | Core Reset Release | `core_rst_n = 1` (`titan_x_top.v:56`) | Cores 0..4 released from reset simultaneously on positive clock edge. |
| **C1006** | Reset Vector Fetch | `fe_pc = 64'h1000_0000` (`rv_fetch.v:94`), `imem_arvalid = 1` | Core fetch units assert AXI4 read address channel targeting Slave 2 Boot ROM (`0x1000_0000`). |
| **C1007** | Crossbar Route | `axm_arvalid[0..3,8] = 1` -> `axs_arvalid[2] = 1` (`axi4_crossbar.v:113`) | Crossbar decodes `addr[39:28] == 12'h001` as Slave 2 (Boot ROM). |
| **C1008** | BootROM Access | `axs_arready[2] = 1`, `axs_rvalid[2] = 1`, `axs_rdata[2]` | `axi_rom.v` retrieves 64-bit word from `firmware.hex`. Sub-word steering isolates low 32-bit instruction. |
| **C1009** | Decode & Retirement | `fe_instr = 32'h...`, `fe_valid = 1` (`rv_core_top.v:126`) | Instruction registers in `rv_decode`. First firmware instruction retires. |
| **C1010+** | Monitor Heartbeat | `u_monitor` writes `8'h54` ('T') to `0x4000_0000` | Hart 4 initiates periodic UART0 security telemetry heartbeat. |

---

## 2. Uncached Direct AXI4 Instruction Fetch Flow

### 2.1 Architectural Flow
In the baseline monolithic integration, the CPU cores operate in direct uncached AXI4 mode: `rv_fetch` drives single-beat read transactions directly through the crossbar to memory.

```
rv_fetch (fe_pc) ────► imem_araddr[39:0], imem_arvalid
                              │
                              ▼
                   axi4_crossbar.v (NM=15, NS=9)
                   Target = decode_slave(addr)
                   ├── S2: Boot ROM (0x1000_0000 - 0x1FFF_FFFF)
                   └── S0: DDR4     (0x8000_0000 - 0xFFFF_FFFF)
                              │
                              ▼
                      Selected Memory Slave
                      Asserts s_arready, retrieves data,
                      Asserts s_rvalid, s_rdata[63:0], s_rlast
                              │
                              ▼
                   Crossbar Routes Response
                              │
                              ▼
              imem_rvalid, imem_rdata[63:0]
                              │
                              ▼
     Low 32-bit Lane Steering: fe_instr = imem_rdata[31:0]
                              │
                              ▼
            rv_decode (pc_in=fe_pc, instr_in=fe_instr)
```

### 2.2 Signal Interaction & Stall Timing

1. **Address Phase (`AR` Channel)**:
   - `rv_fetch.v` maintains internal state `FETCH_IDLE` or `FETCH_REQ`.
   - On fetch cycle: asserts `imem_arvalid = 1`, `imem_araddr = pc_reg[39:0]`, `imem_arlen = 8'h0` (single beat), `imem_arsize = 3'd2` (4-byte transfer), `imem_arburst = 2'b00` (FIXED).
   - `axi4_crossbar.v` samples `m_arvalid` and performs round-robin arbitration among competing harts.
   - Once granted, target slave asserts `s_arready`. Handshake complete when `imem_arvalid && imem_arready`.

2. **Data Phase (`R` Channel)**:
   - Target slave reads internal storage (SRAM array in `axi_rom.v` or SDRAM row in `ddr_ctrl_top.v`).
   - Asserts `s_rvalid = 1`, `s_rdata = memory_word`, `s_rresp = 2'b00` (OKAY), `s_rlast = 1`.
   - `imem_rready` is statically tied high (`assign imem_rready = fe_rready`).
   - Handshake complete when `imem_rvalid && imem_rready`.

3. **Stall & Redirection Invariant**:
   - If memory access has multi-cycle latency, `imem_rvalid` remains low.
   - `fe_valid` stays low, stalling Decode and Execute stages.
   - If a branch misprediction or exception occurs while a fetch is in-flight:
     - `branch_taken` asserts high with `branch_target`.
     - `rv_fetch.v` immediately latches `pc_reg <= branch_target`.
     - An internal drain flag discards the returning `imem_rdata` from the abandoned PC path, preventing pipeline poisoning.

---

## 3. Data Load/Store Flow & Multi-Stage Hazard Forwarding

### 3.1 Datapath Topology & Forwarding Network
The RV64IM execution pipeline incorporates a zero-latency operand forwarding network combined with a hardware load-use stall interlock.

```
       ┌────────────────────────────────────────────────────────┐
       │                                                        │
       ▼                                                        │
┌──────────────┐     ┌──────────────┐     ┌──────────────┐      │
│  rv_decode   │────►│  rv_execute  │────►│    rv_mem    │──────┼──► rv_writeback
│  (Read rs1/  │     │  (ALU / Addr │     │  (AXI4 Data  │      │    (wb_data,
│   Read rs2)  │     │   Calculate) │     │   LSU Master)│      │     wb_rd, wb_we)
└──────────────┘     └──────┬───────┘     └──────┬───────┘      │          │
                            │                    │              │          │
                            │ fwd_mem_data       │ fwd_wb_data  │          │
                            └────────────────────┴──────────────┴──────────┘
```

### 3.2 Cycle-Accurate Execution Trace: RAW Dependency & Forwarding

Scenario: Back-to-back arithmetic dependency (`ADD x1, x2, x3` followed by `SUB x4, x1, x5`).

| Cycle | Fetch (IF) | Decode (ID) | Execute (EX) | Memory (MEM) | Writeback (WB) | Active Forwarding Path |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **C1** | Fetch `ADD` | — | — | — | — | None. |
| **C2** | Fetch `SUB` | Decode `ADD` | — | — | — | None. |
| **C3** | Fetch `INSTR3` | Decode `SUB` (rs1=x1) | Exec `ADD` (rd=x1) | — | — | EX produces `ex_alures` for `ADD`. |
| **C4** | Fetch `INSTR4` | Decode `INSTR3` | Exec `SUB` (needs x1) | MEM `ADD` (rd=x1) | — | **MEM-to-EX Bypass**: `fwd_mem_data` forwarded to EX stage operand station. `SUB` executes with zero stall cycles! |
| **C5** | Fetch `INSTR5` | Decode `INSTR4` | Exec `INSTR3` | MEM `SUB` | WB `ADD` (retires) | `ADD` writes `x1` to `rv_regfile`. |

### 3.3 Load-Use Hazard Interlock Trace

Scenario: Load instruction (`LD x1, 0(x2)`) followed immediately by dependent instruction (`ADD x3, x1, x4`).

| Cycle | Fetch (IF) | Decode (ID) | Execute (EX) | Memory (MEM) | Writeback (WB) | Interlock Action |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **C1** | Fetch `LD` | — | — | — | — | Normal fetch. |
| **C2** | Fetch `ADD` | Decode `LD` | — | — | — | Normal decode. |
| **C3** | Fetch `INSTR3` | Decode `ADD` (rs1=x1) | Exec `LD` (calc addr) | — | — | Address calculated. |
| **C4** | **STALLED** | **STALLED** | Bubble (NOP) | MEM `LD` (on AXI bus) | — | `mem_stall = 1` freezes Fetch & Decode. |
| **C5** | Fetch `INSTR3` | Decode `ADD` | Exec `ADD` (takes fwd) | MEM (data arrives) | WB `LD` (retires) | Data arrives via `dmem_rdata`. `fwd_mem_data` forwards directly into EX stage. Pipeline resumes. |

---

## 4. Peripheral APB Subsystem Read/Write Flow

### 4.1 Bus Architecture & Address Translation
Transactions targeting peripheral apertures undergo protocol conversion across two hierarchical bridges:

```
CPU Core (AXI4 Master M04..M09) / DMA (M10..M12)
                      │
                      ▼
axi4_crossbar.v: Routes addr[39:28] == 12'h004 to Slave 1
                      │
                      ▼
axi4_to_ahb.v: Converts AXI4 bursts/beats to AHB-Lite
               (haddr, hwdata, hwrite, htrans, hsize)
                      │
                      ▼
titan_x_top.v: Combinational AHB-to-APB Demux
               psel = htrans[1], penable = htrans[1]
               Decodes paddr[31:12] to assert peripheral psel_*
                      │
                      ├─► psel_uart0 (0x4000_0000) ──► uart_16550 u_uart0
                      ├─► psel_rtc   (0x4001_0000) ──► rtc u_rtc
                      ├─► psel_gem   (0x4002_0000) ──► gem_ethernet u_gem
                      ├─► psel_usb   (0x4003_0000) ──► usb_otg u_usb
                      ├─► psel_drbg  (0x4007_0000) ──► drbg u_drbg
                      ├─► psel_aes   (0x4008_0000) ──► aes_engine u_aes
                      └─► psel_can0  (0x400B_0000) ──► can_controller u_can0
```

### 4.2 Cycle-Accurate APB Write Trace (e.g. UART0 Transmit)

| Cycle | Bus Domain | Active Signals | Action Description |
| :---: | :--- | :--- | :--- |
| **C1** | AXI4 Write | `m_awvalid = 1`, `m_awaddr = 0x4000_0000`, `m_wvalid = 1`, `m_wdata = 64'h54` | CPU initiates store to UART0 Transmit Holding Register (THR). |
| **C2** | Crossbar Route | `axs_awvalid[1] = 1`, `axs_wvalid[1] = 1` | Crossbar forwards transaction to `u_axi2ahb`. |
| **C3** | AHB Setup Phase | `haddr = 32'h4000_0000`, `htrans = 2'b10` (NONSEQ), `hwrite = 1` | `axi4_to_ahb` asserts AHB address and transfer type. |
| **C4** | APB Setup Phase | `paddr = 32'h4000_0000`, `pwdata = 32'h54`, `psel_uart0 = 1`, `penable = 0` | Address decoder in `titan_x_top` asserts `psel_uart0`. |
| **C5** | APB Access Phase | `psel_uart0 = 1`, `penable = 1`, `pready = 1` | `uart_16550` samples data into transmit FIFO. Byte queued for serial transmission. |
| **C6** | AXI4 Completion | `axs_bvalid[1] = 1`, `axs_bresp = 2'b00` (OKAY), `m_bready = 1` | Write response returned to core. CPU store completes. |

---

## 5. DDR4 SDRAM Memory Controller Burst Transaction Flow

### 5.1 Subsystem Architecture
The high-bandwidth DDR4 subsystem integrates three cooperative layers:

```
AXI4 Crossbar Slave 0 (0x8000_0000 - 0xFFFF_FFFF, 2 GB Aperture)
                      │
                      ▼
┌────────────────────────────────────────────────────────┐
│ ddr_ctrl_top.v (Memory Controller Top-Level)          │
│ ┌────────────────────────────────────────────────────┐ │
│ │ ddr_scheduler.v (Request Queue & Command Arbiter)  │ │
│ │ - 8-entry command queue                            │ │
│ │ - Bank-conflict detection & row-buffer hit logic   │ │
│ │ - Enforces t_RCD, t_RP, t_CAS, t_RAS timing        │ │
│ └─────────────────────────┬──────────────────────────┘ │
│                           │                            │
│ ┌─────────────────────────▼──────────────────────────┐ │
│ │ ddr_phy_if.v (Physical Layer & DFI Interface)       │ │
│ │ - Differential clock generation (ddr_ck_p/n)       │ │
│ │ - Bidirectional DQS strobe byte-lane steering      │ │
│ │ - 64-bit DQ bus serializer/deserializer            │ │
│ └─────────────────────────┬──────────────────────────┘ │
└───────────────────────────┼────────────────────────────┘
                            │
                            ▼
              External DDR4 SDRAM Interface
   ddr_ck_p/n, ddr_cs_n, ddr_act_n, ddr_addr[15:0], ddr_dq[63:0], ddr_dqs_p/n
```

### 5.2 Command & Timing Sequence (Read Burst-8)

1. **Precharge (`PRE`)**: If target bank row buffer contains data from a different row, `ddr_scheduler` issues PRECHARGE (`ddr_ras_n=0, ddr_cas_n=1, ddr_we_n=0`), waiting $t_{RP}$ (Row Precharge Time, ~14ns).
2. **Activate (`ACT`)**: Controller issues ACTIVATE (`ddr_act_n = 0`), placing target bank on `ddr_ba[2:0]`, bank group on `ddr_bg[1:0]`, and row address on `ddr_addr[15:0]`. Scheduler counts $t_{RCD}$ (RAS-to-CAS Delay, ~14ns).
3. **Column Read (`READ`)**: Controller issues READ command (`ddr_act_n=1, ddr_ras_n=1, ddr_cas_n=0, ddr_we_n=1`) with column address on `ddr_addr[9:0]`.
4. **Data Burst (`DQ / DQS`)**: Following CAS Latency ($CL \approx 14$ cycles), `ddr_phy_if` toggles `ddr_dqs_p/n` differential strobes and drives 64-bit wide burst beats on `ddr_dq[63:0]`.
5. **AXI Return**: Data buffer registers incoming burst and drives AXI4 read response channel (`s_rvalid=1, s_rdata[63:0], s_rlast=1, s_rresp=2'b00`).

---

## 6. Cryptographic Hardware Accelerator & PLIC Interrupt Flow

### 6.1 Cryptographic Subsystem Architecture
Dedicated security engines provide hardware-accelerated AES-256 block encryption and NIST SP 800-90A pseudo-random number generation with interrupt-driven completion.

```
CPU Core ────► APB Write to 0x4008_0000 (aes_engine Control Register)
                      │
                      ▼
aes_engine.v executes 14-round AES-256 encryption pipeline
                      │
                      ▼ Upon cipher completion:
Asserts aes_irq = plic_irq[11]
                      │
                      ▼
plic.v (Platform-Level Interrupt Controller, 186 Sources -> 10 Targets)
Priority Evaluation & Target Routing (plic_sources[11] -> plic_targets[0])
                      │
                      ▼
rv_core_top.v: Core 0 irq_m_ext asserts high
                      │
                      ▼
rv_csr.v: Interrupt Arbitration
- Checks mstatus.MIE == 1 (Global Interrupt Enable)
- Checks mie.MEIE == 1 (Machine External Interrupt Enable)
- Asserts mip.MEIP (Machine External Interrupt Pending)
                      │
                      ▼
rv_execute.v: Trap Vectoring
- mcause <= 0x8000_0000_0000_000B (Machine External Interrupt)
- mepc   <= Current PC of interrupted instruction
- mstatus.MPIE <= mstatus.MIE; mstatus.MIE <= 0
- Redirects fetch PC to mtvec base address
```

### 6.2 PLIC Interrupt Vector Table Mapping

| Source ID | Hardware Block | Signal Name | Core Target | PLIC Priority Register |
| :---: | :--- | :--- | :--- | :--- |
| **10** | DRBG Random Number Generator | `plic_irq[10]` | Harts 0..4 External IRQ | `0x0C00_0028` |
| **11** | AES-256 Cryptographic Engine | `plic_irq[11]` | Harts 0..4 External IRQ | `0x0C00_002C` |
| **20..24** | UART Channels 0 to 4 | `plic_irq[20:24]` | Harts 0..4 External IRQ | `0x0C00_0050 - 0x0C00_0060` |
| **25..26** | CAN Controllers 0 and 1 | `plic_irq[25:26]` | Harts 0..4 External IRQ | `0x0C00_0064 - 0x0C00_0068` |
| **27** | Gigabit Ethernet MAC | `plic_irq[27]` | Harts 0..4 External IRQ | `0x0C00_006C` |
| **28** | USB 2.0 OTG Controller | `plic_irq[28]` | Harts 0..4 External IRQ | `0x0C00_0070` |

---

## 7. Verification Evidence & Correlation

All 6 datapath flows are fully correlated with authentic simulation traces and formal mathematical proofs:
1. **Boot Flow & Multi-Core Execution**: Captured in `verification_waves/titan_x_performance_gtkwave.png` and `titan_x_performance.vcd`, demonstrating 231 retired instructions across all 5 cores without bus lockup.
2. **Crossbar Handshaking & DECERR**: Mathematically proven under SMT-BMC formal verification in `verification/formal/proofs/axi4_crossbar.smt2`.
3. **Register Bypass & Forwarding**: Formally verified in `verification/formal/proofs/rv_regfile.smt2` and cycle-verified in `verification_waves/rv_execute_gtkwave.png`.
4. **Fetch Drain & Redirect**: Formally verified in `verification/formal/proofs/rv_fetch.smt2`.
