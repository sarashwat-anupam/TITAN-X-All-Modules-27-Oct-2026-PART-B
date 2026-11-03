# SMVDU TITAN-X Toolchain & Environment Manifest

**Project**: SMVDU TITAN-X — 5-Core 64-bit Microprocessor / SoC  
**Institution**: Shri Mata Vaishno Devi University, Katra, J&K, India  
**School**: School of Electronics & Communication  
**Campaign**: Release Qualification & RTL Verification Audit  
**Target Architecture**: RV64GC (4 Application Cores) + RV64IMAC (1 Real-Time Monitor Core)

---

## 1. Host System Environment

| Property | Value |
| :--- | :--- |
| **Operating System** | Linux (Ubuntu / Debian environment) |
| **Kernel Release** | 6.6.137+ |
| **Hardware Architecture** | x86_64 (64-bit) |
| **System Hostname** | `SMVDU-TITAN-X-EDA-HOST` |
| **Python Runtime** | Python 3.13.13 (`/home/anupam-sarashwat/miniforge3/bin/python3`) |
| **Shell Environment** | GNU bash 5.2.21 |

---

## 2. EDA Tools & Verification Solvers

| Tool / Engine | Exact Version String | Binary Path | Primary Role in Campaign |
| :--- | :--- | :--- | :--- |
| **Verilator** | `Verilator 5.020 2024-01-01 rev (Debian 5.020-1)` | `/usr/bin/verilator` | RTL static analysis, strict linting, port width & pin completeness audit |
| **Icarus Verilog** | `Icarus Verilog version 13.0 (devel) (0_8-6897-g58dcf39db-dirty)` | `/home/anupam-sarashwat/miniforge3/bin/iverilog` | Universal event-driven simulation for all 108 testbenches |
| **VVP Runtime** | `Icarus Verilog VVP runtime engine` | `/home/anupam-sarashwat/miniforge3/bin/vvp` | Simulation vector execution engine |
| **Yosys** | `Yosys 0.33 (git sha1 2584903a060)` | `/usr/bin/yosys` | Structural synthesis, elaboration, hierarchy checking, SMT2 translation |
| **yosys-smtbmc** | `Yosys SMT2 Bounded Model Checker` | `/usr/bin/yosys-smtbmc` | Formal BMC engine driving SMT-LIB2 solvers |
| **Z3 SMT Solver** | `Z3 version 5.0.0 - 64 bit` | `/home/anupam-sarashwat/miniforge3/bin/z3` | First-order SMT logic solver for formal SVA invariant proofs |

---

## 3. Toolchain Operational Verification

All six primary EDA binaries were dynamically interrogated and verified:
1. **Verilator**: Verified with `--lint-only -Wall` against `titan_x_top.v` and full design filelist `verilator_files.f`.
2. **Icarus Verilog**: Verified through automated execution of the 108 testbench suite via `scripts/run_regress.py`.
3. **Yosys**: Verified through full AST frontend translation, hierarchy resolution, logic optimization, and cell statistics generation on `rv_core_top`.
4. **Z3**: Verified through 4 bounded model checking induction proofs (`rv_regfile`, `axi4_crossbar`, `rv_fetch`, `l2_snoop_filter`) with step bounds $k \in [10, 25]$.
5. **Python 3**: Verified with multi-threaded subprocess orchestration in `scripts/run_regress.py`.
