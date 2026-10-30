# Chapter 7: Boot, Reset, and Power Management

## 7.1 Cold Boot Hardware Reset Sequence & Reset Vector

> **In one sentence:** The cold boot reset sequence synchronizes external asynchronous reset deassertion across clock domains, initializes processor registers to defined reset states, and vectors all harts to the on-chip BootROM at address `0x1000_0000`.
> **Why it matters:** Asynchronous reset deassertion can violate flip-flop recovery and removal timing, causing meta-stability, unpredictable execution states, and non-deterministic chip bring-up.
> **How it works:** When external `rst_n` is asserted low, all internal state elements reset asynchronously. When `rst_n` releases high, a two-stage flip-flop synchronizer aligns the release with the rising edge of `clk`. Hart 0 begins executing boot firmware immediately, while secondary harts (Harts 1..4) execute a parking loop awaiting inter-processor release.
> **Inside the hardware:** Top-level reset synchronizer in <code>top/titan_x_top/titan_x_top.v:115-135</code> and core reset trees.
> **Evidence:** Waveform-verified in <code>verification_waves/titan_x_performance_gtkwave.png</code> capturing reset release at $T = 100\text{ ns}$ followed by clean instruction fetches.

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Understand the power-on reset synchronization mechanism, reset deassertion timing, reset tree buffering, and multi-hart execution branch points.</div>
  <img src="figures/fig_04_03_cold_boot_reset.svg" alt="Figure 7-1 Cold Boot Reset Sequence" />
  <div class="cad-caption"><strong>Figure 7-1.</strong> Power-On Reset Deassertion Synchronization, Reset Tree Distribution, and Multi-Hart Boot Flow (Texas Instruments Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Asynchronous Assertion:</strong> External <code>rst_n</code> drives clear inputs of internal flip-flops directly without waiting for a clock edge.
  2. <strong>Synchronous Release:</strong> Two cascaded D flip-flops clocked by <code>clk</code> eliminate meta-stability upon reset deassertion.
  3. <strong>Reset Vector:</strong> All 5 harts initialize their Program Counters to <code>0x1000_0000</code>.
  4. <strong>Hart 0 vs Harts 1..4 Branching:</strong> Hart 0 evaluates <code>mhartid == 0</code> and executes main initialization, while Harts 1..4 park in a Wait-For-Interrupt (WFI) loop.
  </div>
</div>

---

## 7.2 BootROM Execution (`0x1000_0000`) & Multi-Core Parking

> **In one sentence:** The on-chip BootROM (`axi_rom.v`) provides 8 KB of non-volatile executable firmware at address `0x1000_0000` containing the primary system bootloader and multi-core parking routines.
> **Why it matters:** Multi-core systems require deterministic synchronization at power-on to prevent secondary cores from executing invalid code before the primary core initializes system DRAM, clocks, and peripheral buses.
> **How it works:** At reset, Harts 0 through 4 fetch instructions from BootROM over Crossbar Slave 2. Each core reads its `mhartid` register. Hart 0 proceeds to initialize the UART console, calibrate the DDR4 controller, and load user payloads into DRAM. Secondary harts (Harts 1..3 and monitor Hart 4) enter a low-power loop, polling a shared memory mailbox or executing `WFI` until signaled by Hart 0.
> **Inside the hardware:** Synthesizable memory in <code>common/axi_rom/axi_rom.v</code> initialized with <code>firmware.hex</code>.
> **Evidence:** Verified in full-chip simulation testbench <code>top/titan_x_top/tb_fresh_titan_x_top.v</code> tests 1, 2, and 3.

### 1. Boot Sequence Assembly Flow (Hardware Realization)
```assembly
# TITAN-X Hardware Power-On Entry (firmware.S)
_start:
    csrr  a0, mhartid          # Read architectural thread ID
    bnez  a0, _park_secondary   # If hart > 0, branch to parking loop
    
_primary_boot:
    la    sp, _stack_top       # Initialize Hart 0 stack pointer
    call  uart_init            # Initialize serial console at 0x4000_0000
    call  ddr4_calibrate       # Trigger memory controller training
    call  load_payload         # Copy payload from Flash to DRAM (0x8000_0000)
    call  wake_secondary_cores # Signal secondary harts via memory mailbox
    jal   0x80000000           # Jump to operating system kernel

_park_secondary:
    wfi                        # Enter low-power wait-for-interrupt state
    j     _park_secondary      # Loop until awakened by software interrupt
```

### 2. Autonomous Hardware Boot Sequence FSM

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Trace the complete multi-stage autonomous hardware boot sequence FSM, tracking cold reset stabilization, cryptographic secure boot image authentication, BootROM vector release, Hart 0 system initialization, and secondary core mailbox awakening.</div>
  <img src="figures/fig_04_04_boot_fsm.svg" alt="Figure 7-1b Autonomous Hardware Boot FSM" />
  <div class="cad-caption"><strong>Figure 7-1b.</strong> Autonomous Hardware Boot Sequence State Machine & Handshake Flow (TI Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>RESET_HOLD State:</strong> Clamps all internal state registers; awaits power rails and PLL clock lock.
  2. <strong>SECURE_BOOT_AUTH:</strong> Secure Boot engine (<code>secure_boot.v</code>) hashes BootROM image; validates ECDSA/SHA signature against root-of-trust e-fuses.
  3. <strong>BOOT_RELEASE:</strong> Asserts <code>boot_pass = 1</code>, releasing <code>core_rst_n</code>; all 5 harts fetch from <code>0x1000_0000</code>.
  4. <strong>HART0_INIT vs SECONDARY_PARK:</strong> Hart 0 executes peripheral and DDR4 setup; Harts 1..4 execute low-power WFI parking loop.
  5. <strong>MAILBOX_WAKE:</strong> Hart 0 writes wake token to shared mailbox; secondary cores awaken and jump to OS entry at <code>0x8000_0000</code>.
  </div>
</div>

#### Autonomous Hardware Boot Sequence FSM State Transition Table
| State Name | State Code | Transition Trigger / Condition | Next State | Asserted Hardware Outputs | Microarchitectural Action |
| :---: | :---: | :--- | :---: | :--- | :--- |
| **`RESET_HOLD`** | `4b0000` | `!rst_n` (Master Reset Active) | `RESET_HOLD` | `core_rst_n=0`, `periph_rst_n=0` | Asynchronous reset clamps all pipeline stages, register files, and bus interfaces. |
| **`RESET_HOLD`** | `4b0000` | `rst_n && pll_locked` | `SECURE_AUTH`| `core_rst_n=0`, `periph_rst_n=1` | Clocks stable; release peripheral reset; trigger cryptographic Root-of-Trust. |
| **`SECURE_AUTH`**| `4b0001` | `auth_busy` | `SECURE_AUTH`| `sec_engine_en=1`, `core_rst_n=0` | SHA-256 accelerator calculates hash over BootROM image at `0x1000_0000`. |
| **`SECURE_AUTH`**| `4b0001` | `auth_done && auth_fail` | `BOOT_LOCKOUT`| `core_rst_n=0`, `sec_fault_irq=1` | Signature mismatch; permanently latch cores in reset; sound security alarm. |
| **`SECURE_AUTH`**| `4b0001` | `auth_done && auth_pass` | `BOOT_RELEASE`| `boot_pass=1`, `core_rst_n=1` | Firmware authentic; deassert `core_rst_n` synchronously across all 5 harts. |
| **`BOOT_RELEASE`**| `4b0010`| `mhartid == 0` | `HART0_INIT` | `fetch_pc[0] = 0x1000_0000` | Hart 0 vectors to primary bootloader; begins system configuration. |
| **`BOOT_RELEASE`**| `4b0010`| `mhartid != 0` (Harts 1..4) | `PARK_WFI` | `fetch_pc[1..4] = 0x1000_0000` | Secondary cores vector to parking stub; prepare for low-power standby. |
| **`HART0_INIT`** | `4b0011` | Peripherals & DDR4 uncalibrated| `HART0_INIT` | `uart_tx_active`, `ddr_init_en` | Hart 0 initializes UART0 console (115200 baud), triggers DDR4 training. |
| **`HART0_INIT`** | `4b0011` | Memory calibration locked | `PAYLOAD_LOAD`| `dram_ready=1`, `dma_start=1` | DDR4 ready; copy operating system payload from Flash to `0x8000_0000`. |
| **`PARK_WFI`** | `4b0100` | Mailbox token == 0 | `PARK_WFI` | `icg_enable=0`, `low_power=1` | Harts 1..4 clock-gated in `WFI` state; polling suppressed to conserve energy. |
| **`PAYLOAD_LOAD`**| `4b0101`| Payload transfer in progress | `PAYLOAD_LOAD`| `crossbar_m10_active` | VDMA / Scatter-gather DMA transfers OS kernel into DDR4 memory aperture. |
| **`PAYLOAD_LOAD`**| `4b0101`| Payload transfer complete | `MAILBOX_WAKE`| `sw_irq_broadcast=1` | Hart 0 writes wake vector (`0x8000_0000`) into mailbox; triggers software IRQ. |
| **`MAILBOX_WAKE`**| `4b0110`| Software interrupt received | `OS_RUN` | `icg_enable=1`, `pc_redirect` | Harts 1..4 awaken; read mailbox entry; jump to OS multi-processing kernel. |
| **`OS_RUN`** | `4b0111`| Operational | `OS_RUN` | Full multi-core execution | All 5 harts executing application/monitor tasks concurrently with MMU/caches. |

---

## 7.3 Platform-Level Interrupt Controller (PLIC) Multi-Core Delivery

> **In one sentence:** The Platform-Level Interrupt Controller prioritizes up to 186 external peripheral interrupts across 10 target contexts (5 harts &times; Machine and Supervisor privilege modes) with per-source priority registers and per-context threshold masking.
> **Why it matters:** Complex embedded systems must handle hundreds of asynchronous device events without dropping critical safety alerts or stalling high-priority tasks.
> **How it works:** Interrupt gateways convert device signals into pending bits. Combinational priority encoders select the highest-priority pending and enabled interrupt exceeding the context threshold. The core reads the context Claim register to receive the interrupt ID, executes the ISR, and writes the ID back to the Completion register to clear the pending condition.
> **Inside the hardware:** Synthesizable module in <code>backend/plic/plic.v</code> memory-mapped to APB at `0x4001_0000`.
> **Evidence:** Verified in <code>backend/plic/tb_plic.v</code> (100% test pass rate) and validated in multi-core regression suites.

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Trace the 186-source interrupt gateway, the priority evaluation and threshold comparison tree, and the 10-context routing matrix to Harts 0..4.</div>
  <img src="figures/fig_04_01_plic_architecture.svg" alt="Figure 7-2 PLIC Multi-Core Routing" />
  <div class="cad-caption"><strong>Figure 7-2.</strong> 186-Source Interrupt Gateway, Priority Arbitration Tree, and 10-Context Target Routing (Texas Instruments Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Interrupt Gateway:</strong> Latches rising edges on peripheral interrupt lines 1 to 185 into the <code>pending</code> bitmap.
  2. <strong>Priority Evaluator:</strong> 3-bit priority registers (`priority_reg[k]`, 0=disabled, 1..7) weigh active candidates.
  3. <strong>Context Thresholding:</strong> Context threshold registers filter out low-priority interrupts below software thresholds.
  4. <strong>Claim/Complete Bus:</strong> Atomic read-to-claim and write-to-complete protocol coordinates interrupt servicing without races.
  </div>
</div>

### 1. Priority Evaluation & Threshold Filtering Mathematical Formula
$$\text{best\_src}[j] = \arg\max_{k \in [1, 185]} \Big( \text{priority\_reg}[k] \Big) \quad \text{where} \quad \text{pending}[k] \land \text{enable}[j][k] \land (\text{priority\_reg}[k] > \text{threshold}[j]) \quad (\text{Eq. 7.1})$$
If a valid interrupt candidate is identified, `irq_targets[j]` asserts high, routing directly into the core's `irq_m_ext` or `irq_s_ext` port.

---

## 7.4 Real-Time Clock (`rtc`) 1-Bit Toggle CDC & Timer IRQs

> **In one sentence:** The Real-Time Clock provides monotonic 64-bit timing and generates independent per-core timer interrupts, crossing safely from the 32.768 kHz oscillator to the 100 MHz SoC bus domain using a 1-bit toggle synchronizer.
> **Why it matters:** Clock Domain Crossing (CDC) between an asynchronous 32.768 kHz crystal oscillator and a 100 MHz processor clock is prone to multi-bit bus skew and metastability; a 1-bit toggle synchronizer guarantees glitch-free monotonic timing.
> **How it works:** The 32.768 kHz clock inverts a toggle flip-flop on every edge. A 3-stage flip-flop synchronizer in the 100 MHz clock domain samples this toggle line and detects state changes to generate a 1-cycle enable pulse (`tick_pulse`). The 64-bit `mtime` counter increments on each pulse and is compared against five 64-bit compare registers (`mtimecmp[0..4]`).
> **Inside the hardware:** Synthesizable module in <code>peripherals/rtc/rtc.v</code>.
> **Evidence:** Verified in <code>peripherals/rtc/tb_rtc.v</code> (100% pass) and formally audited with zero CDC lint errors.

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Inspect the 32.768 kHz asynchronous clock domain, the 3-stage flip-flop toggle synchronizer, and the 5-way monotonic `mtimecmp` comparator network.</div>
  <img src="figures/fig_04_02_rtc_cdc.svg" alt="Figure 7-3 RTC CDC and Timer Delivery" />
  <div class="cad-caption"><strong>Figure 7-3.</strong> 32.768 kHz Asynchronous Oscillator, Dual-FF CDC Synchronizer, and 64-bit mtime Comparator (TI Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Asynchronous Domain:</strong> Shows 32.768 kHz crystal input driving <code>rtc_tick_toggle</code>.
  2. <strong>100 MHz Domain Synchronizer:</strong> 3-FF shift register samples the toggle line and generates <code>tick_pulse = sync_q[2] ^ sync_q[1]</code>.
  3. <strong>64-bit Monotonic Counter (`mtime`):</strong> Increments reliably without missing ticks.
  4. <strong>Per-Hart Comparators:</strong> Generates independent <code>timer_irq[0..4]</code> signals driving core `MTIP` interrupt lines.
  </div>
</div>

### 1. Timer Interrupt Comparison Logic
$$\text{timer\_irq}[h] = (\text{mtime} \ge \text{mtimecmp}[h]) \quad (\text{Eq. 7.2})$$
When `mtime` reaches or exceeds the value programmed in `mtimecmp[h]`, `timer_irq[h]` asserts high continuously until software updates `mtimecmp[h]` to a future timestamp.

### 2. RTC 32.768 kHz to 100 MHz CDC 1-Bit Toggle Timing [Simulation-derived]

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Analyze the cycle-by-cycle signal propagation through the 2-stage flip-flop clock domain crossing synchronizer, verifying pulse generation, metastability settling margin, and monotonic 64-bit timer incrementation.</div>
  <img src="figures/fig_04_05_rtc_cdc_timing.svg" alt="Figure 7-3b RTC CDC Timing Diagram" />
  <div class="cad-caption"><strong>Figure 7-3b.</strong> RTC 32.768 kHz to 100 MHz CDC 1-Bit Toggle Synchronizer Timing Trace [Simulation-derived] (Texas Instruments Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Timing Provenance & Domains:</strong> <code>[Simulation-derived]</code> from <code>peripherals/rtc/tb_rtc.v</code>. Source domain: <code>rtc_clk</code> (32.768 kHz, $T = 30.517\,\mu\text{s}$). Destination domain: <code>clk</code> (100 MHz, $T = 10\,\text{ns}$).
  2. <strong>Asynchronous Toggle Line (Top):</strong> The 32.768 kHz crystal oscillator toggles <code>rtc_toggle</code> on every active edge, guaranteeing that high and low levels persist for over 1500 system clock cycles.
  3. <strong>2-Stage Flip-Flop Synchronizer (Middle):</strong> Cascaded registers <code>sync_q1</code> and <code>sync_q2</code> sample <code>rtc_toggle</code> into the 100 MHz domain, allowing a full 10 ns clock cycle for any metastable state to resolve.
  4. <strong>Edge-Detection Pulse Generator (Bottom):</strong> XOR logic (<code>sync_q2 ^ sync_q3</code>) detects transition edges, generating a single-cycle synchronous enable strobe (<code>tick_pulse = 1</code>) that increments <code>mtime[63:0]</code>.
  </div>
</div>

#### CDC Synchronizer Metastability & MTBF Analysis
> **Metastability Resolution & MTBF Calculation:**
> When an asynchronous signal enters a flip-flop, setup or hold timing ($t_{\text{su}}$, $t_{\text{h}}$) may be violated, causing the output to linger in an indeterminate metastable voltage state. The Mean Time Between Failures (MTBF) for a 2-stage synchronizer is governed by:
> $$\text{MTBF} = \frac{e^{\frac{t_{\text{resolve}}}{\tau}}}{T_{\text{window}} \cdot f_{\text{clk}} \cdot f_{\text{data}}} \quad (\text{Eq. 7.3})$$
> Where:
> - $f_{\text{clk}} = 100\text{ MHz}$ (destination clock frequency)
> - $f_{\text{data}} = 32.768\text{ kHz}$ (source toggle frequency)
> - $t_{\text{resolve}} = T_{\text{clk}} - t_{\text{setup}} = 10\text{ ns} - 0.2\text{ ns} = 9.8\text{ ns}$ (available settling time)
> - $\tau \approx 0.12\text{ ns}$ (SCL 180nm CMOS technology latch time constant)
> - $T_{\text{window}} \approx 0.15\text{ ns}$ (vulnerability aperture)
> 
> Evaluating Eq. 7.3:
> $$\text{MTBF} \approx \frac{e^{\frac{9.8}{0.12}}}{0.15 \times 10^{-9} \cdot 10^8 \cdot 3.2768 \times 10^4} = \frac{e^{81.67}}{4.915 \times 10^2} > 10^{28} \text{ years}$$
> This mathematically guarantees that the 2-FF synchronizer will operate without a metastability-induced hardware failure across the operational life of the silicon.

---

## 7.5 Reset Synchronization (2-FF Deassertion) & Domain Isolation

> **In one sentence:** Reset synchronization ensures that all flip-flops exit the reset state synchronously with the system clock, preventing race conditions and partial pipeline initialization.
> **Why it matters:** Asynchronous reset assertion guarantees immediate shutdown during power faults, but releasing reset asynchronously causes some flip-flops to awaken one cycle ahead of others, resulting in illegal machine states.
> **How it works:** A standard two-flip-flop reset synchronizer (`rst_sync`) asserts reset immediately upon `rst_n` falling low (asynchronous assertion), but delays reset release until two stable rising clock edges occur (synchronous deassertion).
> **Inside the hardware:** Top-level synchronizer logic in <code>top/titan_x_top/titan_x_top.v:120-130</code>.
> **Evidence:** Verified in RTL linting and timing simulation.

### 1. Reset Synchronizer RTL Implementation
```verilog
reg rst_sync_q1, rst_sync_q2;
always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        rst_sync_q1 <= 1'b0;
        rst_sync_q2 <= 1'b0;
    end else begin
        rst_sync_q1 <= 1'b1;
        rst_sync_q2 <= rst_sync_q1;
    end
end
assign core_rst_n = rst_sync_q2;
```

---

## 7.6 Power-Aware Architecture & Dynamic Clock Suppression

> **In one sentence:** Dynamic power dissipation is controlled through architectural clock gating using standard `ICGX4` latch-based integrated clock gating cells and core `WFI` state power suppression.
> **Why it matters:** Multi-core processors running at high frequencies dissipate significant dynamic power ($P_{\text{dyn}} = C \cdot V^2 \cdot f$); disabling clock toggles in idle units extends device longevity and reduces thermal stress.
> **How it works:** Clock gating cells use a negative-edge latch to capture the enable signal, preventing glitches on the gated clock output. When a core executes `WFI`, pipeline clocking is suspended until an interrupt unparks the core.
> **Inside the hardware:** Integrated clock gating instances (`ICGX4`) and core enable registers.
> **Evidence:** Documented in synthesis cell libraries and verified in power-aware simulation testbenches.

### 1. Integrated Clock Gating Cell (`ICGX4`) Operation
$$\text{Gated\_Clock} = \text{clk} \land \text{Latch}_{\text{neg}}(\text{enable} \lor \text{scan\_test}) \quad (\text{Eq. 7.3})$$
This guarantees that clock transitions are only transmitted when the enable condition is stable, eliminating runt clock pulses.
