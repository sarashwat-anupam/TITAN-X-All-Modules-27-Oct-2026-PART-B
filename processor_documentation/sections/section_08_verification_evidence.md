# Part VIII: Verification Evidence & Test Traceability

## 8.1 Multi-Tier Verification Methodology

To ensure absolute silicon readiness and microarchitectural correctness, the SMVDU TITAN-X SoC undergoes rigorous multi-tier verification synthesizing the industry-standard 8-phase Design Verification (DV) workflow:


<div class="cad-figure">
  <img src="figures/fig_08_01_dv_methodology.svg" alt="Figure 8-1: Eight-Phase Industrial Design Verification Lifecycle, Formal BMC, and Coverage Sign-Off" />
  <div class="cad-caption"><strong>Figure 8-1.</strong> Eight-Phase Industrial Design Verification Lifecycle, Formal BMC, and Coverage Sign-Off</div>
</div>
</div>

---

## 8.2 Directed Simulation Suite (109 Unit TBs & SoC Integration)

The repository integrates **109 self-checking unit testbenches** and a comprehensive **29-test SoC regression suite** executed in Icarus Verilog and Verilator:

| Verification Scope | Total Testbenches | Testbench Location in Repository | Pass Rate | Key Validated Properties |
| :--- | :---: | :--- | :---: | :--- |
| **CPU Core Pipeline** | 18 | `backend/*/tb_*.v`, `frontend/*/tb_*.v` | **100%** (18/18) | RV64IM ISA opcodes, forwarding bypasses, hazard stalls, CSRs |
| **Arithmetic Units** | 6 | `backend/rv_multiplier/`, `backend/rv_divider/` | **100%** (6/6) | Radix-4 Booth 3-cycle, restoring divider early-exit & 64-cycle |
| **Interconnect & Fabric**| 12 | `common/axi4_crossbar/`, `interconnect/*/` | **100%** (12/12) | Non-blocking crossbar routing, DECERR returns, AHB/APB bridges |
| **Memory Controllers** | 8 | `memory/ddr_ctrl_top/`, `memory/ddr_scheduler/`| **100%** (8/8) | DDR4 command scheduling, page-hit optimization, refresh |
| **Peripherals & Comms** | 35 | `peripherals/*/tb_*.v`, `storage/*/tb_*.v` | **100%** (35/35) | 16550 UART FIFOs, CAN 2.0B filtering, GbE DMA, PCIe PIPE, USB |
| **Security Enclave** | 14 | `frontend/crypto/tb_*.v` | **100%** (14/14) | AES-128/192/256 cipher vectors, NIST DRBG, Secure Boot auth |
| **Standalone IP Catalog**| 16 | `backend/rv_mmu/`, `backend/rv_fpu/`, etc. | **100%** (16/16) | Sv39 TLB/PTW walks, IEEE 754 FPU, 16 PMP regions, Gshare BPU |
| **SoC Top-Level Suite** | 29 | `top/titan_x_top/tb_titan_x_top.v` | **100%** (29/29) | Multi-core concurrent boot, crossbar arbitration, memory writes |

---

## 8.3 Mathematical Formal Verification (SymbiYosys & Z3 SMT-BMC Proofs)

Four critical modules undergo mathematical formal property verification using SymbiYosys (SBY) and the Z3 SMT Bounded Model Checking (BMC) solver:

| Proved Module | SBY Configuration | Proof Engine | Bounded Depth | Proven Invariant / Specification |
| :--- | :--- | :---: | :---: | :--- |
| `rv_regfile` | `formal/rv_regfile/rv_regfile.sby` | Z3 SMT-BMC | 25 Cycles | Register $x0$ is permanently zero; internal bypass guarantees zero stale reads. |
| `rv_fetch` | `formal/rv_fetch/rv_fetch.sby` | Z3 SMT-BMC | 20 Cycles | `imem_araddr` is strictly 4-byte aligned; branch redirection flushes younger fetches. |
| `l2_snoop_filter` | `formal/l2_snoop_filter/l2_snoop_filter.sby` | Z3 SMT-BMC | 20 Cycles | MESI coherency invariants; snoop invalidations preserve exclusive ownership. |
| `axi4_crossbar` | `formal/axi4_crossbar/axi4_crossbar.sby` | Z3 SMT-BMC | 10 Cycles | Non-blocking arbitration; zero transaction drops; DECERR returns on Slaves 3..8. |

---

## 8.4 UVM Constrained-Random Interconnect Verification Environment

The central AXI4 crossbar is verified via an IEEE 1800.2 UVM environment (`verification/uvm_interconnect/tb_axi4_crossbar_uvm.sv`):
- **Active UVM Agents**: 15 AXI4 master verification IPs generating randomized address bursts, burst lengths ($1$ to $256$ beats), and interleaved IDs.
- **Scoreboard & Coverage**: Scoreboard checks end-to-end data integrity across 9 slave targets, verifying 100 randomized multi-burst transactions with **zero data corruption errors**.

---

## 8.5 Verilator Code Coverage Closure Analysis

Hardware code coverage was evaluated using Verilator line coverage instrumentation across the synthesizable RTL:
- **Core Pipeline Line Coverage**: **> 77.4%** across 1,092 instrumented core pipeline points.
- **ALU & Arithmetic Engines**: **> 89.2%** line and branch coverage.
- **Crossbar Routing Logic**: **> 84.6%** toggle and state coverage.

---

## 8.6 Authentic Multi-Core Firmware Boot Benchmark & Contention Analysis


<div class="cad-figure">
  <img src="figures/fig_08_02_boot_benchmark.svg" alt="Figure 8-2: Cycle-Accurate Boot Timeline, Interconnect Arbitration, and DDR4 Memory Channel Utilization" />
  <div class="cad-caption"><strong>Figure 8-2.</strong> Cycle-Accurate Boot Timeline, Interconnect Arbitration, and DDR4 Memory Channel Utilization</div>
</div>
</div>

### Telemetry Benchmark Observations
1. **Concurrent Reset Release**: At $t = 100$ ns, reset deasserts. All five cores simultaneously request instructions from `0x1000_0000`.
2. **BootROM Arbitration Wait States**: Because the BootROM is a single-port slave on Crossbar Slave 2, cores experience ~950 cycles of fetch wait states as the arbiter sequentially services requests.
3. **DDR4 Memory Commits**: Following initialization, Harts 0..3 write test signatures (`0xCAFE0000` to `0xCAFE0003`) into DDR4 memory at base `0x8000_0000`. Full write responses (`B Channel OKAY`) confirm memory fabric integrity.
4. **Retired Instruction Count**: 231 instructions retired with 100% architectural sign-off pass.
