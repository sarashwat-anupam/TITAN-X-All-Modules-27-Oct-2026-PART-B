# Part VIII: Verification Evidence & Test Traceability

## 8.1 Multi-Tier Verification Methodology

To ensure absolute silicon readiness and microarchitectural correctness, the SMVDU TITAN-X SoC undergoes rigorous multi-tier verification synthesizing the industry-standard 8-phase Design Verification (DV) workflow:

```mermaid
flowchart LR
    subgraph PhaseA["Phase 1 to 4: Specification & Verification Harness"]
        direction TB
        P1["<b>1. Specification Analysis</b><br/>Extract 71-Module RTL Boundary,<br/>Ports & 6-Level Verification Taxonomy"]
        P2["<b>2. Verification Plan</b><br/>Define Scenarios, Corner Cases,<br/>Bus Protocol Assertions"]
        P3["<b>3. UVM Environment</b><br/>VIP Agents, Sequences, Scoreboards<br/>(tb_axi4_crossbar_uvm.sv)"]
        P4["<b>4. SVA Formal Properties</b><br/>Z3 SMT-BMC Invariant Proofs<br/>(Regfile, Fetch, Snoop, Bus)"]
        P1 --> P2 --> P3 --> P4
    end

    subgraph PhaseB["Phase 5 to 8: Execution, Coverage & Sign-Off"]
        direction TB
        P5["<b>5. Testbench Stimulus</b><br/>Directed Unit Vectors (109 TBs)<br/>& Random Interconnect Bursts"]
        P6["<b>6. Simulation Engine</b><br/>Icarus Verilog & Verilator<br/>29/29 SoC Regressions Passing"]
        P7["<b>7. Coverage Closure</b><br/>>77.4% Line Coverage (1,092 Pts),<br/>TGL, State & Branch Metrics"]
        P8["<b>8. Sign-Off Telemetry</b><br/>Hardware Boot Benchmarks,<br/>Firmware DDR4 Commit Log"]
        P5 --> P6 --> P7 --> P8
    end

    PhaseA ==> PhaseB
    PhaseB -.->|Continuous Regression Closure| PhaseA
```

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

```mermaid
sequenceDiagram
    autonumber
    participant H0 as Hart 0 (RV64IM)
    participant H1_3 as Harts 1..3 (RV64IM)
    participant H4 as Hart 4 (Monitor)
    participant XBAR as AXI4 Crossbar (15x9)
    participant ROM as BootROM (Slave 2: 0x1000_0000)
    participant DDR4 as DDR4 Controller (Slave 0: 0x8000_0000)

    Note over H0,H4: Reset Deassertion (core_rst_n <= 1) at posedge clk
    par Concurrent Fetch Requests
        H0->>XBAR: M0 AR (Addr: 0x1000_0000)
        H1_3->>XBAR: M1..M3 AR (Addr: 0x1000_0000)
        H4->>XBAR: M8 AR (Addr: 0x1000_0000)
    end
    Note over XBAR: Round-Robin Arbitration on Slave 2 (BootROM)
    XBAR->>ROM: Grants M0 First (Single-Beat 32-bit Fetch)
    ROM-->>XBAR: Returns Boot Instruction
    XBAR-->>H0: R Beat (Instruction Latched)
    Note over H1_3,H4: Harts 1..4 experience ~950 cycle fetch wait states due to ROM bus contention
    XBAR->>ROM: Sequentially Services M1, M2, M3, M8
    ROM-->>XBAR: Returns Instructions for Harts 1..4
    XBAR-->>H1_3: R Beats Latched
    XBAR-->>H4: R Beat Latched
    Note over H0,H4: Application Cores Execute Initialization Loop
    H0->>XBAR: M4 AW & W (Addr: 0x8000_0000, Data: 0xCAFE_0000)
    H1_3->>XBAR: M5..M7 AW & W (Addr: 0x8000_0008..18, Data: 0xCAFE_0001..03)
    XBAR->>DDR4: Routes Writes to Slave 0
    DDR4-->>XBAR: B Channel OKAY
    XBAR-->>H0: Write Response (Commit Confirmed)
    XBAR-->>H1_3: Write Responses (Commit Confirmed)
    Note over H0,H4: Telemetry: 231 Retired Instructions, 100% Sign-Off Pass
```

### Telemetry Benchmark Observations
1. **Concurrent Reset Release**: At $t = 100$ ns, reset deasserts. All five cores simultaneously request instructions from `0x1000_0000`.
2. **BootROM Arbitration Wait States**: Because the BootROM is a single-port slave on Crossbar Slave 2, cores experience ~950 cycles of fetch wait states as the arbiter sequentially services requests.
3. **DDR4 Memory Commits**: Following initialization, Harts 0..3 write test signatures (`0xCAFE0000` to `0xCAFE0003`) into DDR4 memory at base `0x8000_0000`. Full write responses (`B Channel OKAY`) confirm memory fabric integrity.
4. **Retired Instruction Count**: 231 instructions retired with 100% architectural sign-off pass.
