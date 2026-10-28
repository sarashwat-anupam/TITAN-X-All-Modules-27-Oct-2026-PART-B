# Part IV: Interrupt Architecture & Exception Handling

## 4.1 Platform-Level Interrupt Controller (`plic`) Multi-Core Routing

```
+-------------------------------------------------------------------------------------------------------+
| Module: backend/plic/plic.v           | Subsystem: Platform-Level Interrupt Controller (PLIC)        |
| Total Sources: 186 Peripheral IRQs    | Target Contexts: 10 Contexts (5 Harts x Machine & Supervisor) |
| Priority Scheme: 3-bit (0=Off, 1..7)  | Verification: tb_plic.v (100% Pass)                           |
+-------------------------------------------------------------------------------------------------------+
```

External peripheral interrupts in the SMVDU TITAN-X SoC are prioritized and routed by the Platform-Level Interrupt Controller ([`backend/plic/plic.v`](file:///home/anupam-sarashwat/TITAN-X-All-Modules-27-Oct-2026-PART-B/backend/plic/plic.v)). The PLIC arbitrates up to **186 external interrupt lines** across **10 target execution contexts** (5 harts $\times$ Machine and Supervisor privilege modes):

```mermaid
flowchart TD
    subgraph Sources["186 External Interrupt Sources"]
        UART_IRQ["UART 0..4 (IRQ 20..24)"]
        CAN_IRQ["CAN 0..1 (IRQ 25..26)"]
        ETH_IRQ["GbE MAC (IRQ 27)"]
        USB_IRQ["USB OTG (IRQ 28)"]
        MIPI_IRQ["MIPI / Video (IRQ 29..31)"]
        SEC_IRQ["Crypto Enclave (IRQ 10..13)"]
    end

    subgraph PLIC_Core["PLIC Arbitration Core"]
        Prio["Priority Registers (3-bit, 0..7)<br/>0x0000_0004 - 0x0000_02EC"]
        Pend["Pending Array (186-bit)"]
        Enables["Context Enable Bitmasks<br/>0x0000_2000 - 0x0000_2238"]
        Arbiter["Priority Encoder & Threshold Comparator"]
    end

    subgraph Targets["Core Contexts"]
        Core0_M["Core 0 Machine (MEIP)"]
        Core0_S["Core 0 Supervisor (SEIP)"]
        CoreN["Cores 1..4 (M / S)"]
    end

    Sources --> Pend
    Prio --> Arbiter
    Pend --> Arbiter
    Enables --> Arbiter
    Arbiter --> Core0_M
    Arbiter --> Core0_S
    Arbiter --> CoreN
```

### 1. Priority Evaluation & Threshold Filtering
- **Source Priorities**: Each interrupt source $k \in [1, 185]$ has a 3-bit priority register (`priority_reg[k]`) programmable from 0 to 7. A priority of 0 disables the interrupt source.
- **Context Thresholds**: Each target context $j \in [0, 9]$ maintains a 3-bit threshold register (`threshold[j]`).
- **Priority Encoder**: Evaluates combinatorially across all active sources:
  $$\text{best\_src}[j] = \arg\max_{k} \Big( \text{priority\_reg}[k] \Big) \quad \text{where} \quad \text{pending}[k] \land \text{enable}[j][k] \land (\text{priority\_reg}[k] > \text{threshold}[j]) \quad (\text{Eq. 4.1})$$
- If a valid candidate is found, `irq_targets[j]` is asserted high, routing directly to `irq_m_ext` or `irq_s_ext` on the corresponding core.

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
The PLIC configuration interface is accessed over the APB fabric at base address `0x400C_0000`:
- `0x00_0000 - 0x00_02E4`: Source Priority Registers 0 to 185 (4 bytes per source, bits `[2:0]`).
- `0x00_1000 - 0x00_1014`: Pending Bits 0 to 185 (read-only bitmap).
- `0x00_2000 - 0x00_21F8`: Enable Bitmaps (10 contexts $\times$ 6 words $\times$ 4 bytes).
- `0x20_0000 + 0x1000 * j`: Context $j$ Priority Threshold (`paddr[3:2] == 2'b00`).
- `0x20_0004 + 0x1000 * j`: Context $j$ Claim / Complete (`paddr[3:2] == 2'b01`).

---

## 4.2 Real-Time Clock (`rtc`) & Timer Interrupt Delivery

```
+-------------------------------------------------------------------------------------------------------+
| Module: peripherals/rtc/rtc.v         | Subsystem: Real-Time Clock & Monotonic Core Timer Subsystem   |
| Clock Domains: rtc_clk (32.768 kHz)   | Interconnect Clock: clk (100 MHz SoC Bus Clock)               |
| CDC Synchronizer: 3-Stage Shift Reg   | Timer Outputs: 5x Independent timer_irq[4:0] Lines            |
| Verification: tb_rtc.v (100% Pass)    | Status: [RTL-confirmed: Drives Core Timer Interrupts]         |
+-------------------------------------------------------------------------------------------------------+
```

```mermaid
flowchart TB
    subgraph RTC_Subsystem["Real-Time Counter (rtc.v) Clock Domain Crossing & Comparators"]
        direction TB
        subgraph SlowDomain["rtc_clk Domain (32.768 kHz Async Clock)"]
            TICK_FLOP["1-bit Toggle Flop<br/><code>always @(posedge rtc_clk)</code><br/>rtc_tick_toggle <= ~rtc_tick_toggle"]
        end

        subgraph CDC_Barrier["Clock Domain Crossing Boundary"]
            direction LR
            CDC_LINE["Async 1-bit Signal (rtc_tick_toggle)"]
        end

        subgraph FastDomain["Primary clk Domain (100 MHz SoC Bus Clock)"]
            direction TB
            SYNC_REGS["3-Stage Synchronizer Shift Register<br/><code>sync_q <= {sync_q[1:0], rtc_tick_toggle}</code><br/>Eliminates Metastability (MTBF > 10^9 Years)"]
            EDGE_DET["Edge Detector<br/><code>tick_pulse = sync_q[2] ^ sync_q[1]</code>"]
            MTIME["64-bit Monotonic Time Counter (mtime)<br/>Increments on tick_pulse"]
            
            subgraph Comparators["5x Independent 64-bit mtimecmp Comparators"]
                direction LR
                CMP0["mtimecmp[0]<br/>-> timer_irq[0] (Hart 0)"]
                CMP1["mtimecmp[1]<br/>-> timer_irq[1] (Hart 1)"]
                CMP2["mtimecmp[2]<br/>-> timer_irq[2] (Hart 2)"]
                CMP3["mtimecmp[3]<br/>-> timer_irq[3] (Hart 3)"]
                CMP4["mtimecmp[4]<br/>-> timer_irq[4] (Hart 4)"]
            end
        end
    end

    SlowDomain --> CDC_Barrier --> SYNC_REGS --> EDGE_DET --> MTIME --> Comparators
```

### 1. Clock Domain Crossing (CDC) Synchronizer
- The 32.768 kHz RTC clock toggles a 1-bit register (`rtc_tick_toggle`).
- A 3-stage flip-flop synchronizer in the 100 MHz domain samples `rtc_tick_toggle`, generating a single-cycle enable pulse (`tick_pulse = sync_q[2] ^ sync_q[1]`).
- This eliminates multi-bit bus skew and guarantees a Mean Time Between Failures (MTBF) exceeding $10^9$ operational years.

### 2. Multi-Core Timer Comparators
- The 64-bit monotonic register `mtime` increments on every `tick_pulse`.
- Five independent 64-bit compare registers (`mtimecmp[0]` through `mtimecmp[4]`) compare against `mtime`:
  $$\text{timer\_irq}[h] = (\text{mtime} \ge \text{mtimecmp}[h]) \quad (\text{Eq. 4.2})$$
- Each output connects directly to the `irq_timer` input of the corresponding core hart, asserting bit `MTIP` in `mip`.

---

## 4.3 Trap Entry Flow, Vectoring (`mtvec`), and Return (`mret`)

```
+-------------------------------------------------------------------------------------------------------+
| Subsystem: Exception & Trap Handling Engine (rv_core_top & rv_csr)                                    |
| Base Alignment: 4-Byte Vector Alignment| Return Instruction: mret (Atomic Privilege & MIE Restore)    |
| Vector Modes: Direct (All Traps to BASE)| Vectored (Asynchronous Interrupts to BASE + 4*Cause)        |
+-------------------------------------------------------------------------------------------------------+
```

```mermaid
sequenceDiagram
    autonumber
    participant Core as CPU Core Pipeline (rv_core_top)
    participant CSR as CSR Unit (rv_csr)
    participant PLIC as Interrupt Controller (PLIC/RTC)
    participant MEM as Memory / Interconnect
    participant ISR as Trap Handler Routine

    PLIC->>Core: Assert Interrupt Request (irq_m_ext / timer_irq)
    Note over Core: Check MIE bit in mstatus && mie bit
    Core->>Core: Detect Interrupt at Instruction Boundary
    Core->>Core: Flush Fetch, Decode, Execute Stages
    Core->>CSR: Latch Faulting/Next PC into mepc
    Core->>CSR: Set mcause[63]=1 (Interrupt) + Exception Code
    Core->>CSR: Set mstatus.MPIE <= mstatus.MIE; mstatus.MIE <= 0
    CSR->>Core: Return Target Vector Base Address (mtvec)
    Core->>MEM: Fetch Instruction from mtvec Vector Address
    Core->>ISR: Execute Interrupt Service Routine
    ISR->>PLIC: Read Claim Register (Clear Pending Bit)
    ISR->>ISR: Process Device Driver Service
    ISR->>PLIC: Write Complete Register (Release Interrupt)
    ISR->>Core: Execute mret Instruction
    Core->>CSR: Restore mstatus.MIE <= mstatus.MPIE; Set Privilege
    CSR->>Core: Redirect Fetch to Address in mepc
    Core->>MEM: Resume Preempted Execution Stream
```

### Exception & Interrupt Cause Codes Table (`mcause`)
| Interrupt Flag (`mcause[63]`) | Exception Code (`mcause[62:0]`) | Description / Trap Cause | Action / Hardware Handling |
| :---: | :---: | :--- | :--- |
| 1 | 3 | Machine Software Interrupt (`MSIP`) | Driven by `sw_irq[4:0]` (Tied low in RTL) |
| 1 | 7 | Machine Timer Interrupt (`MTIP`) | Driven by RTC comparator (`mtime >= mtimecmp`) |
| 1 | 11 | Machine External Interrupt (`MEIP`)| Driven by PLIC `irq_targets` output |
| 0 | 0 | Instruction Address Misaligned | Branch/jump target with non-zero lower bits |
| 0 | 1 | Instruction Access Fault | Bus error (`DECERR` or `SLVERR`) during fetch |
| 0 | 2 | Illegal Instruction | Opcode not recognized by `rv_decode.v` |
| 0 | 3 | Breakpoint (`EBREAK`) | Software debug breakpoint trap |
| 0 | 4 | Load Address Misaligned | Unaligned load memory access |
| 0 | 5 | Load Access Fault | Bus error (`DECERR` or `SLVERR`) during load |
| 0 | 6 | Store Address Misaligned | Unaligned store memory access |
| 0 | 7 | Store Access Fault | Bus error (`DECERR` or `SLVERR`) during store |
| 0 | 8 | Environment Call from U-Mode | System call via `ECALL` |
| 0 | 9 | Environment Call from S-Mode | System call via `ECALL` |
| 0 | 11 | Environment Call from M-Mode | System call via `ECALL` |
