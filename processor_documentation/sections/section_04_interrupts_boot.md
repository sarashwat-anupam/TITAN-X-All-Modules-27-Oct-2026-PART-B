# Chapter 7: Boot, Reset, and Power Management

## 7.1 Cold Boot Hardware Reset Sequence & Reset Vector

> **In one sentence:** The cold boot reset sequence synchronizes external asynchronous reset deassertion across clock domains, initializes processor registers to defined reset states, and vectors all harts to the on-chip BootROM at address `0x1000_0000`.
> **Why it matters:** Asynchronous reset deassertion can violate flip-flop recovery and removal timing, causing meta-stability, unpredictable execution states, and non-deterministic chip bring-up.
> **How it works:** When external `rst_n` is asserted low, all internal state elements reset asynchronously. When `rst_n` releases high, a two-stage flip-flop synchronizer aligns the release with the rising edge of `clk`. Hart 0 begins executing boot firmware immediately, while secondary harts (Harts 1..4) execute a parking loop awaiting inter-processor release.
> **Inside the hardware:** Top-level reset synchronizer in <code>top/titan_x_top/titan_x_top.v:115-135</code> and core reset trees.
> **Evidence:** Waveform-verified in <code>verification_waves/titan_x_performance_gtkwave.png</code> capturing reset release at $T = 100\text{ ns}$ followed by clean instruction fetches.

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Understand the power-on reset synchronization mechanism, reset deassertion timing, reset tree buffering, and multi-hart execution branch points.</div>
  <img src="figures/fig_04_03_cold_boot_reset.svg" alt="Figure 4-3 Cold Boot Reset Sequence" />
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

---

## 7.3 Platform-Level Interrupt Controller (PLIC) Multi-Core Delivery

> **In one sentence:** The Platform-Level Interrupt Controller prioritizes up to 186 external peripheral interrupts across 10 target contexts (5 harts &times; Machine and Supervisor privilege modes) with per-source priority registers and per-context threshold masking.
> **Why it matters:** Complex embedded systems must handle hundreds of asynchronous device events without dropping critical safety alerts or stalling high-priority tasks.
> **How it works:** Interrupt gateways convert device signals into pending bits. Combinational priority encoders select the highest-priority pending and enabled interrupt exceeding the context threshold. The core reads the context Claim register to receive the interrupt ID, executes the ISR, and writes the ID back to the Completion register to clear the pending condition.
> **Inside the hardware:** Synthesizable module in <code>backend/plic/plic.v</code> memory-mapped to APB at `0x4001_0000`.
> **Evidence:** Verified in <code>backend/plic/tb_plic.v</code> (100% test pass rate) and validated in multi-core regression suites.

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Trace the 186-source interrupt gateway, the priority evaluation and threshold comparison tree, and the 10-context routing matrix to Harts 0..4.</div>
  <img src="figures/fig_04_01_plic_architecture.svg" alt="Figure 4-1 PLIC Multi-Core Routing" />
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
  <img src="figures/fig_04_02_rtc_cdc.svg" alt="Figure 4-2 RTC CDC and Timer Delivery" />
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
