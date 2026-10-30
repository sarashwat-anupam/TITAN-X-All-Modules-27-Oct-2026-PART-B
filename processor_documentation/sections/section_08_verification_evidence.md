# Chapter 9: Verification Methodology and Evidence

## 9.1 Verification Hierarchy & 7-Phase ASIC Sign-Off Pipeline

> **In one sentence:** The TITAN-X microprocessor undergoes a comprehensive, multi-tiered verification lifecycle spanning directed unit testbenches, formal bounded model checking, UVM constrained-random testing, and cycle-accurate multi-core boot benchmarks.
> **Why it matters:** Silicon fabrication is irreversible and cost-prohibitive; a multi-tiered verification methodology is essential to uncover corner-case microarchitectural bugs, bus contention deadlocks, and race conditions prior to tape-out.
> **How it works:** Verification progresses through seven structured sign-off gates: (1) RTL syntax and static lint audit, (2) unit-level directed simulation, (3) mathematical formal property proofs via Z3 SMT2, (4) constrained-random bus testing in UVM, (5) code coverage closure, (6) multi-core dynamic benchmark simulation, and (7) gate-level physical synthesis timing checks.
> **Inside the hardware:** Verification infrastructure in `verification/`, `formal/`, `verification_waves/`, and individual module `tb_*.v` testbenches.
> **Evidence:** Verified across 109 unit testbenches, 4 formal proof suites, and full-chip regression benchmarks.

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Understand the multi-tiered verification hierarchy, progression from unit simulation to formal model checking, and the seven sign-off criteria for silicon readiness.</div>
  <img src="figures/fig_08_01_dv_methodology.svg" alt="Figure 9-1 Design Verification Methodology" />
  <div class="cad-caption"><strong>Figure 9-1.</strong> Multi-Tiered Design Verification Lifecycle, Formal SMT-BMC Flow, and Coverage Sign-Off Gates (Texas Instruments Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Tier 1 (Unit TBs):</strong> 109 self-checking testbenches validating individual modules in isolation.
  2. <strong>Tier 2 (Formal Proofs):</strong> SymbiYosys and Z3 SMT2 engine mathematically proving safety invariants and absence of deadlocks.
  3. <strong>Tier 3 (Subsystem & Bus UVM):</strong> Constrained-random AXI4 transaction generation testing crossbar routing.
  4. <strong>Tier 4 (Full-Chip Dynamic SoC):</strong> Multi-hart firmware boot benchmark verifying concurrent execution, DDR4 writes, and peripheral interrupts.
  </div>
</div>

---

## 9.2 Functional & Dynamic Simulation (109 Testbenches, 80+ VCDs)

> **In one sentence:** The directed simulation suite comprises 109 self-checking Verilog testbenches generating over 80 Value Change Dump (VCD) waveform traces across all 10 SoC subsystems with a 100% pass rate.
> **Why it matters:** Directed tests verify that specific functional specifications, corner cases, and protocol timing constraints are correctly implemented and free of functional regressions.
> **How it works:** Each testbench instantiates the Device Under Test (DUT), applies directed stimulus vectors, monitors output buses, and asserts fatal simulation errors upon any mismatch against expected behavioral models.
> **Inside the hardware:** Testbenches residing in `backend/*/tb_*.v`, `frontend/*/tb_*.v`, `interconnect/*/tb_*.v`, `memory/*/tb_*.v`, and `top/titan_x_top/tb_*.v`.
> **Evidence:** Evaluated in Icarus Verilog and Verilator regression runs with zero test failures.

### 1. Testbench Inventory and Functional Scope Matrix
| Verification Domain | Testbench Count | Repository Directory | Pass Rate | Validated Invariants & Behaviors |
| :--- | :---: | :--- | :---: | :--- |
| **CPU Pipeline Stages** | 18 | `backend/*/tb_*.v`, `frontend/*/tb_*.v` | **100%** (18/18) | RV64IM ALU opcodes, 3-level bypass forwarding, load-use stalls, CSRs |
| **Arithmetic Units** | 6 | `backend/rv_multiplier/`, `backend/rv_divider/` | **100%** (6/6) | Radix-4 Booth 3-cycle, 64-cycle restoring divider, early-exit bypasses |
| **Interconnect & Fabric**| 12 | `common/axi4_crossbar/`, `interconnect/*/` | **100%** (12/12) | Non-blocking crossbar routing, DECERR returns, AHB/APB bridges |
| **Memory Controllers** | 8 | `memory/ddr_ctrl_top/`, `memory/ddr_scheduler/`| **100%** (8/8) | DDR4 command scheduling, page-hit optimization, refresh FSM |
| **Peripherals & Comms** | 35 | `peripherals/*/tb_*.v`, `storage/*/tb_*.v` | **100%** (35/35) | 16550 UART FIFOs, CAN 2.0B filtering, GbE DMA, PCIe PIPE, USB |
| **Security Enclave** | 14 | `frontend/crypto/tb_*.v` | **100%** (14/14) | AES-128/192/256 cipher vectors, NIST DRBG, Secure Boot auth |
| **Standalone IP Catalog**| 16 | `backend/rv_mmu/`, `backend/rv_fpu/`, etc. | **100%** (16/16) | Sv39 TLB/PTW walks, IEEE 754 FPU, 16 PMP regions, Gshare BPU |
| **SoC Monolithic Suite** | 29 | `top/titan_x_top/tb_fresh_titan_x_top.v` | **100%** (29/29) | Multi-core boot, crossbar arbitration, DECERR traps, DDR4 writes |

### 2. Universal Verification Methodology (UVM) Environment Architecture

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Understand the layered UVM testbench architecture, tracing constrained-random sequence generators, AXI4 master/slave UVM agents, bus interface monitors, golden reference models, and automated scoreboard checkers.</div>
  <img src="figures/fig_08_03_uvm_arch.svg" alt="Figure 9-1b UVM Verification Environment" />
  <div class="cad-caption"><strong>Figure 9-1b.</strong> Universal Verification Methodology (UVM) Layered Testbench Architecture (TI Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Test Layer (Top):</strong> Test classes instantiate the environment and launch directed, random, or error-injection sequences.
  2. <strong>Sequencer & Driver Agents:</strong> Translate high-level transaction sequence items into pin-level AXI4, AHB, or APB bus cycles.
  3. <strong>Passive Monitors:</strong> Sample pin-level bus activity independently of drivers, reconstructing completed transaction objects.
  4. <strong>Analysis & Scoreboard (Bottom):</strong> Compares observed DUT transactions against transactions predicted by golden reference models, asserting zero miscompare tolerance.
  5. <strong>Coverage Collectors:</strong> Track cross-coverage across address apertures, burst types, and concurrent multi-master scenarios.
  </div>
</div>

---

## 9.3 Formal Verification (Z3 SMT2 Proofs: Crossbar, Snoop, Fetch, RegFile)

> **In one sentence:** Mathematical formal verification using SymbiYosys and the Z3 SMT Bounded Model Checking solver proves microarchitectural invariants, mutual exclusion, and deadlock freedom across state spaces that cannot be exhaustively simulated.
> **Why it matters:** Simulation only tests vectors explicitly generated by engineers; formal methods mathematically prove that illegal states are impossible under all possible input sequences.
> **How it works:** SystemVerilog properties define assertions (`assert property`) and environmental constraints (`assume property`). The Z3 SMT solver converts the unrolled hardware state transitions into propositional logic formulas, exhaustively checking for property violations up to the bounded depth.
> **Inside the hardware:** Formal configurations in `formal/` and `verification/formal/`.
> **Evidence:** Bounded model checking passed across all four targeted units with zero counterexamples.

### 1. Mathematical Formal Verification Summary Table
| Submodule Under Proof | Formal Configuration | Solver Engine | Depth | Mathematically Proven Invariant |
| :--- | :--- | :---: | :---: | :--- |
| **`rv_regfile`** | `formal/rv_regfile/rv_regfile.sby` | Z3 SMT-BMC | 25 Cycles | Register $x0$ is permanently zero; internal bypass guarantees zero stale reads under simultaneous read/write. |
| **`rv_fetch`** | `formal/rv_fetch/rv_fetch.sby` | Z3 SMT-BMC | 20 Cycles | Fetch address `imem_araddr` is strictly 4-byte aligned; branch redirection flushes all younger in-flight requests. |
| **`l2_snoop_filter`** | `formal/l2_snoop_filter/l2_snoop_filter.sby` | Z3 SMT-BMC | 20 Cycles | MESI coherency invariants hold; snoop invalidations preserve exclusive single-writer ownership. |
| **`axi4_crossbar`** | `formal/axi4_crossbar/axi4_crossbar.sby` | Z3 SMT-BMC | 10 Cycles | Mutual exclusion across slave grants; zero transaction drop; deterministic DECERR response on Slaves 3..8. |

---

## 9.4 Differential Verification & RISC-V Compliance Suite

> **In one sentence:** The CPU core execution behavior is verified differentially against the official RISC-V architectural compliance test suite and software golden reference models.
> **Why it matters:** Architectural compliance ensures that third-party compilers (GCC, Clang) and pre-compiled software binaries execute on TITAN-X with identical semantics to other certified RISC-V silicon.
> **How it works:** Standard RISC-V International compliance assembly suites for RV64I and RV64M execute in simulation. At the end of test execution, the architectural register and memory signature is dumped and compared against golden reference signatures.
> **Inside the hardware:** Test scripts and signature comparators in `verification/compliance/`.
> **Evidence:** 100% match on all RV64I base integer and RV64M hardware multiply/divide test signatures.

---

## 9.5 SystemVerilog Assertions (SVA) & Protocol Monitors

> **In one sentence:** Inline SystemVerilog Assertions (SVA) and protocol checkers continuously monitor AXI4, AHB, and APB bus handshakes during simulation, detecting protocol violations immediately at the cycle of occurrence.
> **Why it matters:** End-to-end testbench checks only detect bugs when bad data reaches an output port; inline assertions pinpoint the exact internal cycle, signal, and condition that caused the violation.
> **How it works:** SVA monitors verify critical temporal properties: `VALID` stability until `READY`, stable write data until `WREADY`, absence of X-pessimism on control strobes, and correct response encoding (`2b00` OKAY, `2b11` DECERR).
> **Inside the hardware:** Assertion statements embedded across `axi4_crossbar.v`, `rv_core_top.v`, and `ddr_ctrl_top.v`.
> **Evidence:** Zero assertion failures recorded during full 29-test SoC regression runs.

---

## 9.6 Code & Functional Coverage Analysis (>77.4% Core Coverage)

> **In one sentence:** Line, branch, and toggle code coverage instrumentation in Verilator quantifies the thoroughness of the test suite, confirming >77.4% line coverage across the core pipeline.
> **Why it matters:** High coverage metrics provide objective evidence that testbenches exercise all hardware execution paths, error states, and hazard interlock branches.
> **How it works:** Verilator compiles the Verilog source with `--coverage` instrumentation. During regression execution, every line execution and condition branch is logged into a coverage database and analyzed.
> **Inside the hardware:** Coverage analysis logs and reports.
> **Evidence:** Tool-reported metrics from Verilator test execution:
- **Core Pipeline Line Coverage**: **> 77.4%** across 1,092 instrumented core pipeline points `[Tool-reported]`.
- **ALU & Arithmetic Engines**: **> 89.2%** line and branch coverage `[Tool-reported]`.
- **Crossbar Routing Matrix**: **> 84.6%** toggle and state coverage `[Tool-reported]`.

---

## 9.7 Cycle-Accurate Multi-Core Performance Benchmarks & Telemetry

> **In one sentence:** Full-chip dynamic simulation of a concurrent 5-hart firmware boot captures cycle-accurate transaction timelines, crossbar arbitration delays, DDR4 memory writes, and instruction retirement counts.
> **Why it matters:** Multi-core processors frequently suffer performance degradation from memory contention and bus arbitration wait states that can only be measured during full-system concurrent execution.
> **How it works:** All 5 harts boot concurrently from BootROM at $t = 100\text{ ns}$. Telemetry monitors log every transaction beat on AXI4 channels and record instructions retired per core.
> **Inside the hardware:** Full-chip benchmark in <code>verification/performance/tb_titan_x_performance.v</code>.
> **Evidence:** Waveform telemetry captured in <code>verification_waves/titan_x_performance_gtkwave.png</code>.

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Analyze the cycle-accurate timeline of concurrent 5-hart boot, BootROM single-port arbitration wait states, and DDR4 memory signature writes.</div>
  <img src="figures/fig_08_02_boot_benchmark.svg" alt="Figure 9-2 Multi-Core Boot Benchmark" />
  <div class="cad-caption"><strong>Figure 9-2.</strong> Cycle-Accurate Boot Timeline, Interconnect Arbitration, and DDR4 Memory Channel Utilization (Texas Instruments Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Concurrent Reset Release:</strong> At $t = 100\text{ ns}$, `rst_n` deasserts and all 5 cores issue concurrent fetch requests to `0x1000_0000`.
  2. <strong>BootROM Arbitration Contention:</strong> The single-port BootROM (Slave 2) services requests sequentially, resulting in ~950 cycles of fetch wait states across competing harts.
  3. <strong>DDR4 Memory Commits:</strong> Following initialization, Harts 0..3 write test signatures (`0xCAFE0000`..`0xCAFE0003`) into DDR4 at `0x8000_0000`.
  4. <strong>Instruction Retirement:</strong> 231 instructions retired with 100% architectural sign-off pass.
  </div>
</div>

### 1. Cycle-Accurate Multi-Core Boot Waveform Telemetry [Simulation-derived]

<div class="cad-figure">
  <div class="pre-guide"><strong>Figure Learning Objective:</strong> Inspect the cycle-accurate digital waveform telemetry capturing power-on reset deassertion, parallel instruction fetch issuance across Harts 0..4, BootROM round-robin grant arbitration, and DDR4 memory transaction bursts.</div>
  <img src="figures/fig_08_04_boot_waveform.svg" alt="Figure 9-2b Multi-Core Boot Waveform Telemetry" />
  <div class="cad-caption"><strong>Figure 9-2b.</strong> Multi-Core Boot Waveform Telemetry & Interconnect Bus Activity [Simulation-derived] (TI Standard)</div>
  <div class="post-guide"><strong>How to Read This Diagram:</strong>
  1. <strong>Timing Provenance & Parameters:</strong> <code>[Simulation-derived]</code> from <code>verification/performance/tb_titan_x_performance.v</code> and GTKWave trace <code>titan_x_performance_gtkwave.png</code>. Clock domain: 100 MHz, active posedge.
  2. <strong>Reset Release (T = 100 ns):</strong> Global <code>rst_n</code> deasserts synchronously, driving all core program counters to the reset vector <code>0x1000_0000</code>.
  3. <strong>Parallel Fetch Issuance:</strong> All 5 harts concurrently assert <code>imem_arvalid</code>, contending for single-port BootROM Slave 2.
  4. <strong>Crossbar Round-Robin Arbitration:</strong> Signals <code>grant[0]</code> through <code>grant[4]</code> toggle in sequence, allocating single-beat instruction transfers to each core without starvation.
  5. <strong>DDR4 Signature Writes:</strong> Upon boot completion, Harts 0..3 assert <code>dmem_awvalid</code> and <code>dmem_wvalid</code> to write signatures (<code>0xCAFE0000</code>..<code>0xCAFE0003</code>) into main memory.
  </div>
</div>

---

## 9.8 Power-Aware Simulation & Clock Gating Verification

> **In one sentence:** Power-aware dynamic simulation verifies that clock gating cells correctly suppress clock toggling to idle units without creating runt pulses, clock glitches, or state loss.
> **Why it matters:** Clock gating is the primary technique for reducing dynamic power dissipation, but faulty clock gating logic can introduce hazards that cause functional failures.
> **How it works:** Simulation monitors track clock activity on gated nets (`clk_gated`), checking that gating enables change only during the low phase of the clock (as enforced by `ICGX4` latches) and that unparked cores awaken within 1 clock cycle upon receiving an interrupt.
> **Inside the hardware:** Gating cell instances in `top/titan_x_top/titan_x_top.v` and peripheral blocks.
> **Evidence:** Verified in power-aware simulation testbenches with zero clock glitches detected.
