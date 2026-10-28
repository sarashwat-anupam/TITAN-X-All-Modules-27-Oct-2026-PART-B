# Part IV: Interrupt Architecture & Exception Handling

## 4.1 Platform-Level Interrupt Controller (`plic`) Multi-Core Routing

External peripheral interrupts in the SMVDU TITAN-X SoC are prioritized and routed by the Platform-Level Interrupt Controller ([`backend/plic/plic.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/plic/plic.v)).

The PLIC arbitrates up to **186 external interrupt lines** across **10 target execution contexts** (5 harts $	imes$ Machine and Supervisor privilege modes):

```mermaid
flowchart LR
    subgraph Sources["186 Peripheral Interrupt Sources"]
        UART_IRQ["UART 0..4 IRQs (20..24)"]
        CAN_IRQ["CAN 0..1 IRQs (25..26)"]
        ETH_IRQ["GbE MAC IRQ (27)"]
        USB_IRQ["USB 2.0 IRQ (28)"]
        CRYPTO_IRQ["Crypto IRQs (10..13)"]
        OTHER_IRQ["Expansion IRQs (1..9, 14..19, 29..185)"]
    end

    subgraph PLIC_Core["Platform-Level Interrupt Controller (plic.v)"]
        Pending["Pending Register Array<br/>(186 Latched Bits)"]
        PrioReg["Priority Array<br/>(186 x 3-bit Priorities)"]
        EnableReg["Context Enables<br/>(10 Contexts x 186 Bits)"]
        PrioEnc["10x Parallel Priority Encoders<br/>(Max Priority > Threshold)"]
    end

    subgraph Targets["10 Target Execution Contexts"]
        H0_M["Hart 0 Machine Mode"]
        H0_S["Hart 0 Supervisor Mode"]
        H1_M["Hart 1 Machine Mode"]
        H1_S["Hart 1 Supervisor Mode"]
        H2_M["Hart 2 Machine Mode"]
        H2_S["Hart 2 Supervisor Mode"]
        H3_M["Hart 3 Machine Mode"]
        H3_S["Hart 3 Supervisor Mode"]
        H4_M["Hart 4 Monitor Machine Mode"]
        H4_S["Hart 4 Monitor Supervisor Mode"]
    end

    Sources --> Pending
    Pending --> PrioEnc
    PrioReg --> PrioEnc
    EnableReg --> PrioEnc
    PrioEnc --> Targets
```

### 1. Priority Evaluation & Threshold Filtering
- **Source Priorities**: Each interrupt source $k \in [1, 185]$ has a 3-bit priority register (`priority_reg[k]`) programmable from 0 to 7. A priority of 0 disables the interrupt source.
- **Context Thresholds**: Each target context $j \in [0, 9]$ maintains a 3-bit threshold register (`threshold[j]`).
- **Priority Encoder**: Evaluates combinatorially across all active sources:
  $$	ext{best\_src}[j] = rg\max_{k} \Big( 	ext{priority\_reg}[k] \Big) \quad 	ext{where} \quad 	ext{pending}[k] \land 	ext{enable}[j][k] \land (	ext{priority\_reg}[k] > 	ext{threshold}[j])$$
- If a valid candidate is found, `irq_targets[j]` is asserted high, which routes directly to `irq_m_ext` on the corresponding core.

### 2. Interrupt Claim & Completion Protocol
1. **Interrupt Arrival**: A rising edge on an external interrupt line sets the corresponding bit in `pending[k]`.
2. **Notification**: The PLIC priority encoder identifies the highest-priority pending and enabled source above threshold and asserts `irq_targets[j]`.
3. **Claim Read**: The core trap handler reads the context Claim/Complete register:
   - Reading `claim[j]` returns the 8-bit `best_src[j]`.
   - The read atomically clears the corresponding bit in `pending[k]`, preventing duplicate trap triggers.
4. **Service**: The software handler executes the appropriate device driver ISR.
5. **Completion Write**: The handler writes the serviced interrupt ID back to the Claim/Complete register:
   ```verilog
   if (pwdata[7:0] < NUM_SOURCES[7:0])
       pending[pwdata[7:0]] <= 1'b0;
   ```
   This clears the active interrupt state, allowing lower-priority or newly arrived interrupts to be evaluated.

### 3. PLIC Memory-Mapped Register Layout
The PLIC configuration interface is accessed over the APB fabric at base address `0x400C_0000` (or designated PLIC aperture):
- `0x00_0000 - 0x00_02E4`: Source Priority Registers 0 to 185 (4 bytes per source, bits `[2:0]`).
- `0x00_1000 - 0x00_1014`: Pending Bits 0 to 185 (read-only bitmap).
- `0x00_2000 - 0x00_21F8`: Enable Bitmaps (10 contexts $	imes$ 6 words $	imes$ 4 bytes).
- `0x20_0000 + 0x1000 * j`: Context $j$ Priority Threshold (`paddr[3:2] == 2'b00`).
- `0x20_0004 + 0x1000 * j`: Context $j$ Claim / Complete (`paddr[3:2] == 2'b01`).

---

## 4.2 Real-Time Clock (`rtc`) & Timer Interrupt Delivery

Timer interrupts across all five cores are driven by the Real-Time Counter module ([`peripherals/rtc/rtc.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/peripherals/rtc/rtc.v)).

```
    rtc_clk (32.768 kHz)
         |
         v
    +--------------------+
    | 1-bit Toggle Flop  | (rtc_tick_toggle <= ~rtc_tick_toggle)
    +--------------------+
         |
    ================ CDC Boundary (rtc_clk -> clk) ================
         |
         v
    +--------------------+
    | 3-Stage Sync Reg   | (rtc_sync_q: eliminates metastability & skew)
    +--------------------+
         |
         v Edge Detect
    +--------------------+
    | 64-bit mtime Reg   | (Increments monotonically on each detected edge)
    +--------------------+
         |
         +---------------------------------------+
         |                                       |
         v                                       v
    +-------------------------+             +-------------------------+
    | Comparator 0 (Hart 0)   |             | Comparator 4 (Hart 4)   |
    | mtime >= mtimecmp[0]    |             | mtime >= mtimecmp[4]    |
    +-------------------------+             +-------------------------+
         |                                       |
         v                                       v
    timer_irq[0]                            timer_irq[4]
    (Hart 0 MTIP)                           (Hart 4 MTIP)
```

### 1. Clock Domain Crossing & Monotonic Timebase
- **Dual-Clock Architecture**: The counter timebase is derived from the low-frequency `rtc_clk` (32.768 kHz standard watch crystal), allowing real-time tracking even if core clocks are gated.
- **Glitch-Free CDC Synchronizer**: To prevent multi-bit bus synchronization errors, skew, and non-monotonic jumps across the asynchronous clock boundary, `rtc.v` implements a 1-bit toggle pulse synchronizer:
  1. A flip-flop in the `rtc_clk` domain toggles on every rising edge: `rtc_tick_toggle <= ~rtc_tick_toggle`.
  2. The toggle signal is sampled in the primary `clk` domain by a 3-stage synchronizer (`rtc_sync_q[2:0]`).
  3. A transition detector (`rtc_sync_q[2] ^ rtc_sync_q[1]`) pulses high in the `clk` domain, incrementing the 64-bit `mtime` counter by exactly 1.

### 2. Multi-Core Timer Interrupt Generation
`rtc.v` maintains five independent 64-bit comparator registers (`mtimecmp[0]` through `mtimecmp[4]`), one for each hart in the SoC:
- Each comparator continuously monitors the timebase:
  ```verilog
  assign timer_irq[c] = (mtime >= mtimecmp[c]);
  ```
- Output `timer_irq[3:0]` routes directly to `u_core[0..3].irq_m_timer` in `titan_x_top.v:266`.
- Output `timer_irq[4]` routes to `u_mon_core.irq_m_timer` in `titan_x_top.v:304`.
- Software clears the timer interrupt by writing a future timestamp into its respective `mtimecmp` register via the APB slave interface (`0x4001_0000`).

> [!NOTE]
> **Architectural Distinction: RTC vs. CLINT**:
> In the monolithic SoC top-level (`titan_x_top.v`), core timer interrupts are generated directly by `rtc.v`. Software interrupts (`sw_irq[4:0]`) are tied to `5'h0`. A standalone Core-Local Interruptor (`clint.v`), which integrates both software IPIs and timer comparators, exists as a verified module in `backend/clint/` and is documented in Part VII.

---

## 4.3 Trap Entry, Vectoring (`mtvec`), and Return (`mret`) Flow

Trap and exception handling is executed by the control logic within [`backend/rv_execute/rv_execute.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_execute/rv_execute.v) and [`backend/rv_csr/rv_csr.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/rv_csr/rv_csr.v).

### 1. Trap Cause Encodings (`mcause`)
When a trap is taken, the cause register `mcause` captures the trigger condition. Bit 63 indicates whether the trap is an asynchronous interrupt (`1`) or a synchronous exception (`0`):

| `mcause[63]` (Interrupt) | `mcause[62:0]` (Code) | Exception / Interrupt Description | Trigger Source in TITAN-X |
| :---: | :---: | :--- | :--- |
| `1` | `11` | Machine External Interrupt (`MEIP`) | PLIC `irq_targets` asserted |
| `1` | `7` | Machine Timer Interrupt (`MTIP`) | RTC `timer_irq` asserted (`mtime >= mtimecmp`) |
| `1` | `3` | Machine Software Interrupt (`MSIP`) | Software IPI (`sw_irq`) |
| `0` | `2` | Illegal Instruction | Undefined opcode or unauthorized CSR access |
| `0` | `3` | Breakpoint | `EBREAK` instruction execution |
| `0` | `11` | Environment Call from M-mode | `ECALL` instruction in Machine mode |

### 2. Trap Entry Sequence
When an interrupt is pending and globally enabled (`mstatus.MIE = 1`), or when a synchronous exception occurs:
1. **Pipeline Flush**: `flush_raw = branch_taken || exception` is asserted, invalidating younger instructions currently in Fetch and Decode stages.
2. **Context Preservation**:
   - `mepc <= trap_pc`: Saves the 64-bit PC of the interrupted instruction.
   - `mcause <= trap_cause`: Records the trap cause vector.
   - `mstatus.MPIE <= mstatus.MIE`: Preserves previous interrupt enable state.
   - `mstatus.MIE <= 1'b0`: Globally disables interrupts during trap handling.
   - `mstatus.MPP <= current_privilege`: Records previous privilege mode.
3. **Vector Redirection**:
   - The hardware reads `mtvec_out` from `rv_csr.v`.
   - In Direct Mode (`mtvec[1:0] == 2'b00`), the PC redirects directly to `mtvec[63:2] << 2`.
   - `rv_fetch` redirects fetch address to `mtvec_out` and resumes instruction streaming.

### 3. Trap Return (`mret`) Sequence
Upon completion of the service routine, the software handler executes the `MRET` instruction:
1. **Pipeline Pipeline Strobe**: Decode asserts `is_mret = 1`, which pulses `mret_we` in `rv_csr.v`.
2. **State Restoration**:
   - `mstatus.MIE <= mstatus.MPIE`: Restores previous global interrupt enable state.
   - `mstatus.MPIE <= 1'b1`: Sets previous interrupt enable to default.
   - `current_privilege <= mstatus.MPP`: Restores previous operating privilege mode.
   - `mstatus.MPP <= 2'b00`: Clears privilege history.
3. **PC Resumption**:
   - `rv_fetch` captures `branch_target = mepc_out` and asserts `branch_taken = 1`.
   - The processor resumes execution at the exact instruction that was interrupted.
